# T004-D final evidence audit

**Audit date:** 2026-12-05

**Scope:** Evidence adequacy for the twelve submitted `CONFIRMED_EQUIVALENT` decisions only. No human decision, image, partition, or readiness gate was changed.

## Executive finding

The JSON is structurally valid and maps to the twelve stable Scenario B pairs, but **none of the twelve equivalence claims is scientifically substantiated by the evidence or notes submitted**. Every evidence field and note is a short generic assertion. None cites verifiable source-image ancestry, an augmentation record, specimen/capture metadata, or another provenance source that would establish that a pair represents the same source image or specimen.

This is an evidence audit, not a replacement decision: all twelve submitted decisions remain unchanged in the preserved JSON. Flag all twelve for human reconsideration before any split revision.

## Integrity and structural validation

- Submitted file: `C:\Users\patil\Downloads\T004D_PAIR_SUBMISSION_87ee033b957126cb1908e34c.json`
- Byte-identical audit copy: [T004D_PAIR_SUBMISSION_87ee033b957126cb1908e34c_ORIGINAL.json](audit/T004D_PAIR_SUBMISSION_87ee033b957126cb1908e34c_ORIGINAL.json)
- Submission and audit-copy SHA-256: `ae8fa0df42c754a1170d997c9696dd235e45355492ebf25b2a37d05ee924acc9`
- Scenario B manifest SHA-256 in the submission and verified project inputs: `b418bb1e165c338721872cbbe8bf7d2ed6dc520a808fba8d9d1aa34fa159351b`
- Pair IDs: 12 unique IDs; all match the verified Scenario B inventory in order.

The existing validator accepted the submission and reported:

| Metric | Result |
|---|---:|
| Candidate pairs | 12 |
| Saved reviews | 12 |
| Claimed confirmed equivalent | 12 |
| Confirmed distinct | 0 |
| Unresolved | 0 |
| Cross-partition equivalent claims | 12 |
| Missing saved reviews | 0 |
| Partition readiness | `NOT_READY_SPLIT_REVISION_REQUIRED` |
| Materialization | `BLOCKED` |

These are structural counts, not a scientific endorsement. The validator verifies schema, manifest hash, exact pair and record IDs, allowed choice, timestamp format, and non-empty evidence for saved decisions. It does not evaluate whether the text demonstrates ancestry or provenance; consequently, all twelve generic comments pass the structural evidence-presence check.

## Evidence and reviewer-note audit

`A ↔ B` identifies the image filenames shown for the stable pair. Scenario B partitions below are the current proposed assignments. Reviewer identity is blank for all twelve rows. Text in quotation marks is the submitted text; where noted, `(one trailing space)` records whitespace present in the JSON.

