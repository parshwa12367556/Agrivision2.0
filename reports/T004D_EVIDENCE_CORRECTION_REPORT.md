# T004-D evidence correction status

## Outcome

The supplied submission was preserved and revalidated, but there are no human corrections to export yet. I did not change any decision, invent evidence, or create a corrected JSON. Doing so without the reviewer would violate the requirement not to make human decisions automatically.

The original is at `C:\Users\patil\Downloads\T004D_PAIR_SUBMISSION_f4c83bfbdb09014e3a2887f5.json`. Its byte-identical audit copy is [T004D_PAIR_SUBMISSION_f4c83bfbdb09014e3a2887f5_ORIGINAL.json](./groundnut/audit/T004D_PAIR_SUBMISSION_f4c83bfbdb09014e3a2887f5_ORIGINAL.json).

- Original and audit-copy SHA-256: `9ace866777a010e5393ca77b90987ebe4c9fd47a068c134da259496487b3f64e`
- Scenario B manifest SHA-256: `b418bb1e165c338721872cbbe8bf7d2ed6dc520a808fba8d9d1aa34fa159351b`
- Stable pair IDs: all 12 submission IDs match the 12 Scenario B candidate pairs, in order.

## Existing submission validation

The existing validator accepted the JSON structure and pair mapping. This does **not** establish that the submitted evidence scientifically supports the decisions.

| Metric | Submission result |
|---|---:|
| Candidate pairs | 12 |
| Claimed confirmed equivalent | 11 |
| Confirmed distinct | 0 |
| Unresolved | 1 |
| Cross-partition equivalent claims | 11 |
| Missing saved reviews | 0 |
| Partition readiness | `NOT_READY_SPLIT_REVISION_REQUIRED` |
| Materialization | `BLOCKED` |

Every pair is flagged `UNCERTAIN`, `NO_VERIFIED_ANCESTRY`, and `SHARED_PATTERN_PREFIX`; dHash distances are 3–5. Those indicators do not substantiate equivalence. Pair 1's saved evidence explicitly labels itself synthetic test text. Pairs 2–12 use only “it is ok” or “it i better”; these statements provide no observable comparison, independent-origin evidence, or provenance. Reviewer and notes fields are blank.

## Human correction worksheet

For each row, reassess the images and any legitimate supporting source evidence. Enter the corrected decision and evidence in the review interface; the two rightmost columns below are intentionally blank and are not inferred.

| Pair | Stable pair ID | Submitted decision | Submitted evidence | Deficiency for human review | Corrected decision | Human evidence |
|---:|---|---|---|---|---|---|
| 1 | `groundnut-b-pair-ec79b351ef67953d05f5e7b0dec74f1964b0a2682cde3f1f7759e5403df553ad` | `UNRESOLVED` | “SYNTHETIC TEST ONLY: confirms browser save/export plumbing; not a human decision or evidence.” | Synthetic test text, not review evidence. Replace it with actual observations or a reason the pair remains unresolved. |  |  |
| 2 | `groundnut-b-pair-4fb1d6a3af9940f255f0b0e158dacbb05e8e8156b41e16382e2e48b98e065f88` | `CONFIRMED_EQUIVALENT` | “it is ok” | No pair-specific observations, source relationship, or provenance. |  |  |
| 3 | `groundnut-b-pair-18b12cf16533e3738155e8fbd2c1ee5fd24919b09aeb81313b2e655835d0d5b5` | `CONFIRMED_EQUIVALENT` | “it i better” | No pair-specific observations, source relationship, or provenance. |  |  |
| 4 | `groundnut-b-pair-59cde4b7a953775d33d7c2eb89d89f166402de72f0497460cdef424e6762a0fa` | `CONFIRMED_EQUIVALENT` | “it is ok” | No pair-specific observations, source relationship, or provenance. |  |  |
| 5 | `groundnut-b-pair-9d1fd8bed423299932e1846dc5ac25989716c2df3aa42def3cc8bfbe3299f566` | `CONFIRMED_EQUIVALENT` | “it is ok” | No pair-specific observations, source relationship, or provenance. |  |  |
| 6 | `groundnut-b-pair-d36f6cae0379177d962517b7c56fce12df4438c9e8717e8c7c867a04c26c1cca` | `CONFIRMED_EQUIVALENT` | “it is ok” | No pair-specific observations, source relationship, or provenance. |  |  |
| 7 | `groundnut-b-pair-fe1fa82e0f4719525bfa091259cc5c7cc53a4295bf60a8ecfe97fd3aabdd1a45` | `CONFIRMED_EQUIVALENT` | “it is ok” | No pair-specific observations, source relationship, or provenance. |  |  |
| 8 | `groundnut-b-pair-de30562e1d9c21dc4ba80ab014a6f07d214e41b936d2063737b601414dff8b58` | `CONFIRMED_EQUIVALENT` | “it is ok” | No pair-specific observations, source relationship, or provenance. |  |  |
| 9 | `groundnut-b-pair-3b61a8a072b7d580153324fd498e7137abff91cae5f2985b00d657833c879603` | `CONFIRMED_EQUIVALENT` | “it is ok” | No pair-specific observations, source relationship, or provenance. |  |  |
| 10 | `groundnut-b-pair-2c3554b565dd58bfb0e77c298c2054132ab5923423fc2ae1c86e48c176ec1278` | `CONFIRMED_EQUIVALENT` | “it is ok” | No pair-specific observations, source relationship, or provenance. |  |  |
| 11 | `groundnut-b-pair-c0ff780c41eccbcf55e025ada526c47396cefb7eb7f1bd7d6f0c451228292439` | `CONFIRMED_EQUIVALENT` | “it is ok” | No pair-specific observations, source relationship, or provenance. |  |  |
| 12 | `groundnut-b-pair-6c25a9ebd20882ddb6e3fdf64843ca3e21ad8029e8108343cf1f86d225d5216a` | `CONFIRMED_EQUIVALENT` | “it is ok” | No pair-specific observations, source relationship, or provenance. |  |  |

