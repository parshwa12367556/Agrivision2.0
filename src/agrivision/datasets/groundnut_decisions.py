"""Record scoped human decisions and validate offline Groundnut pair reviews."""

import argparse
import base64
import hashlib
import json
import re
from collections import Counter
from datetime import datetime
from html import escape
from pathlib import Path
from urllib.parse import quote

from agrivision.datasets.groundnut_leakage import load_inputs, verify_hashes
from agrivision.datasets.groundnut_preflight import BUNDLE, PINNED_B, REVIEW, SCENARIO_B, remaining_review
from agrivision.datasets.groundnut_split import FILES, MANIFEST, POLICY, PROPOSAL, SOURCE, json_from, read_csv, write_csv, write_json
from agrivision.utils.artifacts import safe_path, sha256_file

ARCHIVE_SHA = "b15a69b3ce431ae239e96d94fd2d68b02f6a4fb95e70c7c419c8860e42b387c3"
MANIFEST_SHA = "b418bb1e165c338721872cbbe8bf7d2ed6dc520a808fba8d9d1aa34fa159351b"
POLICY_SHA = "b8b52343828de82c4a6bfa1725bb673d9e44321ee489258bfc2c6c26d4154a42"
PROPOSAL_SHA = "e4429339ed9f704567a1a2ce20afe02e690298d94fb3045a79f2bc72c514aaa3"
INPUTS = {
    f"{REVIEW}.csv": "013f7ca7fac4e1d2f515571111088f98df0af46a8967726f09252a4dfc046e01",
    f"{REVIEW}.png": "caddd2ac2dea5fa6175fc1259a6c92247a6ee53328042e05cd843495538b3fa6",
    "T004C_APPROVAL_PACKAGE.md": "010c7138e5f492e528ba947b706b3f39c072a9294706b433e08609319292493e",
    f"{BUNDLE}/{PROPOSAL}": PROPOSAL_SHA,
    f"{BUNDLE}/{POLICY}": POLICY_SHA,
    f"{BUNDLE}/{MANIFEST}": MANIFEST_SHA,
}
CHOICES = ("UNRESOLVED", "CONFIRMED_EQUIVALENT", "CONFIRMED_DISTINCT")
DECISION_FIELDS = (
    "pair_id", "record_a", "record_b", "decision", "evidence", "notes", "reviewer", "saved_at_utc",
)
INTERFACE = "T004D_REVIEW_INTERFACE.html"
CSV = "T004D_PAIR_DECISIONS.csv"
HOLDS = "T004D_APPROVED_HOLDS.json"


def pair_id(a, b):
    return "groundnut-b-pair-" + hashlib.sha256("\0".join(sorted((a, b))).encode()).hexdigest()


def identified_pairs(rows):
    items = [
        {"pair_number": index, "pair_id": pair_id(row["record_a"], row["record_b"]), **row}
        for index, row in enumerate(rows, 1)
    ]
    if (len(items) != 12 or len({row["pair_id"] for row in items}) != 12
            or any(row["record_a"] == row["record_b"] or row["status_b_revised"] != "CROSS_SPLIT"
                   or row["relationship_status"] != "UNRESOLVED" for row in items)):
        raise ValueError("Expected twelve unique unresolved Scenario B crossing pairs")
    return items


def baseline_decisions(pairs):
    return [
        {
            "pair_id": row["pair_id"], "record_a": row["record_a"], "record_b": row["record_b"],
            "decision": "UNRESOLVED", "evidence": "", "notes": "", "reviewer": "", "saved_at_utc": "",
        }
        for row in pairs
    ]


