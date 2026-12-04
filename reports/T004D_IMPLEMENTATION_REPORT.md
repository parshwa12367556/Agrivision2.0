# T004-D implementation report

**Technical status** COMPLETE

**Human review** PENDING

**Materialization** BLOCKED

## Verified inputs and recorded decisions

Rehashed the original archive; validated the T002 and T003 source artifacts using the pinned T004 evidence; verified the T004 proposal, T004-B Scenario B manifest, and T004-C approval package, bundle, pair CSV and contact sheet. Recomputed the twelve pair rows from the source metadata and verified the referenced source image bytes. No upstream evidence or source images were regenerated or changed.

| Reference | SHA-256 |
|---|---|
| Original archive | `b15a69b3ce431ae239e96d94fd2d68b02f6a4fb95e70c7c419c8860e42b387c3` |
| Selected Scenario B manifest | `b418bb1e165c338721872cbbe8bf7d2ed6dc520a808fba8d9d1aa34fa159351b` |
| Exclusion policy | `b8b52343828de82c4a6bfa1725bb673d9e44321ee489258bfc2c6c26d4154a42` |
| Scenario B proposal | `e4429339ed9f704567a1a2ce20afe02e690298d94fb3045a79f2bc72c514aaa3` |

The user explicitly selected **Scenario B** and approved **16 conflicting-label quarantines and 2 redundant same-label holds** in the T004-D ChatGPT instructions. The scoped record includes all source IDs, proposed handling and exact-group references. Reviewer identity, approval date and signature are unfilled. This record confers no approval of residual risk, materialization or training. No holds were applied.

## Review workflow

Open the offline HTML in a browser from its project location. It is **40,368 bytes** and references local verified JPEGs without embedding image bytes. It displays side-by-side pairs, full metadata and click-to-zoom controls. Choose a decision, enter supporting evidence or a reason for uncertainty, optionally add notes and a reviewer ID, and confirm the save. Saves stay in the page session until export. Export before closing or reloading. Each download uses a new name and includes all twelve records, with unsaved entries left unresolved. Keep the baseline CSV unchanged. Use the exported JSON with the validator.

```powershell
.\.venv\Scripts\python.exe -m agrivision.datasets.groundnut_decisions validate --decisions <exported-json-path>
```

The validator checks the exact pair inventory and ordered record IDs, allowed decisions, evidence and save timestamps. It preserves saved notes verbatim. It checks the integrity of the scoped 18-hold record. An equivalent pair spanning partitions flags Scenario B as requiring revision. The command checks decision structure and evidence presence. Scientific adequacy remains a human judgment.

**Current inventory:** 12 unresolved, 12 without a saved review, 0 confirmed equivalent and 0 confirmed distinct.

