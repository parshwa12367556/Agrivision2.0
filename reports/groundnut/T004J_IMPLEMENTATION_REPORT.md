# T004-J Scenario G Human Review Workflow

**Status: implemented; review and approval remain pending.** No real pair decisions, signed approvals, materialized dataset, or training run were created.

## Deliverables

- [Offline review interface](T004J_SCENARIO_G_REVIEW.html) embeds the pinned 25-pair inventory and opens the original local images. It shows stable IDs, filenames, labels, partitions, dHash values, record hashes, and historical context without pre-populating a decision.
- [Review workflow](T004J_SCENARIO_G_REVIEW.js) provides explicit save/edit, draft backup, JSON import, clipboard copy, unique export names, saved/unsaved/unresolved counts, and a before-leaving warning for unbacked changes.
- [Versioned review schema](T004J_SCENARIO_G_PAIR_REVIEW.schema.json) and the Python Scenario G validator bind final records to the manifest and inventory hashes and require exactly the expected 25 pair IDs, reviewer attestations, pair evidence, timestamps, source references, and explicit UNKNOWN-provenance acknowledgements.
- [Unsigned approval checklist](T004J_UNSIGNED_SCENARIO_G_APPROVAL_CHECKLIST.md) contains the 18 existing holds, required owner and independent-reviewer attestations, risk disposition fields, and the bundle hash ledger. It is not an approval.
- Synthetic-only browser fixtures are in [tests/fixtures/](../../tests/fixtures/); the Python validator regression cases are in [test_groundnut_scenario_g_gate.py](../../tests/test_groundnut_scenario_g_gate.py).

## Verification

- Scenario G manifest SHA-256: `2dadc6830da158299ac06a5238a4f8e978f19b2a6be37b0ad59dd04ee94cf339`.
- Pair-inventory SHA-256: `a6179252e5559969d5d8e30f2cb9cdd4cd34b044b5508853102da8b3294e527f`.
- All 22 local artifact hashes listed in the unsigned checklist were recomputed; no mismatches were found.
- The real interface opened with **0 saved / 25 unsaved / 0 unresolved** and export disabled. It rendered all 25 pairs; all 50 original local images loaded successfully. No real review fields were entered.
- With synthetic records only, the browser workflow saved two explicit `UNRESOLVED` decisions, enabled final export after the synthetic attestations and risk disposition were supplied, passed its final-payload validation, and displayed distinct filenames for repeated exports. Clipboard backup produced parseable JSON preserving both records; importing a separate synthetic backup restored its saved decision without replacing existing decisions.
- The integrated browser did not expose a download event for the generated JSON, despite the interface displaying “Download requested” and a unique filename. Clipboard backup and import were verified. A reviewer must save and verify the actual final export file before treating it as a submission.
- The synthetic Python validator integration and rejection tests are included in the automated test suite.

Commands run:

| Command | Result |
|---|---|
| `python -m pytest -q` | 95 passed |
| `python -m ruff check src tests` | Passed |
| `python -m pip check` | No broken requirements |

`TRAINING_ENABLED` remains `False`, and the notebook's default `SELECTED_SCENARIO` remains `B`.

## Research and approval boundaries

Historical T004-D submissions are audit context only. They are not imported as Scenario G decisions. Pair similarity, filenames, dHash values, class labels, and precautionary grouping do not establish ancestry or equivalence. Original-image ancestry, capture identity, specimen identity, and augmentation lineage remain `UNKNOWN` unless supported by human-reviewed evidence.

The interface's typed attestations are not cryptographically verified. Identity and authority must be checked independently. The final review record is not a selection or materialization authorization; the unsigned checklist cannot grant approval.

## Remaining human actions

1. Open the interface from its original project location and review all 25 pairs against the original images. Record pair-specific observations, cited evidence, reviewer identity, and all required UNKNOWN acknowledgements. Historical decisions must not be copied as G decisions without independent review.
2. Resolve or explicitly leave each relationship `UNRESOLVED`; provide an evidence-backed risk disposition. Do not treat unresolved risks as automatically accepted.
3. Complete and save the final G-bound review export, then verify its manifest and inventory hashes and run the Scenario G review validator against the actual saved file.
4. Review and explicitly reaffirm all 18 holds for Scenario G. Complete separate dataset-owner and independent-reviewer attestations and the selection, unresolved-risk, and materialization decisions in a new approval document; independently verify the signatories and compute the external approval-file SHA-256.
5. Only after the required approval gates pass may a separate task consider materialization. Record and verify output hashes and counts before readiness validation.
6. Training remains unauthorized. Any future run requires a separate training authorization bound to verified readiness outputs; the internal test partition must remain outside the training tree.