def validate_export(payload, pairs):
    if not isinstance(payload, dict) or payload.get("schema_version") != 1 or payload.get("scenario_manifest_sha256") != MANIFEST_SHA:
        raise ValueError("Review export schema or Scenario B manifest does not match")
    expected = {row["pair_id"]: row for row in pairs}
    records = payload.get("decisions")
    if not isinstance(records, list):
        raise ValueError("Expected a list of decisions")
    seen = set()
    counts = Counter({value: 0 for value in CHOICES})
    missing = 0
    crossing_equivalences = 0
    for row in records:
        if (not isinstance(row, dict) or set(row) != set(DECISION_FIELDS)
                or any(not isinstance(value, str) for value in row.values())):
            raise ValueError("Invalid decision record fields")
        identifier = row["pair_id"]
        if identifier not in expected or identifier in seen:
            raise ValueError(f"Unknown or duplicate pair ID: {identifier!r}. Export again from the Scenario B viewer.")
        pair = expected[identifier]
        if (row["record_a"], row["record_b"]) != (pair["record_a"], pair["record_b"]):
            raise ValueError("Unknown or substituted pair record IDs")
        decision = row["decision"]
        if decision not in CHOICES:
            raise ValueError("Unknown review decision")
        if row["saved_at_utc"]:
            if not re.fullmatch(r"\d{4}-\d{2}-\d{2}T\d{2}:\d{2}:\d{2}\.\d{3}Z", row["saved_at_utc"]):
                raise ValueError("Saved decisions must have a UTC ISO timestamp")
            datetime.fromisoformat(row["saved_at_utc"])
            if not row["evidence"].strip():
                raise ValueError("A saved decision requires supporting evidence or a reason it remains unresolved")
        else:
            if decision != "UNRESOLVED" or any(row[field] for field in ("evidence", "notes", "reviewer")):
                raise ValueError("Unsaved records must remain unresolved with blank reviewer fields")
            missing += 1
        counts[decision] += 1
        crossing_equivalences += int(
            decision == "CONFIRMED_EQUIVALENT"
            and pair["revised_partition_a"] != pair["revised_partition_b"]
        )
        seen.add(identifier)
    if seen != expected.keys():
        raise ValueError(f"The export must include every expected pair ID exactly once ({len(seen)} of {len(expected)} present). Restore the draft in the viewer and export again.")
    return {
        "total_candidate_pairs": len(expected), "confirmed_equivalent": counts["CONFIRMED_EQUIVALENT"],
        "confirmed_distinct": counts["CONFIRMED_DISTINCT"], "unresolved": counts["UNRESOLVED"],
        "missing_review": missing, "cross_partition_confirmed_equivalent": crossing_equivalences,
        "partition_readiness": "NOT_READY_SPLIT_REVISION_REQUIRED" if crossing_equivalences
                               else "NOT_READY_HUMAN_REVIEW_PENDING" if missing
                               else "NOT_READY_RESIDUAL_RISK_AND_MATERIALIZATION_AUTHORIZATION_PENDING",
    }


def verify_inputs(workspace):
    folder = workspace / "reports/groundnut"
    verify_hashes(folder, INPUTS)
    verify_hashes(folder, PINNED_B)
    verify_hashes(workspace, {"data/archives/Groundnut_Leaf_dataset.zip": ARCHIVE_SHA})
    _, images, holds, candidates, evidence = load_inputs(workspace)
    bundle = folder / BUNDLE
    proposal = json_from(bundle / PROPOSAL)
    if (proposal["scenario"] != "B" or proposal["scenario_manifest_sha256"] != MANIFEST_SHA
            or proposal["status"] != "PROVISIONAL_UNAPPROVED"
            or set(proposal["artifact_sha256"]) != set(FILES) - {PROPOSAL}):
        raise ValueError("Unexpected Scenario B proposal state")
    verify_hashes(bundle, proposal["artifact_sha256"])
    assignments = {row["record_id"]: row["partition"] for row in read_csv(folder / SCENARIO_B)}
    recomputed, _ = remaining_review(candidates, images, evidence, assignments)
    rows = read_csv(folder / f"{REVIEW}.csv")
    if [{key: str(value) for key, value in row.items()} for row in recomputed] != rows:
        raise ValueError("T004-C pair rows differ from independently recomputed candidate evidence")
    pairs = identified_pairs(rows)
    for pair in pairs:
        for side in ("a", "b"):
            image = images[pair[f"record_{side}"]]
            if pair[f"source_{side}"] != image.source_file:
                raise ValueError("Source image metadata differs")
            verify_image(workspace, image.source_file, image.sha256)
    policy = json_from(bundle / POLICY)
    approval = hold_record(holds, policy)
    return pairs, approval


