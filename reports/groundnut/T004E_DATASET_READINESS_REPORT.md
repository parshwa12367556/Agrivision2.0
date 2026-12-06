# T004-E dataset readiness and leakage-risk assessment

**Assessment date:** 2026-12-05
**Readiness:** **BLOCKED**
**Materialization:** **NOT AUTHORIZED; NOT PERFORMED**
**Training:** **NOT AUTHORIZED; NOT STARTED**

## Executive decision

The newest non-draft T004-D export is structurally valid but does not scientifically substantiate its twelve `CONFIRMED_EQUIVALENT` findings. Each evidence field says only “it is better and ok”; the notes are similarly generic. No entry cites image ancestry, an augmentation record, specimen/capture metadata, or another verifiable provenance source. The validation CLI accepts the records because evidence is present and structurally valid, not because it establishes the truth of the claims.

The export claims twelve cross-partition equivalences, so the structural result is `NOT_READY_SPLIT_REVISION_REQUIRED` and the existing training-readiness gate refuses it. This assessment also finds the underlying relationship unresolved: unsupported claims neither prove equivalence nor prove independence. Scenario B must not be used for materialistatuzation or training on this evidence. A future split revision is not generated here; first obtain defensible human evidence, then revise and review the split if supported relationships cross partition boundaries.

## Newest review status and integrity

The newest non-draft file in Downloads was selected by export modification time and latest saved-review timestamp. The separate `T004D_PAIR_SUBMISSION_DRAFT_...json` file was not treated as a final submission.

- Newest submission: `C:\Users\patil\Downloads\T004D_PAIR_SUBMISSION_0bd4a5dec0a40354f020d889.json`
- Latest saved review timestamp: `2026-12-05T13:49:45.137Z`
- Submission preserved byte-for-byte at [T004D_PAIR_SUBMISSION_0bd4a5dec0a40354f020d889_ORIGINAL.json](audit/T004D_PAIR_SUBMISSION_0bd4a5dec0a40354f020d889_ORIGINAL.json)
- Submission and audit-copy SHA-256: `3f86c5b14f7386d04e05f8181e307ec8543dae403aa5f16ed96219602c53b994`
- Scenario B manifest SHA-256 in the submission and verified project inputs: `b418bb1e165c338721872cbbe8bf7d2ed6dc520a808fba8d9d1aa34fa159351b`
- Pair IDs: 12 unique, ordered IDs match all 12 stable Scenario B pairs and their record IDs.
- Reviewer identity: blank on all 12 records.

The existing validator exited successfully and reported:

| Metric | Result |
|---|---:|
| Candidate pairs | 12 |
| Saved reviews | 12 |
| `CONFIRMED_EQUIVALENT` | 12 |
| `CONFIRMED_DISTINCT` | 0 |
| `UNRESOLVED` | 0 |
| Cross-partition equivalent claims | 12 |
| Missing saved reviews | 0 |
| Partition readiness | `NOT_READY_SPLIT_REVISION_REQUIRED` |
| Materialization | `BLOCKED` |

This structural success must not be interpreted as scientific validation. The separate [T004-D final evidence audit](T004D_FINAL_EVIDENCE_AUDIT.md) documents the prior export’s same generic evidence pattern. The newest export changes some notes, but none adds provenance or pair-specific observations.

The existing `validate_review_export` readiness gate was also run against this export and refused it: `T004-D review is incomplete or requires a Scenario B revision`.

## Evidence adequacy for newest export

Every row’s submitted evidence is exactly “it is better and ok”. Notes vary, as listed below; all remain generic and provide no source citations. The pair metadata independently continues to classify all twelve candidates as `UNCERTAIN`, `NO_VERIFIED_ANCESTRY`, and `SHARED_PATTERN_PREFIX`, with dHash distances 3–5. These metadata and hashes identify the files and screening signals; they do not prove common ancestry or specimen identity.