| # | Stable pair ID | Images A ↔ B | Scenario B partitions | Submitted decision | Supporting evidence | Reviewer notes | Evidence adequacy |
|---:|---|---|---|---|---|---|---|
| 1 | `groundnut-b-pair-ec79b351ef67953d05f5e7b0dec74f1964b0a2682cde3f1f7759e5403df553ad` | `dr_4_419.jpg` ↔ `dr_4_1473.jpg` | test ↔ train | `CONFIRMED_EQUIVALENT` | “it is better and ok” | “ok” | **Unsupported.** No source or provenance is identified. |
| 2 | `groundnut-b-pair-4fb1d6a3af9940f255f0b0e158dacbb05e8e8156b41e16382e2e48b98e065f88` | `dr_2_8509.jpg` ↔ `dr_2_1942.jpg` | val ↔ test | `CONFIRMED_EQUIVALENT` | “it is better and ok” | “ok” | **Unsupported.** No source or provenance is identified. |
| 3 | `groundnut-b-pair-18b12cf16533e3738155e8fbd2c1ee5fd24919b09aeb81313b2e655835d0d5b5` | `dr_0_3312.jpg` ↔ `dr_0_9640.jpg` | val ↔ train | `CONFIRMED_EQUIVALENT` | “it is better and ok” | “ok” | **Unsupported.** No source or provenance is identified. |
| 4 | `groundnut-b-pair-59cde4b7a953775d33d7c2eb89d89f166402de72f0497460cdef424e6762a0fa` | `dr_2_5107.jpg` ↔ `dr_2_5681.jpg` | val ↔ test | `CONFIRMED_EQUIVALENT` | “it is better and ok” | “ok” | **Unsupported.** No source or provenance is identified. |
| 5 | `groundnut-b-pair-9d1fd8bed423299932e1846dc5ac25989716c2df3aa42def3cc8bfbe3299f566` | `dr_1_710.jpg` ↔ `dr_1_1202.jpg` | test ↔ train | `CONFIRMED_EQUIVALENT` | “it is better and ok” | “ok” | **Unsupported.** No source or provenance is identified. |
| 6 | `groundnut-b-pair-d36f6cae0379177d962517b7c56fce12df4438c9e8717e8c7c867a04c26c1cca` | `dr_4_3852.jpg` ↔ `dr_4_2530.jpg` | test ↔ train | `CONFIRMED_EQUIVALENT` | “it is better and ok” | “ok” | **Unsupported.** No source or provenance is identified. |
| 7 | `groundnut-b-pair-fe1fa82e0f4719525bfa091259cc5c7cc53a4295bf60a8ecfe97fd3aabdd1a45` | `dr_2_1507.jpg` ↔ `dr_2_4442.jpg` | train ↔ test | `CONFIRMED_EQUIVALENT` | “it is better and ok” | “ok” | **Unsupported.** No source or provenance is identified. |
| 8 | `groundnut-b-pair-de30562e1d9c21dc4ba80ab014a6f07d214e41b936d2063737b601414dff8b58` | `dr_2_6345.jpg` ↔ `dr_2_1347.jpg` | train ↔ test | `CONFIRMED_EQUIVALENT` | “it is better and ok” | “it is better and ok” | **Unsupported.** The note repeats the assertion; it adds no source or provenance. |
| 9 | `groundnut-b-pair-3b61a8a072b7d580153324fd498e7137abff91cae5f2985b00d657833c879603` | `dr_3_4049.jpg` ↔ `dr_3_6554.jpg` | train ↔ test | `CONFIRMED_EQUIVALENT` | “it is better and ok” | “it is better” (one trailing space) | **Unsupported.** No source or provenance is identified. |
| 10 | `groundnut-b-pair-2c3554b565dd58bfb0e77c298c2054132ab5923423fc2ae1c86e48c176ec1278` | `dr_3_7337.jpg` ↔ `dr_3_4596.jpg` | train ↔ test | `CONFIRMED_EQUIVALENT` | “it is better and ok” | “it is better” (one trailing space) | **Unsupported.** No source or provenance is identified. |
| 11 | `groundnut-b-pair-c0ff780c41eccbcf55e025ada526c47396cefb7eb7f1bd7d6f0c451228292439` | `dr_3_9052.jpg` ↔ `dr_3_3553.jpg` | train ↔ test | `CONFIRMED_EQUIVALENT` | “it is better” (one trailing space) | “it is better and ok” | **Unsupported.** No source or provenance is identified. |
| 12 | `groundnut-b-pair-6c25a9ebd20882ddb6e3fdf64843ca3e21ad8029e8108343cf1f86d225d5216a` | `dr_0_3073.jpg` ↔ `dr_0_2586.jpg` | train ↔ val | `CONFIRMED_EQUIVALENT` | “it is better and ok” | “it is ok” | **Unsupported.** No source or provenance is identified. |

All records have save timestamps, which establish that a saved record was exported, not that its scientific assertion is true. None names a source image, source record, augmentation operation, capture, specimen, or provenance artifact. The comments “it is better,” “it is ok,” and their combination do not describe a reproducible observation or support a relationship finding.

## Cross-check against Scenario B evidence

The verified pair inventory marks every candidate `UNCERTAIN`, `NO_VERIFIED_ANCESTRY`, `SHARED_PATTERN_PREFIX`, and with `cross_label_evidence=0`. The dHash distances are 3–5. The inventory supplies source record IDs, file paths, SHA-256 hashes, and current partition assignments. Those hashes verify the bytes of each image; they do **not** establish common ancestry, specimen identity, or an augmentation chain.

The project’s [T004-B research limitations](T004B_RESEARCH_LIMITATIONS.md) state that original-image ancestry and specimen identity are unknown and that filename patterns and small dHash distances are heuristics, not proof. The [T004-C remaining-pair inventory](T004C_REMAINING_12_PAIRS.csv) records the same lack of verified ancestry and unresolved relationship status. No submitted evidence or notes point to contrary provenance.

## Partition implications and disposition

Structurally, all twelve submitted claims cross a Scenario B boundary: eight train↔test, two val↔test, and two train↔val. This explains the validator’s `NOT_READY_SPLIT_REVISION_REQUIRED` result. Scientifically, **zero claims are adequately supported by this submission**, so this audit does not treat any pair as an established equivalent group and does not infer a split change from the assertions alone.

If a human later substantiates any relationship with verifiable provenance, that relationship would connect its two currently separate partitions and should be considered in a future split revision. No revised split is generated here. The twelve decisions are left exactly as submitted for human reconsideration; materialization remains blocked. No image, Scenario B assignment, approval, readiness check, or Colab training was changed or performed.

## Automated tests and commands

- Validator command: `python -m agrivision.datasets.groundnut_decisions validate --decisions 'C:\Users\patil\Downloads\T004D_PAIR_SUBMISSION_87ee033b957126cb1908e34c.json'` — exited 0 with the structural results above.
- Full automated suite: `python -m pytest -q` — **61 passed in 3.86s**.