def verify_image(workspace, source, digest):
    path = safe_path(workspace / SOURCE, source)
    if sha256_file(path) != digest:
        raise ValueError(f"Source image checksum mismatch: {source}")


def hold_record(holds, policy):
    proposed = {row["record_id"]: row for row in policy["records"]}
    categories = Counter(row["reason"] for row in holds)
    if (policy["approved"] or categories != {"cross_label_conflict": 16, "confirmed_byte_duplicate": 2}
            or len(proposed) != len(holds) or len({row["record_id"] for row in holds}) != len(holds)):
        raise ValueError("The conservative hold scope does not match the explicit decision")
    records = []
    for row in sorted(holds, key=lambda item: item["record_id"]):
        original = proposed[row["record_id"]]
        if (any(original.get(key) != value for key, value in row.items())
                or row["decision_status"] != "PROPOSED" or original["human_decision"] is not None):
            raise ValueError("Proposal evidence or original decision state changed")
        records.append({
            "record_id": row["record_id"], "source_image_path": row["source_image_path"],
            "reason": row["reason"], "evidence_references": row["evidence_references"],
            "approved_handling": row["proposed_handling"], "decision": "APPROVED_REVERSIBLE_HOLD",
        })
    return {
        "schema_version": 1,
        "record_type": "SCOPED_HUMAN_DECISION_RECORD",
        "selected_scenario": "B",
        "archive_sha256": ARCHIVE_SHA, "scenario_manifest_sha256": MANIFEST_SHA,
        "exclusion_policy_sha256": POLICY_SHA, "scenario_proposal_sha256": PROPOSAL_SHA,
        "approval_source": "User explicitly approved the conservative 18-record exclusion policy and selected Scenario B in the T004-D ChatGPT conversation instructions.",
        "decision_scope": "Selection of Scenario B and approval of reversible holds only. No individual pair findings, residual risk acceptance, dataset materialization or training authorized.",
        "reviewer_identity": None, "approval_date": None, "signature": None,
        "pair_review_status": "PENDING", "outstanding_pair_count": 12,
        "hold_counts": dict(categories), "approved_holds": records,
    }


