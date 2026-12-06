# T004-D human review export repair

**Current technical status** EXISTING EXPORT FLOW RECHECKED; NO NEW CODE DEFECT CONFIRMED
**Human submission** NOT RECOVERED
**Current live-browser download check** INTERRUPTED BEFORE DOWNLOAD
**Materialization** BLOCKED

## Root cause and recovery

The reported FileNotFoundError was caused by passing the literal PATH_TO_EXPORTED_JSON placeholder. An empty Downloads listing could not establish what happened to the real review session. The original viewer required at least one explicit Save decision and kept all saved decisions in its tab. It requested a Chrome download only on Export, used a randomized T004D_PAIR_SUBMISSION_*.json name, gave no exact filename in its feedback, and provided no leave-page warning or draft restore. Leaving or refreshing a tab could lose unexported decisions.

Searched the project, likely Downloads locations, the configured Windows Downloads folder and available Chrome/Edge preferences and matching settled download-history records. No matching file or download record was found. No live review tab was available to this diagnostic session for inspection. No user browser tab was closed, refreshed, or altered. If an old tab still holds decisions, export from that tab first. A new viewer cannot recover old in-memory state. If the old tab was closed or refreshed and no downloaded copy exists, the decisions must be reviewed and recorded again.

The original viewer successfully downloaded a synthetic JSON in an isolated Chrome session. The existing Python validator accepted its twelve records. This establishes that its download path could work. The reason the user's historical download is missing remains unknown.

## Repair and files changed

- reports/groundnut/T004D_REVIEW_INTERFACE.html now shows saved, unsaved, unresolved, equivalent and distinct counts, export readiness, and the exact requested filename.
- src/agrivision/datasets/groundnut_decisions.py adds the offline viewer changes and friendly errors for literal placeholders and missing paths. Validation reads the named JSON or the baseline only with explicit --baseline. Existing scientific and structural validation rules remain in force.
- tests/test_groundnut_decisions.py adds regression coverage for path errors, field preservation, and the viewer's backup controls.

A normal review download uses T004D_PAIR_SUBMISSION_<unique>.json, and a draft uses T004D_PAIR_SUBMISSION_DRAFT_<unique>.json. The browser controls the destination. The viewer reports that a download was requested and directs the reviewer to browser Downloads. It cannot verify the file exists independently. The leave warning stays active for unbacked saved decisions or unfinished form inputs, and the human can acknowledge finding the latest download. Draft restore validates the exact twelve pair IDs and the Scenario B hash. It refuses to overwrite conflicting saved records or overlapping unfinished forms. Browser local and session storage are unused.

Updated HTML SHA-256: 85176fc6db3b0ed364582f8f3f00e05598b7c791ba25b24aeaad7db67e86e42a

## Browser and automated verification

Isolated offline Chrome checks loaded 24 source-image slots and verified twelve unresolved defaults. The legacy viewer downloaded a synthetic submission accepted by the real CLI. The repaired viewer refused a blank export, showed the exact downloaded filename, warned when a form or saved decision was unbacked, downloaded an export and draft with different names, restored the draft in a fresh page, and downloaded a third uniquely named submission. All three repaired-viewer files passed the real CLI. Each contained exactly twelve expected pair IDs, one explicitly synthetic unresolved entry and eleven unsaved entries. Evidence, notes including whitespace and line breaks, reviewer text, and the saved timestamp survived the draft restore. The only simulated save was in the isolated test profile.

The placeholder and nonexistent-file commands returned targeted, readable errors and never substituted the baseline. The real baseline and the scoped holds record were revalidated. No real decisions were recovered or added, and all source, partition, and approved hold artifacts remained unchanged.

**python -m pytest -q**

~~~text
.....................................................                    [100%]
53 passed in 1.60s
~~~

**python -m pip check**

~~~text
No broken requirements found.
~~~

## Human handoff

If an original tab still contains the human decisions, export from it before opening the new viewer. Otherwise, open the updated viewer and restore a previously downloaded JSON if available. If there is no backup, re-review the pairs using the source evidence. Save each decision explicitly and use Export review JSON. Use Ctrl+J to locate the exact generated filename, then Show in folder and copy the full path.

~~~powershell
$root = 'C:\Users\patil\Documents\AgriVision-2-Foundation'
Set-Location -LiteralPath $root
Start-Process -FilePath (Join-Path $root 'reports\groundnut\T004D_REVIEW_INTERFACE.html')

$reviewPath = (Read-Host 'Paste the actual downloaded JSON file path').Trim('"')
python -m agrivision.datasets.groundnut_decisions validate --decisions $reviewPath
~~~

A nonzero missing-review count means the JSON contains unsaved rows. A confirmed-equivalent cross-partition row flags Scenario B for revision. An unresolved choice remains unresolved even after a human saves it. The validator checks structure and evidence presence, and the scientific adequacy of evidence still requires human review. Dataset materialization and training remain blocked and were not attempted.


## Clipboard fallback and multi-decision verification

The current viewer exposes **Copy JSON backup**. It only runs on a user click. It displays the same validated JSON used for downloads and proposes a unique filename. When clipboard permission is denied, it selects the JSON and instructs the user to press Ctrl+C and save the full text as UTF-8 in an editor. The leave warning stays active until the reviewer verifies the file exists. Existing drafts can be restored without replacing conflicting decisions.

Decision saves use the form submit handler and the in-memory saved Map. updateStatus reports saved and unsaved rows and export readiness. submissionText validates and serializes all twelve rows. download creates a Blob, triggers the browser download through a temporary anchor, and reports the requested name from uniqueFilename. The viewer never asserts browser download completion.