| Pair | Stable pair ID | Publisher class A | Scenario B partitions | dHash distance | Filename evidence | Status |
|---:|---|---|---|---:|---|---|
| 1 | `groundnut-b-pair-ec79b351ef67953d05f5e7b0dec74f1964b0a2682cde3f1f7759e5403df553ad` | rust_1 | test → train | 3 | SHARED_PATTERN_PREFIX | UNRESOLVED |
| 2 | `groundnut-b-pair-4fb1d6a3af9940f255f0b0e158dacbb05e8e8156b41e16382e2e48b98e065f88` | early_leaf_spot_1 | val → test | 4 | SHARED_PATTERN_PREFIX | UNRESOLVED |
| 3 | `groundnut-b-pair-18b12cf16533e3738155e8fbd2c1ee5fd24919b09aeb81313b2e655835d0d5b5` | nutrition_deficiency_1 | val → train | 5 | SHARED_PATTERN_PREFIX | UNRESOLVED |
| 4 | `groundnut-b-pair-59cde4b7a953775d33d7c2eb89d89f166402de72f0497460cdef424e6762a0fa` | early_rust_1 | val → test | 5 | SHARED_PATTERN_PREFIX | UNRESOLVED |
| 5 | `groundnut-b-pair-9d1fd8bed423299932e1846dc5ac25989716c2df3aa42def3cc8bfbe3299f566` | nutrition_deficiency_1 | test → train | 5 | SHARED_PATTERN_PREFIX | UNRESOLVED |
| 6 | `groundnut-b-pair-d36f6cae0379177d962517b7c56fce12df4438c9e8717e8c7c867a04c26c1cca` | rust_1 | test → train | 5 | SHARED_PATTERN_PREFIX | UNRESOLVED |
| 7 | `groundnut-b-pair-fe1fa82e0f4719525bfa091259cc5c7cc53a4295bf60a8ecfe97fd3aabdd1a45` | late_leaf_spot_1 | train → test | 5 | SHARED_PATTERN_PREFIX | UNRESOLVED |
| 8 | `groundnut-b-pair-de30562e1d9c21dc4ba80ab014a6f07d214e41b936d2063737b601414dff8b58` | early_leaf_spot_1 | train → test | 5 | SHARED_PATTERN_PREFIX | UNRESOLVED |
| 9 | `groundnut-b-pair-3b61a8a072b7d580153324fd498e7137abff91cae5f2985b00d657833c879603` | nutrition_deficiency_1 | train → test | 5 | SHARED_PATTERN_PREFIX | UNRESOLVED |
| 10 | `groundnut-b-pair-2c3554b565dd58bfb0e77c298c2054132ab5923423fc2ae1c86e48c176ec1278` | late_leaf_spot_1 | train → test | 5 | SHARED_PATTERN_PREFIX | UNRESOLVED |
| 11 | `groundnut-b-pair-c0ff780c41eccbcf55e025ada526c47396cefb7eb7f1bd7d6f0c451228292439` | healthy_leaf_1 | train → test | 5 | SHARED_PATTERN_PREFIX | UNRESOLVED |
| 12 | `groundnut-b-pair-6c25a9ebd20882ddb6e3fdf64843ca3e21ad8029e8108343cf1f86d225d5216a` | early_leaf_spot_1 | train → val | 5 | SHARED_PATTERN_PREFIX | UNRESOLVED |

## Remaining evidence and gate status

Every pair has a dHash candidate match and filename evidence in the interface. Reliable source correspondence and augmentation lineage are missing. Verify publisher augmentation logs, capture metadata or specimen tracing where available. An unresolved relationship means the evidence still cannot establish shared ancestry or independent origin. The internal test remains a provisional evaluation within the publisher dataset.

The existing materialization gate refused the scoped record even with the approval flag and its checksum supplied, returning `Approval must select Scenario B and its exact manifest hash`. The gate remains unchanged. Human review is **PENDING** and materialization is **BLOCKED**. Document any equivalent crossings for a future split revision. Supply reviewer identity and explicit materialization authorization separately after review.

## Automated verification

A headless Chrome smoke test loaded all 24 image slots from local files, verified zoom, confirmed all 12 choices defaulted to UNRESOLVED, and confirmed export was refused before any decision was saved. The smoke test saved no human decisions.

**python -m pytest -q**

```text
...................................................                      [100%]
51 passed in 1.88s
```
**python -m pip check**

```text
No broken requirements found.
```

- T004D_REVIEW_INTERFACE.html SHA-256 `0483ea39cfb7e4f65641a0bda748d9a08284b927527fb5efbfdf00605e47b2d7`
- T004D_PAIR_DECISIONS.csv SHA-256 `bbd42f228b2fb41d65471979b2e126d243fb77f238da3b5acbcbb90848bd9a89`
- T004D_APPROVED_HOLDS.json SHA-256 `de83aa657ea9298f005bea9a2e3be6fb3c8aec3a9bf8c8474e70fa56ce66c1e7`

## Deliverables

- [Offline review interface](groundnut/T004D_REVIEW_INTERFACE.html)
- [Pending pair baseline](groundnut/T004D_PAIR_DECISIONS.csv)
- [Scoped approved holds record](groundnut/T004D_APPROVED_HOLDS.json)
- [Review summary](groundnut/T004D_REVIEW_SUMMARY.md)