SCRIPT = r"""
'use strict';
const allowed = new Set(['UNRESOLVED', 'CONFIRMED_EQUIVALENT', 'CONFIRMED_DISTINCT']);
const fields = ['pair_id', 'record_a', 'record_b', 'decision', 'evidence', 'notes', 'reviewer', 'saved_at_utc'];
const cards = Array.from(document.querySelectorAll('article[data-pair]'));
const byId = new Map(cards.map(card => [card.dataset.pair, card]));
const saved = new Map();
const notice = document.querySelector('#notice');
const filename = document.querySelector('#export-filename');
const verifyDownload = document.querySelector('#verify-download');
const exportButton = document.querySelector('#export');
const draftButton = document.querySelector('#draft');
let dirty = false;
const dirtyDrafts = new Set();
const editing = new Set();
let lastRequested = null;

function updateStatus() {
  const counts = {UNRESOLVED: cards.length - saved.size, CONFIRMED_EQUIVALENT: 0, CONFIRMED_DISTINCT: 0};
  for (const row of saved.values()) counts[row.decision]++;
  document.querySelector('#review-counts').textContent =
    saved.size + ' saved | ' + (cards.length - saved.size) + ' unsaved | ' +
    counts.UNRESOLVED + ' unresolved (including unsaved) | ' +
    counts.CONFIRMED_EQUIVALENT + ' equivalent | ' + counts.CONFIRMED_DISTINCT + ' distinct';
  document.querySelector('#readiness').textContent = saved.size
    ? 'Export ready (' + (saved.size === cards.length ? 'complete' : 'partial') + ').'
    : 'Export blocked until at least one decision is saved.';
  exportButton.setAttribute('aria-disabled', String(!saved.size));
  draftButton.setAttribute('aria-disabled', String(!saved.size));
}

function validate(payload) {
  if (!payload || payload.schema_version !== 1 ||
      payload.scenario_manifest_sha256 !== document.body.dataset.manifest ||
      !Array.isArray(payload.decisions) || payload.decisions.length !== 12 || byId.size !== 12) {
    throw Error('Expected a Scenario B submission with exactly twelve decisions.');
  }
  const seen = new Set();
  for (const row of payload.decisions) {
    if (!row || Object.keys(row).length !== fields.length || !fields.every(key => typeof row[key] === 'string')) {
      throw Error('Invalid decision record fields.');
    }
    const card = byId.get(row.pair_id);
    if (!card || seen.has(row.pair_id) || row.record_a !== card.dataset.a ||
        row.record_b !== card.dataset.b || !allowed.has(row.decision)) {
      throw Error('Unknown, substituted or duplicate pair record.');
    }
    if (row.saved_at_utc) {
      const date = new Date(row.saved_at_utc);
      if (!row.evidence.trim() || !Number.isFinite(date.getTime()) ||
          date.toISOString() !== row.saved_at_utc) throw Error('A saved decision needs evidence and a valid timestamp.');
    } else if (row.decision !== 'UNRESOLVED' || row.evidence || row.notes || row.reviewer) {
      throw Error('Unsaved pair records must be blank and unresolved.');
    }
    seen.add(row.pair_id);
  }
  return payload;
}

function recordFor(card) {
  return saved.get(card.dataset.pair) || {
    pair_id: card.dataset.pair, record_a: card.dataset.a, record_b: card.dataset.b,
    decision: 'UNRESOLVED', evidence: '', notes: '', reviewer: '', saved_at_utc: ''
  };
}

function showSaved(card, row, message) {
  const form = card.querySelector('form');
  for (const field of ['decision', 'evidence', 'notes', 'reviewer']) form.elements[field].value = row[field];
  form.querySelector('fieldset').disabled = true;
  const editButton = form.querySelector('button.edit-decision');
  editButton.hidden = false;
  editButton.textContent = 'Edit saved decision';
  form.querySelector('output').textContent = message;
}

function warnBeforeLeaving(event) {
  event.preventDefault();
  event.returnValue = '';
}

function syncWarning() {
  if (dirty || dirtyDrafts.size) {
    window.addEventListener('beforeunload', warnBeforeLeaving);
  } else {
    window.removeEventListener('beforeunload', warnBeforeLeaving);
  }
}

function changed() {
  dirty = true;
  syncWarning();
  lastRequested = null;
  document.querySelector('#manual-backup').hidden = true;
  document.querySelector('#manual-json').value = '';
  verifyDownload.disabled = true;
  updateStatus();
}

for (const card of cards) {
  const form = card.querySelector('form');
  for (const image of card.querySelectorAll('button.zoom')) {
    image.addEventListener('click', () => {
      image.classList.toggle('enlarged');
      image.setAttribute('aria-pressed', String(image.classList.contains('enlarged')));
    });
  }
  function checkDraft() {
    const data = new FormData(form);
    if (data.get('decision') !== 'UNRESOLVED' || ['evidence', 'notes', 'reviewer'].some(key => data.get(key))) {
      dirtyDrafts.add(card.dataset.pair);
    } else {
      dirtyDrafts.delete(card.dataset.pair);
    }
    syncWarning();
  }
  form.addEventListener('input', checkDraft);
  form.addEventListener('change', checkDraft);
  form.querySelector('button.edit-decision').addEventListener('click', () => {
    const row = saved.get(card.dataset.pair);
    if (!row) return;
    const editButton = form.querySelector('button.edit-decision');
    if (editing.has(card.dataset.pair)) {
      editing.delete(card.dataset.pair);
      dirtyDrafts.delete(card.dataset.pair);
      showSaved(card, row, 'Edits cancelled. The previously saved decision is unchanged.');
      syncWarning();
      return;
    }
    editing.add(card.dataset.pair);
    form.querySelector('fieldset').disabled = false;
    editButton.textContent = 'Cancel edits';
    form.querySelector('output').textContent =
      'Editing a saved decision. The previous value remains until you confirm Save decision.';
  });
  form.addEventListener('submit', event => {
    event.preventDefault();
    if (saved.has(card.dataset.pair) && !editing.has(card.dataset.pair)) return;
    const data = new FormData(form);
    const decision = data.get('decision');
    const evidence = data.get('evidence');
    if (!allowed.has(decision) || !evidence.trim()) {
      form.querySelector('output').textContent = 'Enter supporting evidence or explain why this is unresolved.';
      return;
    }
    if (!window.confirm('Save this decision for pair ' + card.dataset.number + '?')) return;
    const row = {...recordFor(card), decision, evidence, notes: data.get('notes'), reviewer: data.get('reviewer'),
                 saved_at_utc: new Date().toISOString()};
    saved.set(row.pair_id, row);
    editing.delete(card.dataset.pair);
    dirtyDrafts.delete(row.pair_id);
    showSaved(card, row, 'Saved in this tab. Download a backup or export before leaving.');
    changed();
    notice.textContent = 'Decision saved in this tab.';
  });
}

function submissionText() {
  return JSON.stringify(validate({
    schema_version: 1, scenario_manifest_sha256: document.body.dataset.manifest,
    decisions: cards.map(recordFor)
  }), null, 2) + '\n';
}

function uniqueFilename(kind) {
  const nonce = Array.from(crypto.getRandomValues(new Uint8Array(12)),
                           value => value.toString(16).padStart(2, '0')).join('');
  return 'T004D_PAIR_SUBMISSION_' + (kind === 'draft' ? 'DRAFT_' : '') + nonce + '.json';
}

function download(kind) {
  if (!saved.size) {
    notice.textContent = 'Save at least one decision before exporting.';
    return;
  }
  let url;
  let anchor;
  try {
    const name = uniqueFilename(kind);
    url = URL.createObjectURL(new Blob([submissionText()], {type: 'application/json'}));
    anchor = document.createElement('a');
    anchor.href = url;
    anchor.download = name;
    document.body.append(anchor);
    anchor.click();
    lastRequested = name;
    filename.textContent = name;
    verifyDownload.disabled = false;
    notice.textContent = 'Download requested. Check browser Downloads (Ctrl+J) for this exact filename. If blocked or cancelled, keep this tab open and use Copy JSON backup.';
  } catch (error) {
    notice.textContent = 'Export failed: ' + error.message + ' Your saved decisions are still in this tab.';
  } finally {
    if (anchor) anchor.remove();
    if (url) setTimeout(() => URL.revokeObjectURL(url), 60000);
  }
}

document.querySelector('#copy-json').addEventListener('click', async () => {
  if (!saved.size) {
    notice.textContent = 'Save at least one decision before copying JSON.';
    return;
  }
  try {
    const text = submissionText();
    const name = uniqueFilename('draft');
    const field = document.querySelector('#manual-json');
    field.value = text;
    document.querySelector('#manual-backup').hidden = false;
    filename.textContent = name;
    lastRequested = name;
    verifyDownload.disabled = false;
    field.focus();
    field.select();
    try {
      await navigator.clipboard.writeText(text);
      notice.textContent = 'JSON copied. Paste it into a text editor and save as UTF-8 using the filename shown below.';
    } catch {
      notice.textContent = 'Clipboard unavailable. Press Ctrl+C to copy the selected JSON, then save it as UTF-8 using the filename shown below.';
    }
  } catch (error) {
    notice.textContent = 'Could not prepare JSON: ' + error.message;
  }
});

exportButton.addEventListener('click', () => download('review'));
draftButton.addEventListener('click', () => download('draft'));
verifyDownload.addEventListener('click', () => {
  if (!lastRequested || !window.confirm('Have you verified this JSON file exists on disk? ' + lastRequested)) return;
  dirty = false;
  syncWarning();
  verifyDownload.disabled = true;
  notice.textContent = 'You confirmed the JSON file is present: ' + lastRequested;
});
document.querySelector('#restore').addEventListener('change', async event => {
  const input = event.currentTarget;
  const file = input.files[0];
  if (!file) return;
  try {
    if (file.size > 1048576) throw Error('The JSON backup exceeds 1 MiB.');
    const payload = validate(JSON.parse(await file.text()));
    const incoming = payload.decisions.filter(row => row.saved_at_utc);
    if (!incoming.length) throw Error('The backup has no saved decisions.');
    if (incoming.some(row => dirtyDrafts.has(row.pair_id))) throw Error('The backup overlaps an unfinished form. Save that decision before restoring, or clear its fields.');
    if (incoming.some(row => saved.has(row.pair_id) &&
        fields.some(key => saved.get(row.pair_id)[key] !== row[key]))) {
      throw Error('The backup conflicts with saved decisions in this tab. No records were replaced.');
    }
    if (!window.confirm('Restore saved decisions from ' + file.name + '?')) return;
    for (const row of incoming) {
      saved.set(row.pair_id, row);
      showSaved(byId.get(row.pair_id), row, 'Restored from a verified-format JSON backup.');
    }
    syncWarning();
    updateStatus();
    notice.textContent = 'Restored decisions from ' + file.name + '. Existing saved decisions were preserved.';
  } catch (error) {
    notice.textContent = 'Restore failed: ' + error.message;
  } finally {
    input.value = '';
  }
});
updateStatus();
"""