| # | Stable pair ID | Scenario B boundary crossed | Submitted decision | Evidence | Reviewer notes | Assessment |
|---:|---|---|---|---|---|---|
| 1 | `groundnut-b-pair-ec79b351ef67953d05f5e7b0dec74f1964b0a2682cde3f1f7759e5403df553ad` | test ↔ train | `CONFIRMED_EQUIVALENT` | “it is better and ok” | “ok” | Unsupported; no verifiable provenance. |
| 2 | `groundnut-b-pair-4fb1d6a3af9940f255f0b0e158dacbb05e8e8156b41e16382e2e48b98e065f88` | val ↔ test | `CONFIRMED_EQUIVALENT` | “it is better and ok” | “it is better” (one trailing space) | Unsupported; no verifiable provenance. |
| 3 | `groundnut-b-pair-18b12cf16533e3738155e8fbd2c1ee5fd24919b09aeb81313b2e655835d0d5b5` | val ↔ train | `CONFIRMED_EQUIVALENT` | “it is better and ok” | “it is ok” | Unsupported; no verifiable provenance. |
| 4 | `groundnut-b-pair-59cde4b7a953775d33d7c2eb89d89f166402de72f0497460cdef424e6762a0fa` | val ↔ test | `CONFIRMED_EQUIVALENT` | “it is better and ok” | “it is better and ok” | Unsupported; note repeats the claim. |
| 5 | `groundnut-b-pair-9d1fd8bed423299932e1846dc5ac25989716c2df3aa42def3cc8bfbe3299f566` | test ↔ train | `CONFIRMED_EQUIVALENT` | “it is better and ok” | “ok” | Unsupported; no verifiable provenance. |
| 6 | `groundnut-b-pair-d36f6cae0379177d962517b7c56fce12df4438c9e8717e8c7c867a04c26c1cca` | test ↔ train | `CONFIRMED_EQUIVALENT` | “it is better and ok” | “it is better and ok” | Unsupported; note repeats the claim. |
| 7 | `groundnut-b-pair-fe1fa82e0f4719525bfa091259cc5c7cc53a4295bf60a8ecfe97fd3aabdd1a45` | train ↔ test | `CONFIRMED_EQUIVALENT` | “it is better and ok” | “better” | Unsupported; no verifiable provenance. |
| 8 | `groundnut-b-pair-de30562e1d9c21dc4ba80ab014a6f07d214e41b936d2063737b601414dff8b58` | train ↔ test | `CONFIRMED_EQUIVALENT` | “it is better and ok” | “it is better and ok” | Unsupported; note repeats the claim. |
| 9 | `groundnut-b-pair-3b61a8a072b7d580153324fd498e7137abff91cae5f2985b00d657833c879603` | train ↔ test | `CONFIRMED_EQUIVALENT` | “it is better and ok” | “it is better and ok” | Unsupported; note repeats the claim. |
| 10 | `groundnut-b-pair-2c3554b565dd58bfb0e77c298c2054132ab5923423fc2ae1c86e48c176ec1278` | train ↔ test | `CONFIRMED_EQUIVALENT` | “it is better and ok” | “better and ok” | Unsupported; no verifiable provenance. |
| 11 | `groundnut-b-pair-c0ff780c41eccbcf55e025ada526c47396cefb7eb7f1bd7d6f0c451228292439` | train ↔ test | `CONFIRMED_EQUIVALENT` | “it is better and ok” | “ok” | Unsupported; no verifiable provenance. |
| 12 | `groundnut-b-pair-6c25a9ebd20882ddb6e3fdf64843ca3e21ad8029e8108343cf1f86d225d5216a` | train ↔ val | `CONFIRMED_EQUIVALENT` | “it is better and ok” | “it is better and ok” | Unsupported; note repeats the claim. |

The boundaries comprise eight train↔test pairs, two val↔test pairs, and two train↔val pairs. If these claims were later substantiated, each confirmed relationship would connect currently separate partitions and require group-aware split consideration. At present, the claims do not establish leakage, but the absence of ancestry and augmentation records prevents the assessment from ruling it out. The [T004-B research limitations](T004B_RESEARCH_LIMITATIONS.md) describe the source ancestry and specimen independence as unknown.

## Scenario B disposition and leakage safeguards

Scenario B remains a **proposed, unmaterialized split**, not an approved training dataset. It may be retained for review and planning only. Do not treat the validator’s claimed equivalences as established groups, and do not infer independence from their weak evidence. The readiness result is blocked pending human reconsideration and appropriate split review.

For any future split:

- Establish source-image, specimen, capture, and augmentation lineage before assigning partitions; group descendants of a shared original together before augmentations or crops are generated.
- Keep exact-byte hashes for integrity and use near-duplicate tools only to flag candidates for review. Filename prefixes and dHash similarity alone are not equivalence proof.
- Re-run exact-duplicate and near-duplicate cross-partition audits after any approved grouping or split revision.
- Freeze validation and internal-test partitions before model selection. Use validation only for tuning; do not train on or tune against the internal test.
- Report the internal test as a same-publisher evaluation, not independent field generalization.

## Materialization preflight checklist

Current proposed outcome after the 18 reversible holds is 10,343 eligible images: 7,241 train, 1,551 validation, and 1,551 internal test. `data\processed` currently contains only `.gitkeep`; no processed dataset is present. The 18-hold scope does not itself authorize materialization.

Before any materialization, a human must complete the review/remediation steps below and separately authorize Scenario B. Then the existing gate requires all of the following:

- [ ] Revalidated, complete T004-D export; all stable IDs and manifest hash match; no evidence-adequacy issues remain unreviewed; no supported equivalence crosses partitions without a separately reviewed split revision.
- [ ] Verified source archive SHA-256: `b15a69b3ce431ae239e96d94fd2d68b02f6a4fb95e70c7c419c8860e42b387c3`.
- [ ] Approved Scenario B manifest SHA-256: `b418bb1e165c338721872cbbe8bf7d2ed6dc520a808fba8d9d1aa34fa159351b`.
- [ ] Exclusion policy SHA-256: `b8b52343828de82c4a6bfa1725bb673d9e44321ee489258bfc2c6c26d4154a42`.
- [ ] Proposal SHA-256: `e4429339ed9f704567a1a2ce20afe02e690298d94fb3045a79f2bc72c514aaa3`.
- [ ] Approved holds record SHA-256: `de83aa657ea9298f005bea9a2e3be6fb3c8aec3a9bf8c8474e70fa56ce66c1e7`; all 18 hold decisions match the reviewed policy.
- [ ] A separate human-authored approval document selects Scenario B and its exact manifest hash, matches the proposal and policy hashes, names a reviewer, and explicitly approves every hold. Preserve its SHA-256 separately.
- [ ] Execute only through the existing `materialize` gate with `--approve-materialization`, the separate approval file, and its matching `--approval-sha256`; do not bypass these checks.
- [ ] Verify materialized image bytes and exact class folders/counts against the approved manifest. Keep test physically separate from train/validation.

The separate approval document is currently absent; the existing T004-C approval/preflight reports explicitly leave materialization blocked. The approved holds record is not a materialization approval.

## Colab training prerequisites

Training must remain disabled until materialization and readiness validation pass. Current workspace checks show:

- `data\processed` contains only `.gitkeep`; no approved materialized data is staged.
- No local `yolov8n-cls.pt` checkpoint was found in the repository; the notebook requires locally staged, checksum-verified weights and performs no weight download.
- Notebook variables for the review export, materialization approval/hash, approved manifest/policy hashes, archive, and train/validation/test roots are unset. `TRAINING_ENABLED = False`.
- The existing classification configuration uses YOLOv8n-cls, 224-pixel inputs, seed 42, and configurable epochs/batch size (planning defaults: 50/16). Only the train/validation root may be passed to Ultralytics.
- Notebook dependency installation is opt-in: inspect the runtime-specific pip dry run first, keep the runtime Torch/torchvision pair constrained, and pass non-training CPU/CUDA operator smoke tests.
- Earlier task context reported a Tesla T4 with CUDA; the more recent T005-B report did not establish a live Colab runtime. Re-run runtime/GPU/storage and CUDA operator checks in the actual runtime before any future training task.
- Keep the independent test tree out of training and model selection. Save run configuration, source commit, dataset/manifest hashes, environment and verified checkpoint metadata for reproducibility.

The readiness gate requires the validated review, explicit materialization approval, exact archive/manifest/policy hashes, the six-class map and expected counts, verified materialized bytes, and a separate checksum-verified test root. A passing dependency or GPU check cannot substitute for these data and approval gates.

## External test dataset requirement

Scenario B’s internal test is drawn from the same publisher dataset and cannot establish external generalization. Before making field-performance claims, collect a separate, independently sourced Groundnut field-image test set with documented source, capture, and specimen provenance; verify labels; and check it for overlap with the training publisher and known source images. Split at the specimen/source level before creating augmentations. Seal the external set from training, threshold/model selection, and routine tuning; evaluate it once under a documented protocol and report its class distribution and limitations. No such external test set is currently documented in this workspace.

## Human remediation and next actions

1. Reopen the [T004D review interface](T004D_REVIEW_INTERFACE.html) and import the newest preserved submission using its restore control.
2. Human-review each of the twelve pairs. Replace generic assertions with specific, auditable observations and cite actual provenance records where available. If evidence cannot establish equivalence or distinctness, record the honest unresolved outcome and reason. Do not invent ancestry.
3. Export a new JSON without overwriting the preserved original, then validate it:

   ```powershell
   Set-Location -LiteralPath 'C:\Users\patil\Documents\AgriVision-2-Foundation'
   python -m agrivision.datasets.groundnut_decisions validate --decisions 'C:\Users\patil\Downloads\T004D_PAIR_SUBMISSION_<new>.json'
   ```

4. If any evidence-supported relationship still crosses partitions, request a separate Scenario B grouping/split revision and review its manifest and leakage checks. Do not materialize from the current proposal.
5. After review and any split revision, obtain the separate explicit materialization authorization described above. Only then run the existing materialization and data-integrity checks.
6. Separately stage checksum-verified YOLOv8n-cls weights, revalidate all Colab runtime dependencies and GPU operators, and obtain a distinct training go-ahead before considering training.

No human decision was changed, no authorization was created, no partition or image was modified, no dataset was materialized, and no training was started.

## Automated test result

`python -m pytest -q` — **61 passed in 2.90s**.