## Interface and test status

The updated [T004D review interface](./groundnut/T004D_REVIEW_INTERFACE.html) includes explicit **Edit saved decision** and **Cancel edits** controls. Editing a restored decision leaves its imported value intact until the reviewer explicitly saves a replacement. The edit control was placed outside the disabled fieldset so a saved review can be unlocked. Its generated HTML SHA-256 is `67a2ec5226da7b4b7ddd4e1568f25568ea17d3a671fba7197d2bf1bb51fabdb0`.

`python -m pytest -q tests/test_groundnut_decisions.py` passed: **12 passed**. The isolated browser page loaded with 12 unsaved rows; the synthetic entry remained unsaved and no test JSON was downloaded in this pass. Therefore this pass does not claim a browser save/download smoke-test success for the updated edit control. No actual reviewer state was imported, changed, or exported.

## Required human action and export procedure

1. Open the updated review interface from the project folder. Use a fresh tab for this correction; do not refresh or close any older tab that may still hold real decisions.
2. Select **Restore a downloaded JSON backup** and load the original submission. Confirm its import. The existing values will appear as saved; they are not automatically changed.
3. Review all 12 pairs. For each saved row that needs correction, choose **Edit saved decision**, make the human decision, enter specific supporting observations or explain why it remains unresolved, then choose **Save decision** and confirm. Do not enter guessed provenance. Pair 1's synthetic text must not be presented as human evidence. An unresolved row may remain unresolved with an honest reason.
4. Choose **Export review JSON**. Note the exact `T004D_PAIR_SUBMISSION_<unique>.json` name displayed. In Chrome, press **Ctrl+J**, locate that exact download, choose **Show in folder**, and keep it separate from the original.
5. Validate the downloaded corrected file from the repository root:

   ```powershell
   Set-Location -LiteralPath 'C:\Users\patil\Documents\AgriVision-2-Foundation'
   python -m agrivision.datasets.groundnut_decisions validate --decisions 'C:\Users\patil\Downloads\T004D_PAIR_SUBMISSION_<unique>.json'
   ```

   Replace the example with the exact downloaded path. Share that corrected file and its validator output to finish reporting the corrected equivalent, distinct, unresolved, and cross-partition counts.

If any **properly substantiated** confirmed-equivalent pair still crosses Scenario B partitions, a future split revision is recommended. The current 11 unsupported claims are not treated as established equivalences for that recommendation. Scenario B, source images, and approvals were not changed; no materialization or training was performed.