def render_html(pairs):
    def detail(label, value):
        return f"<dt>{escape(label)}</dt><dd>{escape(str(value))}</dd>"

    cards = []
    for row in pairs:
        panels = []
        for side in ("a", "b"):
            keys = [
                ("Record ID", f"record_{side}"), ("Source path", f"source_{side}"),
                ("Publisher label", f"class_{side}"), ("Publisher partition", f"publisher_partition_{side}"),
                ("Scenario A partition", f"original_partition_{side}"), ("Scenario B partition", f"revised_partition_{side}"),
                ("Width", f"width_{side}"), ("Height", f"height_{side}"), ("Format", f"image_format_{side}"),
                ("dHash", f"dhash_{side}"), ("SHA-256", f"sha256_{side}"),
            ]
            uri = "../../" + SOURCE + "/" + quote(row[f"source_{side}"], safe="/")
            filename = row[f"source_{side}"].rsplit("/", 1)[-1]
            panels.append(
                f'<section><h3>Image {side.upper()} · {escape(filename)}</h3>'
                f'<button class="zoom" type="button" aria-label="Toggle zoom for image {side.upper()}" aria-pressed="false">'
                f'<img src="{escape(uri, quote=True)}" alt="{escape(filename, quote=True)}" loading="lazy"></button>'
                "<dl>" + "".join(detail(label, row[key]) for label, key in keys) + "</dl></section>"
            )
        attrs = " ".join(f'data-{name}="{escape(str(value), quote=True)}"' for name, value in (
            ("pair", row["pair_id"]), ("number", row["pair_number"]), ("a", row["record_a"]), ("b", row["record_b"]),
        ))
        cards.append(
            f'<article {attrs}><h2>Pair {row["pair_number"]} of 12</h2><p class="pair-id">{escape(row["pair_id"])}</p>'
            f'<p>dHash distance {escape(row["hamming_distance"])} · {escape(row["filename_relationship"])}'
            f' · {escape(row["evidence_class"])} · {escape(row["augmentation_evidence"])}'
            f' · Cross-label evidence {escape(row["cross_label_evidence"])} · UNRESOLVED</p>'
            '<div class="comparison">' + "".join(panels) + '</div>'
            '<form><fieldset><legend>Human review</legend>'
            '<label>Decision <select name="decision"><option>UNRESOLVED</option>'
            '<option>CONFIRMED_EQUIVALENT</option><option>CONFIRMED_DISTINCT</option></select></label>'
            '<label>Supporting evidence or reason for uncertainty <textarea name="evidence" required></textarea></label>'
            '<label>Reviewer notes <textarea name="notes"></textarea></label>'
            '<label>Reviewer name or ID (optional) <input name="reviewer" type="text"></label>'
            '<button type="submit">Save decision</button></fieldset> '
            '<button class="edit-decision" type="button" hidden>Edit saved decision</button>'
            '<output aria-live="polite"></output></form></article>'
        )
    digest = base64.b64encode(hashlib.sha256(SCRIPT.encode()).digest()).decode()
    style = """
body{font:16px system-ui,sans-serif;color:#172b39;background:#f1f5f7;margin:0 auto;padding:1rem;max-width:1180px}
header,article{background:white;padding:1.3rem;margin:0 0 1rem;border-radius:.65rem}
.comparison{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:1rem}
section{min-width:0;background:#f6f8fa;padding:1rem}dt{font-weight:600}dd{margin:0 0 .5rem;overflow-wrap:anywhere}
.pair-id{overflow-wrap:anywhere}img{width:min(100%,240px);height:auto;display:block}button.zoom{padding:0;background:none;border:0;color:inherit;width:100%;cursor:zoom-in}
button.zoom.enlarged img{width:100%}button.zoom.enlarged{cursor:zoom-out}label{display:block;margin:.6rem 0}
input,textarea,select,button{font:inherit}textarea{display:block;width:min(100%,55rem);min-height:3rem}
output{display:block;margin-top:.5rem}button:not(.zoom){padding:.45rem .7rem}fieldset{margin-top:1rem}
@media(max-width:650px){body,article,section{padding:.5rem}.comparison{gap:.4rem}h3{overflow-wrap:anywhere}}
"""
    return (
        '<!doctype html><html lang="en"><head><meta charset="utf-8">'
        '<meta name="viewport" content="width=device-width, initial-scale=1">'
        f'<meta http-equiv="Content-Security-Policy" content="default-src \'none\'; img-src file:; style-src \'unsafe-inline\'; script-src \'sha256-{digest}\'; base-uri \'none\'; form-action \'none\'">'
        f'<title>Groundnut Scenario B pair review</title><style>{style}</style></head>'
        f'<body data-manifest="{MANIFEST_SHA}"><header><h1>Groundnut Scenario B pair review</h1>'
        '<p>Open this file in a browser from its original project location. Click either image to zoom.'
        ' Use confirmed decisions only with evidence of shared or independent origin. Appearance, filenames, and dHash alone are insufficient.</p>'
        '<p>Save each decision explicitly. Unsaved rows export as unresolved. Draft backups and review exports use unique filenames.</p>'
        '<p>To correct a saved review, restore its JSON backup, choose Edit saved decision, then confirm Save decision. '
        'The imported choice stays unchanged until you explicitly save a replacement.</p>'
        '<p id="review-counts" aria-live="polite"></p><p id="readiness"></p>'
        '<button type="button" id="export">Export review JSON</button> '
        '<button type="button" id="draft">Download draft backup</button> '
        '<button type="button" id="copy-json">Copy JSON backup</button>'
        '<section id="manual-backup" hidden><label>Backup JSON '
        '<textarea id="manual-json" readonly rows="8"></textarea></label>'
        '<p>Copy this text into an editor and save it in a folder you can find, under the suggested '
        '.json filename. Choose UTF-8 and ensure the file extension is .json.</p></section>'
        '<label>Restore a downloaded JSON backup <input id="restore" type="file" accept=".json,application/json"></label>'
        '<p>Last requested filename <output id="export-filename">None</output></p>'
        '<button type="button" id="verify-download" disabled>I found this download on disk</button>'
        '<p id="notice" role="status">Decisions stay in this tab until you download a copy.</p></header>'
        + "".join(cards) + f"<script>{SCRIPT}</script></body></html>\n"
    )


