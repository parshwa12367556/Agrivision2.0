'use strict';

(async () => {
  const results = document.querySelector('#browser-test-results');
  const assert = (condition, message) => {
    if (!condition) throw new Error(message);
  };
  const fill = (field, value) => {
    field.value = value;
    field.dispatchEvent(new Event('input', {bubbles: true}));
    field.dispatchEvent(new Event('change', {bubbles: true}));
  };
  const parseBackup = () => JSON.parse(document.querySelector('#backup-text').value);

  try {
    const identity = [
      ['#owner-name', 'Synthetic Dataset Owner'],
      ['#owner-organization', 'Synthetic Test Lab'],
      ['#owner-signature', 'Synthetic owner attestation'],
      ['#owner-date', '2026-01-02T03:04'],
      ['#independent-name', 'Synthetic Independent Reviewer'],
      ['#independent-organization', 'Synthetic Test Lab'],
      ['#independent-signature', 'Synthetic independent attestation'],
      ['#independent-date', '2026-01-02T03:05'],
      ['#risk-rationale', 'Synthetic unresolved risk rationale.'],
      ['#risk-references', 'Synthetic test evidence'],
    ];
    for (const [selector, value] of identity) {
      fill(document.querySelector(selector), value);
    }
    fill(document.querySelector('#risk-decision'), 'ACCEPTED');

    for (const form of document.querySelectorAll('.review-form')) {
      fill(form.elements.decision, 'UNRESOLVED');
      fill(form.elements.observations, 'Synthetic visual observation only.');
      fill(form.elements.evidence, 'Synthetic unresolved reason.');
      form.elements.source_a.checked = true;
      form.elements.source_a.dispatchEvent(new Event('change', {bubbles: true}));
      fill(form.elements.reviewer, 'Synthetic Dataset Owner');
      for (const name of [
        'ack_ancestry',
        'ack_capture',
        'ack_specimen',
        'ack_augmentation',
      ]) {
        form.elements[name].checked = true;
        form.elements[name].dispatchEvent(new Event('change', {bubbles: true}));
      }
      form.dispatchEvent(new Event('submit', {bubbles: true, cancelable: true}));
    }

    const final = window.T004JReview.validatePayload(
      window.T004JReview.finalPayload(),
      true,
    );
    assert(final.pairs.length === 2, 'Final payload should contain both synthetic pairs.');
    assert(
      final.pairs.every((row) => row.decision === 'UNRESOLVED'),
      'Synthetic decisions should remain explicitly UNRESOLVED.',
    );

    const duplicate = JSON.parse(JSON.stringify(final));
    duplicate.pairs[1].inventory_id = duplicate.pairs[0].inventory_id;
    let duplicateRejected = false;
    try {
      window.T004JReview.validatePayload(duplicate, true);
    } catch (error) {
      duplicateRejected = error.message.includes('unknown or duplicate pair ID');
    }
    assert(duplicateRejected, 'The browser validator should reject duplicate pair IDs.');

    const beforeUnload = new Event('beforeunload', {cancelable: true});
    window.dispatchEvent(beforeUnload);
    assert(beforeUnload.defaultPrevented, 'Unbacked decisions should warn before leaving.');

    await document.querySelector('#copy-backup').click();
    const copied = parseBackup();
    assert(
      copied.pairs.length === 2 && copied.status === 'IN_PROGRESS',
      'Clipboard backup should preserve both synthetic decisions as a draft.',
    );

    const restoreInput = document.querySelector('#restore-file');
    const transfer = new DataTransfer();
    transfer.items.add(new File(
      [JSON.stringify(copied)],
      'synthetic-browser-backup.json',
      {type: 'application/json'},
    ));
    restoreInput.files = transfer.files;
    window.confirm = () => true;
    restoreInput.dispatchEvent(new Event('change', {bubbles: true}));
    await new Promise((resolve) => setTimeout(resolve, 50));
    assert(
      window.T004JReview.getSavedCount() === 2,
      'Import should restore both synthetic saved decisions.',
    );

    document.querySelector('#export-review').click();
    const firstFilename = document.querySelector('#backup-name').textContent;
    document.querySelector('#export-review').click();
    const secondFilename = document.querySelector('#backup-name').textContent;
    assert(
      firstFilename !== secondFilename,
      'Repeated final exports should use different filenames.',
    );
    assert(
      firstFilename.startsWith('T004J_SCENARIO_G_PAIR_REVIEW_')
        && secondFilename.startsWith('T004J_SCENARIO_G_PAIR_REVIEW_'),
      'Final export filenames should use the expected naming prefix.',
    );

    results.dataset.status = 'passed';
    results.textContent = JSON.stringify({
      status: 'passed',
      pairCount: final.pairs.length,
      unresolvedCount: final.pairs.filter((row) => row.decision === 'UNRESOLVED').length,
      duplicateIdsRejected: duplicateRejected,
      backupRestoredCount: window.T004JReview.getSavedCount(),
      uniqueExportNames: firstFilename !== secondFilename,
    });
  } catch (error) {
    results.dataset.status = 'failed';
    results.textContent = `FAILED: ${error.message}`;
    console.error(error);
  }
})();
