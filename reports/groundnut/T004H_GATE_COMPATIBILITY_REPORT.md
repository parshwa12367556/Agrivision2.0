# T004-H Final Gate Compatibility and Approval Readiness

**Disposition: BLOCKED — Scenario G is a proposal only.** No approval exists for selecting or materializing G. No gate was changed, no dataset was materialized, and model training was not enabled or run.

## Gate compatibility finding

The current materializer is not a safe Scenario G gate. In [`require_approval`](../../src/agrivision/datasets/groundnut_split.py#L276), the approval hash and scenario/manifest checks are conditional on `proposal.scenario == "B"`. For other values there is no allowlist, no required external approval-document hash, and no check that the decision names the same scenario or binds the actual manifest hash. The generic checks still require an explicit CLI flag, a separate approval file, a nonempty reviewer string, exact proposal/policy hashes, a provisional proposal, matching bundle artifact hashes, `materialization == "APPROVED"`, and record decisions matching all policy holds. However, these checks do not substitute for scenario and manifest binding.

This is a permissive non-B fall-through, not support for arbitrary scenarios. The G manifest is not directly consumable by the current materializer: B's five-file bundle uses `candidate_family_id`, while G uses `scenario_g_component_id`; [`validate_rows`](../../src/agrivision/datasets/groundnut_split.py#L145) and [`materialize`](../../src/agrivision/datasets/groundnut_split.py#L340) are built around the B schema and set expected partition counts only for B. G therefore has neither a compatible bundle nor an enforced G count gate. Do not call the materializer for G.

### Approval document and digest contract

There is no formal JSON Schema for materialization approvals in the repository. The actual contract is implemented procedurally in `require_approval`:

- The caller supplies `--approve-materialization`, an approval file, and (for B) its separately computed SHA-256. If supplied, the digest is checked against the exact approval-file bytes.
- For B only, the approval must name scenario `B` and a manifest SHA-256 equal to both the proposal's declared digest and the actual manifest bytes.
- All scenarios pass the generic reviewer/proposal/policy/bundle/hold checks described above. The implementation does not validate approval `schema_version`, status, signature, authorization date, or reviewer role.
- The current G draft uses a nested `reviewer` object and separate selection/materialization/training fields; the materializer expects a top-level reviewer string, `materialization: "APPROVED"`, and a `record_decisions` map. The G draft is unsigned and is not an approval accepted by the current gate.

The B-focused behavior is covered by [`test_approval_requires_explicit_selection_and_external_document_hash`](../../tests/test_groundnut_preflight.py#L70). Existing readiness tests exercise B fixtures in [`test_training_readiness.py`](../../tests/test_training_readiness.py); there is no test that rejects arbitrary non-B scenarios in `require_approval`.

## Readiness and Colab assumptions

[`validate_training_readiness`](../../src/agrivision/training/readiness.py#L112) is explicitly B-only: it requires a complete T004-D export of exactly 12 pairs, checks `proposal.scenario == "B"`, binds the proposal and actual manifest to the supplied digest, checks the policy digest, and enforces fixed B class mappings and partition counts. It then uses B `candidate_family_id` rows, the B hold policy and the separate test-tree checks. G's 25-pair review inventory and `scenario_g_component_id` schema cannot pass this readiness contract.

The Colab notebook's setup cell (cell 1) pins `SCENARIO_B_BUNDLE`; its readiness cell (cell 11) calls `validate_training_readiness` with that bundle. The training cell (cell 15) records B-specific dataset and manifest names. `TRAINING_ENABLED` is `False`, and `train_groundnut` refuses to run while it is false. These gates must remain unchanged until an independently validated G path exists.

## Reverified Scenario G data

The manifest SHA-256 was verified as `2dadc6830da158299ac06a5238a4f8e978f19b2a6be37b0ad59dd04ee94cf339`. All 10,361 manifest source-image SHA-256 values were checked against the raw source files; the source archive bytes also match `b15a69b3ce431ae239e96d94fd2d68b02f6a4fb95e70c7c419c8860e42b387c3`. The six-class mapping and exact counts are:

| Class (index) | Train | Validation | Test |
|---|---:|---:|---:|
| early_leaf_spot_1 (0) | 1,211 | 260 | 260 |
| early_rust_1 (1) | 1,031 | 221 | 221 |
| healthy_leaf_1 (2) | 1,304 | 279 | 279 |
| late_leaf_spot_1 (3) | 1,328 | 284 | 284 |
| nutrition_deficiency_1 (4) | 1,160 | 249 | 248 |
| rust_1 (5) | 1,207 | 258 | 259 |
| **Total** | **7,241** | **1,551** | **1,551** |

The 10,361 records reconcile to 10,343 assigned and 18 held. The unchanged holds record is Scenario B-scoped and does not itself approve applying those holds to G. All 1,715 near-duplicate candidate relationships and the 10 exact-SHA groups (20 records) were checked against their input/output digests. G has zero assigned-endpoint cross-partition candidate relationships; two candidate relationships have a held endpoint. Exact duplicate groups do not cross partitions.

These are integrity and screening results, not proof of scientific independence. The graph edges remain precautionary, not confirmed equivalence or ancestry. Image ancestry, specimen/capture identity, and augmentation lineage remain UNKNOWN. The 12 current ledger pairs remain UNRESOLVED; 13 additional candidates have no recorded human decision. Preserved historical submission assertions are not accepted as validated decisions.

The prior [25-pair checklist](./T004H_APPROVAL_PREFLIGHT/T004H_EVIDENCE_RESOLUTION_CHECKLIST.md) was not modified in this work; its current SHA-256 is `afb0f46931b91bdd49cafef6d5d200a939858cbc09ad2b57c24a28eb6c8fde54`. The [current decision ledger](./T004D_PAIR_DECISIONS.csv) and preserved historical submissions also remain unchanged.

## Required implementation before G readiness

Do not weaken the existing B gate. Implement a versioned scenario registry and distinct B/G validators:

1. Reject unknown scenario identifiers before approval processing. Require the approval's scenario to equal the proposal scenario, for every supported scenario.
2. Require the external approval-document SHA-256 for every scenario; validate the bytes, a versioned schema, reviewer roles/signatures/dates, and separate selection/materialization/training decisions.
3. Bind a G authorization to the exact G manifest, G proposal, source archive, exclusion policy, explicit G hold disposition, G verification summary, both candidate audits and their inputs, the current 12-pair ledger, preserved historical-submission hashes, and the 25-pair review inventory/checklist.
4. Add a G bundle schema for `scenario_g_component_id`; validate unique record IDs, all 18 hold records, per-image source hashes, component and exact-SHA integrity, all 1,715 candidate relationships, six-class mapping/counts, output paths, and an independent test tree. Enforce G's expected counts rather than passing `expected_counts=None`.
5. Add a G-bound human-review export for all 25 relationships. Preserve unresolved states as unresolved; require reviewers to explicitly accept or remediate the evidence gaps and reaffirm or reject the B-scoped holds for G.
6. Only after the G readiness gate passes, update the Colab handoff to select a validated scenario-specific bundle. Keep `TRAINING_ENABLED = False` until a separate, hash-bound training authorization is obtained.

Suggested regression tests:

- Reject scenario identifiers outside an explicit allowlist; reject missing, mismatched, or stale approval SHA-256 values for both B and G.
- Reject approval scenario/manifest mismatches and each mismatched proposal, policy, archive, hold, audit, review-ledger, and inventory digest.
- Prove current B approval behavior remains unchanged; prove G requires its own bundle schema, reviewer decisions, explicit hold disposition, counts, and component/exact-hash integrity.
- Reject G readiness for incomplete 25-pair review, unresolved approvals, incorrect class/split counts, bad source hashes, or a test tree nested under train/validation.
- Prove materialization makes no file changes on any failed gate, and training remains disabled until its separate authorization passes.

## Unsigned authorization template

The expanded [Scenario G authorization template](./T004H_GATE_COMPATIBILITY_AUTHORIZATION_TEMPLATE.json) binds the manifest, proposal, archive, B-scoped policy/holds reference, verification and candidate audits, source inventories/provenance, B/C baselines, decision ledger, historical submissions, and existing 25-pair review artifacts. Reviewer identities, comments, dates, signatures, and authorization fields are blank; decisions are explicitly pending; materialization and training are not authorized. The template is not compatible with the current B-only approval parser and must not be used to invoke it.

## Validation and next human actions

- Full automated suite: **72 passed**.
- Ruff: **all checks passed**.
- Dependency consistency: **no broken requirements**.
- Read-only data verification: **10,361/10,361 source hashes matched**; manifest, archive, candidate-audit, and exact-duplicate digests matched.

Before any G materialization, the dataset owner and an independent reviewer must resolve or explicitly retain as unresolved the 25 relationships, decide whether to accept or remediate UNKNOWN ancestry/specimen/augmentation lineage, review and accept/reject the precautionary graph grouping, select/reject the exact G manifest and proposal, and explicitly reaffirm/reject the 18 B-scoped holds for G. Then the G-specific gates and tests above must be implemented and independently validated. Materialization needs its own signed, hash-bound authorization; training requires a separate later approval. No approval, materialization, or training occurred in this task.