def build(workspace, output):
    pairs, approval = verify_inputs(workspace)
    baseline = baseline_decisions(pairs)
    result = validate_export({"schema_version": 1, "scenario_manifest_sha256": MANIFEST_SHA,
                              "decisions": baseline}, pairs)
    output.mkdir()
    write_csv(output / CSV, DECISION_FIELDS, baseline)
    write_json(output / HOLDS, approval)
    (output / INTERFACE).write_text(render_html(pairs), encoding="utf-8", newline="\n")
    return pairs, result


def read_submission(path):
    if path.name.strip("<>").upper() in {"PATH_TO_EXPORTED_JSON", "ACTUAL_FILE_PATH"}:
        raise ValueError("Replace the placeholder with the actual JSON file shown in browser Downloads (Ctrl+J).")
    if not path.is_file():
        raise ValueError(f"Review export not found: {path}. In browser Downloads (Ctrl+J), use Show in folder and copy the actual file path.")
    try:
        return json.loads(path.read_text(encoding="utf-8-sig"))
    except json.JSONDecodeError as error:
        raise ValueError(
            f"Cannot read review export {path}: invalid JSON at line {error.lineno}, column {error.colno}. "
            "Export again or save the full copied JSON text."
        ) from error
    except (UnicodeError, OSError) as error:
        raise ValueError(f"Cannot read review export {path}: {error}") from error


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("mode", choices=("validate",))
    parser.add_argument("--workspace", type=Path, default=Path.cwd())
    inputs = parser.add_mutually_exclusive_group(required=True)
    inputs.add_argument("--decisions", type=Path, help="Actual path to a viewer-exported JSON")
    inputs.add_argument("--baseline", action="store_true", help="Explicitly validate the pending project baseline")
    args = parser.parse_args()
    try:
        payload = read_submission(args.decisions) if args.decisions else None
    except ValueError as error:
        parser.error(str(error))
    workspace = args.workspace.resolve()
    folder = workspace / "reports/groundnut"
    verify_hashes(folder, {f"{REVIEW}.csv": INPUTS[f"{REVIEW}.csv"]})
    pairs = identified_pairs(read_csv(folder / f"{REVIEW}.csv"))
    if args.baseline:
        payload = {
            "schema_version": 1, "scenario_manifest_sha256": MANIFEST_SHA,
            "decisions": read_csv(folder / CSV),
        }
    try:
        result = validate_export(payload, pairs)
    except ValueError as error:
        parser.error(str(error))
    if result["missing_review"]:
        result["submission_notice"] = f"{result['missing_review']} pairs have no saved review."
    approval = json_from(folder / HOLDS)
    _, verified_approval = verify_inputs(workspace)
    if approval != verified_approval:
        raise ValueError("Recorded approval no longer matches its verified scope and evidence")
    result["approved_holds"] = len(approval["approved_holds"])
    result["approval_scope"] = "USER_APPROVED_HOLDS_ONLY"
    result["materialization"] = "BLOCKED"
    print(json.dumps(result, indent=2, sort_keys=True))


if __name__ == "__main__":
    main()