The CLI now provides direct error messages for invalid JSON with line and column, unknown or duplicate pair IDs, and a structurally incomplete export. A valid draft that includes all twelve IDs still reports how many pairs lack saved reviews.

In a separate headless Chrome profile, all 24 image slots loaded and all twelve defaults were unresolved. The browser wrote an export with one synthetic saved decision, then a draft with two synthetic saved decisions. The test simulated clipboard permission denial and recovered the selected JSON text. After reload and import, Chrome wrote another uniquely named export. The exact IDs, decision values, and notes passed the existing CLI. The two-decision draft and restored export matched byte-for-byte. The real review session was not accessed, changed, or recovered.

The verified synthetic files were written under C:\Users\patil\AppData\Local\Temp\agrivision-clipboard-1796389106088\downloads-repaired\. They were temporary test files, not human submissions. The disposable profile and download directory were removed after verification.

Current HTML SHA-256: 7cf08e6499d853ce2c420eefb37f3b26e7a9f96b61c10118d53fc629fc217784

**Latest full test run**

~~~text
...........................................................              [100%]
59 passed in 2.28s
~~~

**python -m pip check**

~~~text
No broken requirements found.
~~~


## Follow-up verification

The viewer SHA-256 still matches the repaired version. A fresh check of the configured Windows Downloads location and project review folder found zero matching human exports. No matching browser window was visible to the diagnostic session, so it could not recover a live tab. The full suite passed with the protected workspace accessible.

~~~text
59 passed in 2.56s
No broken requirements found.
~~~

## 2026-12-05 follow-up: active-session check and restore guard

### Recovery result

Before opening a test copy, the active Chrome window had no T004-D viewer tab. Its visible tabs were unrelated pages. The viewer keeps decisions in a page-local JavaScript `Map`; it does not use `localStorage` or `sessionStorage`. Therefore no decisions were recoverable from the active browser session. This does not establish whether an earlier tab was closed or refreshed; the browser cannot restore its former in-memory map after that event. No human decisions were reconstructed or inferred.

### Current implementation review

The existing viewer uses an in-memory `Map` for saved decisions, exports a JSON `Blob` from a user click, shows the exact requested filename, and has clipboard and JSON-restore fallbacks. No additional export defect was confirmed, so no decision logic or export behavior was changed. The viewer was regenerated from the verified Scenario B evidence and matches its previously repaired SHA-256; pair/source evidence was not changed.

Current viewer SHA-256: `7cf08e6499d853ce2c420eefb37f3b26e7a9f96b61c10118d53fc629fc217784`

### Fresh browser smoke test and verification boundary

The local viewer rendered in Chrome with 12 unresolved, unsaved rows. One row was saved with the explicit text `SYNTHETIC TEST ONLY: confirms browser save/export plumbing; not a human decision or evidence.` The interface then showed **1 saved | 11 unsaved**. This confirms the browser-side save and status path, but it is not a human decision.

Chrome reported active user input repeatedly before the current tab could be scrolled back to the export controls. I stopped without triggering a download or altering the user's other tabs. Thus this follow-up did **not** independently verify a fresh browser download. The earlier isolated-Chrome download and CLI checks recorded above remain historical evidence; they match the current viewer hash but were not repeated in this session. The local test tab I opened contains only the synthetic row and must not be used as the real submission.

Separately, a temporary synthetic JSON built with the actual twelve Scenario B pair IDs passed the existing validator CLI. Its result was 12 unresolved, 11 missing reviews, and materialization blocked. The temporary JSON was removed. This confirms that the validator reads the current schema without treating the project baseline as completed human review.

**python -m pytest -q tests/test_groundnut_decisions.py**

~~~text
11 passed
~~~

**python -m pytest -q**

~~~text
60 passed in 3.37s
~~~

### Reliable real-decision export and import

1. If the original review tab is still open, export from that tab first. Do not refresh it or open a replacement viewer before exporting.
2. In the viewer, save each of the twelve human decisions explicitly. Use an evidence-based decision or save `UNRESOLVED` with the reason. The status line distinguishes saved from unsaved rows.
3. Click **Export review JSON**. Note the exact `T004D_PAIR_SUBMISSION_<unique>.json` name shown on the page. In Chrome press **Ctrl+J**, find that exact entry, choose **Show in folder**, and retain the full path. The page can request a download but cannot confirm where Chrome stored it.
4. If download is blocked, click **Copy JSON backup**. Save the selected full text from a text editor as UTF-8 with the exact suggested `.json` name. Leave the viewer open until the file is saved.
5. To import a previous backup, use **Restore a downloaded JSON backup**, choose the JSON, and confirm the restore. The viewer validates the Scenario B manifest and all twelve pair IDs, preserves identical saved entries, and refuses conflicting ones. After restoring, export a fresh copy and verify it on disk.
6. From the repository root, validate the actual path (replace the example with the path copied from Downloads):

~~~powershell
Set-Location -LiteralPath 'C:\Users\patil\Documents\AgriVision-2-Foundation'
python -m agrivision.datasets.groundnut_decisions validate --decisions 'C:\Users\patil\Downloads\T004D_PAIR_SUBMISSION_<unique>.json'
~~~

Do not pass the baseline CSV as a submission. A nonzero `missing_review` count means at least one pair has no saved human review. A saved `UNRESOLVED` decision remains unresolved; validator success does not imply a relationship finding or authorize materialization. The next required human action is to complete or recover the real twelve-pair review and export its JSON.
