'use strict';

(() => {
  const body = document.body;
  const inventory = JSON.parse(document.querySelector('#inventory-data').value);
  const byId = new Map(inventory.map((row) => [row.inventory_id, row]));
  const decisions = new Set([
    'CONFIRMED_EQUIVALENT',
    'CONFIRMED_DISTINCT',
    'UNRESOLVED',
  ]);
  const provenanceFields = [
    'source_image_ancestry',
    'capture_identity',
    'specimen_identity',
    'augmentation_lineage',
  ];
  const pairFields = [
    'inventory_id',
    'candidate_id',
    'record_a',
    'record_b',
    'decision',
    'observations',
    'evidence',
    'evidence_references',
    'reviewer',
    'saved_at_utc',
    'unknown_provenance_acknowledged',
  ];
  const saved = new Map();
  const editing = new Set();
  const dirtyPairs = new Set();
  const cardsById = new Map();
  let needsBackup = false;
  let lastFilename = '';
  let lastBackupFingerprint = '';

  const status = document.querySelector('#review-status');
  const notice = document.querySelector('#notice');
  const exportButton = document.querySelector('#export-review');
  const backupName = document.querySelector('#backup-name');
  const backupText = document.querySelector('#backup-text');
  const unsavedCount = () => inventory.length - saved.size;
  const html = (value) => String(value ?? '').replace(/[&<>"']/g, (char) => ({
    '&': '&amp;',
    '<': '&lt;',
    '>': '&gt;',
    '"': '&quot;',
    "'": '&#39;',
  })[char]);
  const isoNow = () => new Date().toISOString();

  function sourceUrl(source) {
    return encodeURI(`../../data/raw/groundnut_v3/${source}`);
  }

  function backupFingerprint() {
    return JSON.stringify({
      saved: inventory.map((pair) => saved.get(pair.inventory_id) || null),
      drafts: inventory.filter((pair) => dirtyPairs.has(pair.inventory_id)).map((pair) =>
        formDraft(pair, cardsById.get(pair.inventory_id).querySelector('form'))),
      global: currentGlobalValues(),
    });
  }

  function renderImage(pair, side) {
    const source = pair[`source_${side}`];
    const filename = source.split('/').pop();
    return `
      <section class="image-panel">
        <h3>Image ${side.toUpperCase()} · ${html(filename)}</h3>
        <button type="button" class="zoom" aria-label="Toggle zoom for image ${side.toUpperCase()}">
          <img src="${html(sourceUrl(source))}" alt="${html(source)}" loading="lazy">
        </button>
        <dl>
          <dt>Record ID</dt><dd>${html(pair[`record_${side}`])}</dd>
          <dt>Source filename</dt><dd>${html(source)}</dd>
          <dt>Class label</dt><dd>${html(pair[`class_${side}`])}</dd>
          <dt>Scenario G partition</dt><dd>${html(pair[`scenario_g_partition_${side}`])}</dd>
          <dt>Publisher split</dt><dd>${html(pair[`publisher_split_${side}`])}</dd>
          <dt>dHash</dt><dd><code>${html(pair[`dhash_${side}`])}</code></dd>
          <dt>Record SHA-256</dt><dd class="digest">${html(pair[`sha256_${side}`])}</dd>
          <dt>Dimensions / format</dt><dd>${html(pair[`width_${side}`])} × ${html(pair[`height_${side}`])} · ${html(pair[`format_${side}`])}</dd>
        </dl>
      </section>`;
  }

  function renderPair(pair, index) {
    const article = document.createElement('article');
    article.className = 'pair-card';
    article.dataset.inventoryId = pair.inventory_id;
    const historical = pair.relationship_type === 'T004D_HISTORICAL_PAIR';
    article.innerHTML = `
      <header class="pair-heading">
        <div>
          <p class="badge ${historical ? 'historical' : 'candidate'}">${historical ? '12 historical T004-D pairs' : '13 additional screening candidates'}</p>
          <h2>Pair ${index + 1} of ${inventory.length}</h2>
          <p class="stable-id"><strong>Stable review ID:</strong> <code>${html(pair.inventory_id)}</code></p>
          <p><strong>Candidate ID:</strong> <code>${html(pair.candidate_id)}</code></p>
        </div>
        <p class="distance"><strong>dHash distance:</strong> ${html(pair.hamming_distance)}<br>
          <strong>Cross-label:</strong> ${html(pair.cross_label)} ·
          <strong>Cross-publisher-split:</strong> ${html(pair.cross_publisher_split)}</p>
      </header>
      <p class="history-context"><strong>Historical/audit context only — not a G decision:</strong>
        ${html(pair.historical_submission_status || 'No preserved T004-D pair submission for this candidate')}
        <span>${html(pair.current_ledger_status || 'No T004-D ledger entry')}</span>
      </p>
      <p class="caution">Matching appearance, names, dHash values, or partition grouping does not establish common ancestry or specimen identity.</p>
      <div class="comparison">${renderImage(pair, 'a')}${renderImage(pair, 'b')}</div>
      <form class="review-form" novalidate>
        <fieldset>
          <legend>Independent Scenario G review</legend>
          <label>Decision
            <select name="decision" required>
              <option value="">Choose a decision</option>
              <option value="CONFIRMED_EQUIVALENT">CONFIRMED_EQUIVALENT</option>
              <option value="CONFIRMED_DISTINCT">CONFIRMED_DISTINCT</option>
              <option value="UNRESOLVED">UNRESOLVED</option>
            </select>
          </label>
          <label>Observed visual facts (do not infer provenance)
            <textarea name="observations" required></textarea>
          </label>
          <label>Supporting evidence, or a clear explanation for UNRESOLVED
            <textarea name="evidence" required></textarea>
          </label>
          <fieldset class="references">
            <legend>Actual source-image references reviewed (select at least one)</legend>
            <label><input type="checkbox" name="source_a" value="${html(pair.source_a)}"> Image A: <code>${html(pair.source_a)}</code></label>
            <label><input type="checkbox" name="source_b" value="${html(pair.source_b)}"> Image B: <code>${html(pair.source_b)}</code></label>
          </fieldset>
          <label>Additional evidence references (one exact source or record reference per line)
            <textarea name="additional_references"></textarea>
          </label>
          <label>Reviewer name (must match one of the attestation names below)
            <input name="reviewer" required>
          </label>
          <fieldset class="unknowns">
            <legend>Acknowledge that these provenance fields are UNKNOWN / unverified</legend>
            <label><input type="checkbox" name="ack_ancestry"> Original-image ancestry is unknown</label>
            <label><input type="checkbox" name="ack_capture"> Capture identity is unknown</label>
            <label><input type="checkbox" name="ack_specimen"> Specimen identity is unknown</label>
            <label><input type="checkbox" name="ack_augmentation"> Augmentation lineage is unknown</label>
          </fieldset>
          <button type="submit" class="save-decision">Save decision</button>
        </fieldset>
        <button type="button" class="edit-decision" hidden>Edit saved decision</button>
        <output aria-live="polite"></output>
      </form>`;
    document.querySelector('#pairs').append(article);
    cardsById.set(pair.inventory_id, article);
    for (const button of article.querySelectorAll('button.zoom')) {
      button.addEventListener('click', () => {
        button.classList.toggle('enlarged');
        button.setAttribute('aria-pressed', String(button.classList.contains('enlarged')));
      });
    }
    attachForm(article, pair);
  }

  function signatoryInputs() {
    return {
      dataset_owner: {
        name: document.querySelector('#owner-name').value.trim(),
        organization: document.querySelector('#owner-organization').value.trim(),
        role: 'dataset_owner',
        signature: document.querySelector('#owner-signature').value.trim(),
        localDate: document.querySelector('#owner-date').value,
      },
      independent_reviewer: {
        name: document.querySelector('#independent-name').value.trim(),
        organization: document.querySelector('#independent-organization').value.trim(),
        role: 'independent_reviewer',
        signature: document.querySelector('#independent-signature').value.trim(),
        localDate: document.querySelector('#independent-date').value,
      },
    };
  }

  function signatoriesForExport() {
    const reviewers = {};
    for (const [role, item] of Object.entries(signatoryInputs())) {
      if (!item.name || !item.organization || !item.signature || !item.localDate) {
        throw new Error(`Complete the ${role.replace('_', ' ')} attestation before final export.`);
      }
      const date = new Date(item.localDate);
      if (Number.isNaN(date.getTime())) {
        throw new Error(`Enter a valid attestation date for ${role.replace('_', ' ')}.`);
      }
      reviewers[role] = {
        name: item.name,
        organization: item.organization,
        role,
        signature: item.signature,
        decision_date_utc: date.toISOString(),
      };
    }
    if (reviewers.dataset_owner.name.toLocaleLowerCase()
        === reviewers.independent_reviewer.name.toLocaleLowerCase()
        || reviewers.dataset_owner.signature === reviewers.independent_reviewer.signature) {
      throw new Error('The dataset owner and independent reviewer must be distinct signatories.');
    }
    return reviewers;
  }

  function riskForExport() {
    const decision = document.querySelector('#risk-decision').value;
    const rationale = document.querySelector('#risk-rationale').value.trim();
    const evidenceReferences = document.querySelector('#risk-references').value
      .split(/\r?\n/).map((value) => value.trim()).filter(Boolean);
    if (!['ACCEPTED', 'REMEDIATION_COMPLETE'].includes(decision) || !rationale
        || evidenceReferences.length === 0) {
      throw new Error('Choose an explicit unresolved-risk disposition, rationale, and evidence references.');
    }
    return {decision, rationale, evidence_references: evidenceReferences};
  }

  function pairRecord(pair, form) {
    const data = new FormData(form);
    const references = [
      data.get('source_a'),
      data.get('source_b'),
      ...String(data.get('additional_references') || '').split(/\r?\n/).map((value) => value.trim()),
    ].filter(Boolean);
    const acknowledgements = {
      source_image_ancestry: form.elements.ack_ancestry.checked,
      capture_identity: form.elements.ack_capture.checked,
      specimen_identity: form.elements.ack_specimen.checked,
      augmentation_lineage: form.elements.ack_augmentation.checked,
    };
    return {
      inventory_id: pair.inventory_id,
      candidate_id: pair.candidate_id,
      record_a: pair.record_a,
      record_b: pair.record_b,
      decision: data.get('decision'),
      observations: String(data.get('observations') || '').trim(),
      evidence: String(data.get('evidence') || '').trim(),
      evidence_references: [...new Set(references)],
      reviewer: String(data.get('reviewer') || '').trim(),
      saved_at_utc: isoNow(),
      unknown_provenance_acknowledged: acknowledgements,
    };
  }

  function validatePairRecord(row, pair, reviewerNames = null) {
    if (!row || typeof row !== 'object'
        || Object.keys(row).sort().join('|') !== [...pairFields].sort().join('|')) {
      throw new Error('A saved pair has fields that do not match review schema v2.');
    }
    if (row.inventory_id !== pair.inventory_id || row.candidate_id !== pair.candidate_id
        || row.record_a !== pair.record_a || row.record_b !== pair.record_b) {
      throw new Error(`Pair IDs or endpoints do not match ${pair.inventory_id}.`);
    }
    if (!decisions.has(row.decision)) throw new Error(`Choose a valid decision for ${pair.inventory_id}.`);
    for (const field of ['observations', 'evidence', 'reviewer']) {
      if (typeof row[field] !== 'string' || !row[field].trim()) {
        throw new Error(`${pair.inventory_id} requires ${field}.`);
      }
    }
    if (!Array.isArray(row.evidence_references) || !row.evidence_references.length
        || row.evidence_references.some((value) => typeof value !== 'string' || !value.trim())
        || new Set(row.evidence_references).size !== row.evidence_references.length
        || ![pair.source_a, pair.source_b].some((source) => row.evidence_references.includes(source))) {
      throw new Error(`${pair.inventory_id} must cite at least one actual source image.`);
    }
    if (!row.unknown_provenance_acknowledged
        || Object.keys(row.unknown_provenance_acknowledged).sort().join('|')
          !== [...provenanceFields].sort().join('|')
        || provenanceFields.some((field) => row.unknown_provenance_acknowledged[field] !== true)) {
      throw new Error(`${pair.inventory_id} requires all UNKNOWN provenance acknowledgements.`);
    }
    if (reviewerNames && !reviewerNames.has(row.reviewer.trim().toLocaleLowerCase())) {
      throw new Error(`${pair.inventory_id} reviewer must match a signed reviewer.`);
    }
    if (typeof row.saved_at_utc !== 'string' || !row.saved_at_utc.endsWith('Z')
        || Number.isNaN(Date.parse(row.saved_at_utc))) {
      throw new Error(`${pair.inventory_id} requires a valid UTC save timestamp.`);
    }
  }

  function validatePayload(payload, final = false) {
    if (!payload || payload.schema_version !== 2
        || payload.document_type !== 'SCENARIO_G_25_PAIR_REVIEW'
        || payload.scenario !== 'G'
        || payload.manifest_sha256 !== body.dataset.manifestSha256
        || payload.pair_inventory_sha256 !== body.dataset.inventorySha256
        || !['IN_PROGRESS', 'REVIEWED'].includes(payload.status)
        || !Array.isArray(payload.pairs)) {
      throw new Error('Backup schema or Scenario G hash binding does not match this review.');
    }
    if (payload.pairs.length > inventory.length) throw new Error('Backup contains too many pair records.');
    const seen = new Set();
    for (const row of payload.pairs) {
      const pair = byId.get(row?.inventory_id);
      if (!pair || seen.has(row.inventory_id)) {
        throw new Error(`Backup contains an unknown or duplicate pair ID: ${row?.inventory_id || '(blank)'}.`);
      }
      validatePairRecord(row, pair);
      seen.add(row.inventory_id);
    }
    const drafts = payload.form_drafts || [];
    if (!Array.isArray(drafts) || drafts.length > inventory.length) {
      throw new Error('Backup form drafts are invalid.');
    }
    const draftIds = new Set();
    for (const draft of drafts) {
      const pair = byId.get(draft?.inventory_id);
      const fields = draft?.fields;
      if (!pair || draftIds.has(draft.inventory_id) || !fields
          || Object.keys(fields).sort().join('|') !== [
            'decision', 'observations', 'evidence', 'evidence_references',
            'reviewer', 'unknown_provenance_acknowledged',
          ].sort().join('|')
          || (fields.decision && !decisions.has(fields.decision))
          || ['observations', 'evidence', 'reviewer'].some((key) => typeof fields[key] !== 'string')
          || !Array.isArray(fields.evidence_references)
          || fields.evidence_references.some((value) => typeof value !== 'string')
          || !fields.unknown_provenance_acknowledged
          || provenanceFields.some((key) =>
            typeof fields.unknown_provenance_acknowledged[key] !== 'boolean')) {
        throw new Error(`Backup contains an invalid unsaved form for ${draft?.inventory_id || '(blank)'}.`);
      }
      draftIds.add(draft.inventory_id);
    }
    if (final && drafts.length) throw new Error('Final review cannot contain unsaved form drafts.');
    if (final || payload.status === 'REVIEWED') {
      if (payload.status !== 'REVIEWED' || seen.size !== inventory.length) {
        throw new Error('A final review must contain exactly all 25 saved pair decisions.');
      }
      const reviewers = payload.reviewers || {};
      const expectedRoles = ['dataset_owner', 'independent_reviewer'];
      const names = new Set();
      const signatures = new Set();
      for (const role of expectedRoles) {
        const reviewer = reviewers[role];
        if (!reviewer || reviewer.role !== role || !reviewer.name?.trim()
            || !reviewer.organization?.trim() || !reviewer.signature?.trim()
            || !reviewer.decision_date_utc?.endsWith('Z')
            || Number.isNaN(Date.parse(reviewer.decision_date_utc))) {
          throw new Error(`Final export requires complete ${role.replace('_', ' ')} identity and attestation.`);
        }
        names.add(reviewer.name.trim().toLocaleLowerCase());
        signatures.add(reviewer.signature.trim());
      }
      if (names.size !== 2 || signatures.size !== 2) {
        throw new Error('Final review signatories must be distinct.');
      }
      const reviewerNames = new Set(
        expectedRoles.map((role) => reviewers[role].name.trim().toLocaleLowerCase()),
      );
      for (const row of payload.pairs) validatePairRecord(row, byId.get(row.inventory_id), reviewerNames);
      const risk = payload.unresolved_risk_disposition;
      if (!risk || !['ACCEPTED', 'REMEDIATION_COMPLETE'].includes(risk.decision)
          || !risk.rationale?.trim() || !Array.isArray(risk.evidence_references)
          || !risk.evidence_references.length
          || risk.evidence_references.some((value) => typeof value !== 'string' || !value.trim())) {
        throw new Error('Final export requires an explicit unresolved-risk disposition and references.');
      }
      if (!payload.exported_at_utc?.endsWith('Z') || Number.isNaN(Date.parse(payload.exported_at_utc))) {
        throw new Error('Final export requires a valid UTC timestamp.');
      }
    } else if (payload.status !== 'IN_PROGRESS') {
      throw new Error('A draft backup must be marked IN_PROGRESS.');
    }
    return payload;
  }

  function finalPayload() {
    const reviewers = signatoriesForExport();
    const reviewerNames = new Set(
      Object.values(reviewers).map((reviewer) => reviewer.name.toLocaleLowerCase()),
    );
    if (saved.size !== inventory.length) {
      throw new Error(`Save all 25 decisions first (${saved.size} of 25 saved).`);
    }
    const pairs = inventory.map((pair) => {
      const row = saved.get(pair.inventory_id);
      validatePairRecord(row, pair, reviewerNames);
      return row;
    });
    const payload = {
      schema_version: 2,
      document_type: 'SCENARIO_G_25_PAIR_REVIEW',
      status: 'REVIEWED',
      scenario: 'G',
      exported_at_utc: isoNow(),
      manifest_sha256: body.dataset.manifestSha256,
      pair_inventory_sha256: body.dataset.inventorySha256,
      reviewers,
      unresolved_risk_disposition: riskForExport(),
      pairs,
    };
    return validatePayload(payload, true);
  }

  function draftPayload() {
    const reviewers = {};
    for (const [role, item] of Object.entries(signatoryInputs())) {
      reviewers[role] = {
        name: item.name,
        organization: item.organization,
        role,
        signature: item.signature,
        attestation_datetime_local: item.localDate,
      };
    }
    return validatePayload({
      schema_version: 2,
      document_type: 'SCENARIO_G_25_PAIR_REVIEW',
      status: 'IN_PROGRESS',
      scenario: 'G',
      exported_at_utc: isoNow(),
      manifest_sha256: body.dataset.manifestSha256,
      pair_inventory_sha256: body.dataset.inventorySha256,
      reviewers,
      unresolved_risk_disposition: {
        decision: document.querySelector('#risk-decision').value,
        rationale: document.querySelector('#risk-rationale').value,
        evidence_references: document.querySelector('#risk-references').value
          .split(/\r?\n/).map((value) => value.trim()).filter(Boolean),
      },
      pairs: inventory.map((pair) => saved.get(pair.inventory_id)).filter(Boolean),
      form_drafts: inventory
        .filter((pair) => dirtyPairs.has(pair.inventory_id))
        .map((pair) => formDraft(pair, cardsById.get(pair.inventory_id).querySelector('form'))),
    });
  }

  function updateStatus() {
    const unresolved = [...saved.values()].filter((row) => row.decision === 'UNRESOLVED').length;
    status.textContent = `Saved: ${saved.size} · Unsaved: ${unsavedCount()} · Unresolved: ${unresolved}`;
    try {
      finalPayload();
      exportButton.disabled = false;
      document.querySelector('#final-readiness').textContent =
        'All pair decisions and final attestations are present. Export remains a human-authored review record, not dataset approval.';
    } catch (error) {
      exportButton.disabled = true;
      document.querySelector('#final-readiness').textContent = error.message;
    }
  }

  function markDirty() {
    needsBackup = true;
    syncLeaveWarning();
  }

  function syncLeaveWarning() {
    if (needsBackup || dirtyPairs.size) {
      window.addEventListener('beforeunload', warnBeforeLeaving);
    } else {
      window.removeEventListener('beforeunload', warnBeforeLeaving);
    }
  }

  function warnBeforeLeaving(event) {
    event.preventDefault();
    event.returnValue = '';
  }

  function recordToForm(card, row) {
    const form = card.querySelector('form');
    form.elements.decision.value = row.decision;
    form.elements.observations.value = row.observations;
    form.elements.evidence.value = row.evidence;
    form.elements.reviewer.value = row.reviewer;
    form.elements.source_a.checked = row.evidence_references.includes(form.elements.source_a.value);
    form.elements.source_b.checked = row.evidence_references.includes(form.elements.source_b.value);
    form.elements.additional_references.value = row.evidence_references
      .filter((reference) => reference !== form.elements.source_a.value
        && reference !== form.elements.source_b.value).join('\n');
    form.elements.ack_ancestry.checked = row.unknown_provenance_acknowledged.source_image_ancestry;
    form.elements.ack_capture.checked = row.unknown_provenance_acknowledged.capture_identity;
    form.elements.ack_specimen.checked = row.unknown_provenance_acknowledged.specimen_identity;
    form.elements.ack_augmentation.checked = row.unknown_provenance_acknowledged.augmentation_lineage;
    form.querySelector('fieldset').disabled = true;
    form.querySelector('.edit-decision').hidden = false;
    form.querySelector('.edit-decision').textContent = 'Edit saved decision';
  }

  function formDraft(pair, form) {
    const data = new FormData(form);
    return {
      inventory_id: pair.inventory_id,
      fields: {
        decision: String(data.get('decision') || ''),
        observations: String(data.get('observations') || ''),
        evidence: String(data.get('evidence') || ''),
        evidence_references: [
          data.get('source_a'),
          data.get('source_b'),
          ...String(data.get('additional_references') || '').split(/\r?\n/).map((value) => value.trim()),
        ].filter(Boolean),
        reviewer: String(data.get('reviewer') || ''),
        unknown_provenance_acknowledged: {
          source_image_ancestry: form.elements.ack_ancestry.checked,
          capture_identity: form.elements.ack_capture.checked,
          specimen_identity: form.elements.ack_specimen.checked,
          augmentation_lineage: form.elements.ack_augmentation.checked,
        },
      },
    };
  }

  function setDraftForm(card, pair, draft) {
    const form = card.querySelector('form');
    const fields = draft.fields;
    form.elements.decision.value = fields.decision;
    form.elements.observations.value = fields.observations;
    form.elements.evidence.value = fields.evidence;
    form.elements.reviewer.value = fields.reviewer;
    form.elements.source_a.checked = fields.evidence_references.includes(pair.source_a);
    form.elements.source_b.checked = fields.evidence_references.includes(pair.source_b);
    form.elements.additional_references.value = fields.evidence_references
      .filter((reference) => reference !== pair.source_a && reference !== pair.source_b).join('\n');
    form.elements.ack_ancestry.checked = fields.unknown_provenance_acknowledged.source_image_ancestry;
    form.elements.ack_capture.checked = fields.unknown_provenance_acknowledged.capture_identity;
    form.elements.ack_specimen.checked = fields.unknown_provenance_acknowledged.specimen_identity;
    form.elements.ack_augmentation.checked = fields.unknown_provenance_acknowledged.augmentation_lineage;
    if (saved.has(pair.inventory_id)) {
      editing.add(pair.inventory_id);
      form.querySelector('fieldset').disabled = false;
      form.querySelector('.edit-decision').textContent = 'Cancel edits';
    }
    dirtyPairs.add(pair.inventory_id);
  }

  function saveForm(card, pair) {
    const form = card.querySelector('form');
    const row = pairRecord(pair, form);
    validatePairRecord(row, pair);
    const reviewerNames = new Set(
      Object.values(signatoryInputs()).map((item) => item.name.toLocaleLowerCase()).filter(Boolean),
    );
    if (!reviewerNames.has(row.reviewer.toLocaleLowerCase())) {
      throw new Error('Enter the reviewer in one of the attestation fields before saving.');
    }
    saved.set(pair.inventory_id, row);
    editing.delete(pair.inventory_id);
    dirtyPairs.delete(pair.inventory_id);
    recordToForm(card, row);
    card.querySelector('output').textContent =
      'Saved for this review. Export or copy a backup before leaving.';
    markDirty();
    updateStatus();
  }

  function attachForm(card, pair) {
    const form = card.querySelector('form');
    form.addEventListener('input', () => {
      dirtyPairs.add(pair.inventory_id);
      markDirty();
    });
    form.addEventListener('change', () => {
      dirtyPairs.add(pair.inventory_id);
      markDirty();
    });
    form.addEventListener('submit', (event) => {
      event.preventDefault();
      try {
        saveForm(card, pair);
        notice.textContent = `Saved ${pair.inventory_id}.`;
      } catch (error) {
        card.querySelector('output').textContent = error.message;
      }
    });
    form.querySelector('.edit-decision').addEventListener('click', () => {
      if (editing.has(pair.inventory_id)) {
        editing.delete(pair.inventory_id);
        dirtyPairs.delete(pair.inventory_id);
        recordToForm(card, saved.get(pair.inventory_id));
        card.querySelector('output').textContent = 'Unsaved edits cancelled; saved decision retained.';
        syncLeaveWarning();
        return;
      }
      editing.add(pair.inventory_id);
      form.querySelector('fieldset').disabled = false;
      card.querySelector('output').textContent =
        'Edit mode: the prior saved record remains until you save the replacement.';
      form.querySelector('.edit-decision').textContent = 'Cancel edits';
    });
  }

  function uniqueFilename(kind) {
    const random = Array.from(crypto.getRandomValues(new Uint8Array(8)),
      (value) => value.toString(16).padStart(2, '0')).join('');
    const stem = kind === 'final' ? 'T004J_SCENARIO_G_PAIR_REVIEW' : 'T004J_SCENARIO_G_DRAFT';
    return `${stem}_${new Date().toISOString().replace(/[:.]/g, '-')}_${random}.json`;
  }

  function downloadPayload(payload, kind) {
    const filename = uniqueFilename(kind);
    const url = URL.createObjectURL(new Blob([`${JSON.stringify(payload, null, 2)}\n`],
      {type: 'application/json'}));
    const anchor = document.createElement('a');
    anchor.href = url;
    anchor.download = filename;
    document.body.append(anchor);
    anchor.click();
    anchor.remove();
    setTimeout(() => URL.revokeObjectURL(url), 60000);
    lastFilename = filename;
    lastBackupFingerprint = backupFingerprint();
    backupName.textContent = filename;
    document.querySelector('#confirm-backup').disabled = false;
    notice.textContent = `Download requested: ${filename}. Confirm after saving it to a known location.`;
  }

  function currentGlobalValues() {
    return [
      document.querySelector('#owner-name').value,
      document.querySelector('#owner-organization').value,
      document.querySelector('#owner-signature').value,
      document.querySelector('#owner-date').value,
      document.querySelector('#independent-name').value,
      document.querySelector('#independent-organization').value,
      document.querySelector('#independent-signature').value,
      document.querySelector('#independent-date').value,
      document.querySelector('#risk-decision').value,
      document.querySelector('#risk-rationale').value,
      document.querySelector('#risk-references').value,
    ];
  }

  function importedGlobalValues(payload) {
    const reviewers = payload.reviewers || {};
    const owner = reviewers.dataset_owner || {};
    const independent = reviewers.independent_reviewer || {};
    return [
      owner.name || '',
      owner.organization || '',
      owner.signature || '',
      owner.attestation_datetime_local || utcToLocalInput(owner.decision_date_utc),
      independent.name || '',
      independent.organization || '',
      independent.signature || '',
      independent.attestation_datetime_local || utcToLocalInput(independent.decision_date_utc),
      payload.unresolved_risk_disposition?.decision || '',
      payload.unresolved_risk_disposition?.rationale || '',
      (payload.unresolved_risk_disposition?.evidence_references || []).join('\n'),
    ];
  }

  function utcToLocalInput(value) {
    if (!value) return '';
    const date = new Date(value);
    if (Number.isNaN(date.getTime())) return '';
    return new Date(date.getTime() - date.getTimezoneOffset() * 60000)
      .toISOString().slice(0, 16);
  }

  function restorePayload(payload, filename) {
    const incomingGlobals = importedGlobalValues(payload);
    const existingGlobals = currentGlobalValues();
    if (existingGlobals.some((value, index) =>
      value.trim() && incomingGlobals[index].trim() && value.trim() !== incomingGlobals[index].trim())) {
      throw new Error('Backup conflicts with reviewer or risk fields already entered. No fields were changed.');
    }
    const incoming = new Map(payload.pairs.map((row) => [row.inventory_id, row]));
    for (const [id, row] of incoming) {
      const existing = saved.get(id);
      if (existing && pairFields.some((field) =>
        JSON.stringify(existing[field]) !== JSON.stringify(row[field]))) {
        throw new Error(`Backup conflicts with the saved decision for ${id}. No decisions were replaced.`);
      }
    }
    const incomingDrafts = new Map((payload.form_drafts || [])
      .map((draft) => [draft.inventory_id, draft]));
    for (const [id, draft] of incomingDrafts) {
      if (dirtyPairs.has(id)) {
        const pair = byId.get(id);
        const current = formDraft(pair, cardsById.get(id).querySelector('form'));
        if (JSON.stringify(current.fields) !== JSON.stringify(draft.fields)) {
          throw new Error(`Backup conflicts with the unsaved form for ${id}. No fields were changed.`);
        }
      }
    }
    const selectors = [
      '#owner-name', '#owner-organization', '#owner-signature', '#owner-date',
      '#independent-name', '#independent-organization', '#independent-signature', '#independent-date',
      '#risk-decision', '#risk-rationale', '#risk-references',
    ];
    selectors.forEach((selector, index) => {
      const field = document.querySelector(selector);
      if (!field.value && incomingGlobals[index]) {
        field.value = incomingGlobals[index];
      }
    });
    for (const [id, row] of incoming) {
      saved.set(id, row);
      recordToForm(cardsById.get(id), row);
    }
    for (const [id, draft] of incomingDrafts) {
      setDraftForm(cardsById.get(id), byId.get(id), draft);
    }
    markDirty();
    updateStatus();
    notice.textContent = `Restored ${incoming.size} saved pair decision(s) from ${filename}. Existing decisions were preserved.`;
  }

  for (const [index, pair] of inventory.entries()) renderPair(pair, index);
  for (const field of document.querySelectorAll('.reviewer-field, #risk-decision, #risk-rationale, #risk-references')) {
    field.addEventListener('input', () => {
      markDirty();
      updateStatus();
    });
    field.addEventListener('change', () => {
      markDirty();
      updateStatus();
    });
  }

  exportButton.addEventListener('click', () => {
    try {
      downloadPayload(finalPayload(), 'final');
    } catch (error) {
      notice.textContent = `Final export blocked: ${error.message}`;
    }
  });
  document.querySelector('#download-draft').addEventListener('click', () => {
    try {
      downloadPayload(draftPayload(), 'draft');
    } catch (error) {
      notice.textContent = `Draft backup failed: ${error.message}`;
    }
  });
  document.querySelector('#copy-backup').addEventListener('click', async () => {
    try {
      const text = `${JSON.stringify(draftPayload(), null, 2)}\n`;
      lastFilename = uniqueFilename('draft');
      backupName.textContent = lastFilename;
      lastBackupFingerprint = backupFingerprint();
      document.querySelector('#confirm-backup').disabled = false;
      backupText.value = text;
      document.querySelector('#manual-backup').hidden = false;
      backupText.focus();
      backupText.select();
      try {
        await navigator.clipboard.writeText(text);
        notice.textContent = 'JSON backup copied. Paste and save it as UTF-8 before confirming the backup.';
      } catch {
        notice.textContent = 'Clipboard unavailable. The JSON is selected; copy it and save as UTF-8 before confirming.';
      }
    } catch (error) {
      notice.textContent = `Could not prepare backup: ${error.message}`;
    }
  });
  document.querySelector('#confirm-backup').addEventListener('click', () => {
    if (!window.confirm(`Confirm that this backup is stored safely: ${lastFilename || 'clipboard JSON backup'}?`)) return;
    if (lastBackupFingerprint !== backupFingerprint()) {
    notice.textContent = 'The review changed after this backup. Create and save a new backup before confirming.';
    return;
    }
    needsBackup = false;
    dirtyPairs.clear();
    syncLeaveWarning();
    document.querySelector('#confirm-backup').disabled = true;
    notice.textContent = 'Backup confirmed. New edits will require another backup.';
  });
  document.querySelector('#restore-file').addEventListener('change', async (event) => {
    const input = event.currentTarget;
    const file = input.files[0];
    if (!file) return;
    try {
      if (file.size > 1048576) throw new Error('Backup JSON exceeds 1 MiB.');
      const payload = validatePayload(JSON.parse(await file.text()));
      if (!window.confirm(`Restore ${payload.pairs.length} saved decision(s) from ${file.name}?`)) return;
      restorePayload(payload, file.name);
    } catch (error) {
      notice.textContent = `Restore failed: ${error.message}`;
    } finally {
      input.value = '';
    }
  });

  window.T004JReview = Object.freeze({
    validatePayload,
    draftPayload,
    finalPayload,
    getSavedCount: () => saved.size,
  });
  updateStatus();
})();
