# T004-B implementation report

**Technical status** COMPLETE

**Human review and partition approval** PENDING

## Input integrity

Verified all five pinned T004 SHA-256 values, the proposal's source artifact digests and the original archive digest. Independently joined T002 image records, T003 proposed holds, the T004 assignments and dHash evidence. Recomputed candidate statuses and Hamming distances. Verified **10,361 images**, **6 source labels**, and **10,343 hypothetically eligible** if all holds are approved.

- t004_exclusion_policy.json SHA-256 `b8b52343828de82c4a6bfa1725bb673d9e44321ee489258bfc2c6c26d4154a42`
- t004_partition_manifest.csv SHA-256 `962be86b69daa8e5f8357604a132c941f1a22e39df08be216a6360af8fc30a40`
- t004_partition_proposal.json SHA-256 `80bc194b8e5628841c5401898e2870c1806151b7bed37c6a2e14a60e757f5162`
- t004_split_integrity.json SHA-256 `a3f3822b00a9f7d936f830965cc3760da7ead0d72463b4e80e8a9035d7fa23c5`
- t004_unresolved_candidates.csv SHA-256 `dffdd867e2745efe39588c986ba3389bb37aed2e03e4c7d13344e621fd2e2ce7`

## Scenario A and scenario B

**A** is the original T004 proposal. **B** keeps all verified groups intact and uses seed 42 to order candidate-bearing groups for local swaps. Swaps exchange groups with identical class multiplicities. Each accepted swap lowers weighted cross-partition candidate cost and does not increase the raw crossing count. Priorities 1, 2 and 3 receive weights 8, 4 and 1. The optimizer accepted 444 swaps. The search is local and makes no claim of global optimality. Neither scenario is approved.

| Risk metric | A original | B revised |
|---|---:|---:|
| Unresolved cross-partition pairs | 834 | 12 |
| High-priority unresolved cross-partition pairs | 131 | 0 |
| Unresolved within-partition pairs | 879 | 1,701 |
| Candidate pairs with hypothetical hold endpoints | 2 | 2 |
| Verified groups crossing partitions | 0 | 0 |
| Overlapping record IDs | 0 | 0 |

| Partition | A records | B records | Both share | Both deviation (pp) |
|---|---:|---:|---:|---:|
| train | 7,241 | 7,241 | 70.009% | +0.009 |
| val | 1,551 | 1,551 | 14.996% | -0.004 |
| test | 1,551 | 1,551 | 14.996% | -0.004 |

Per-class partition counts are identical in A and B. The hold column shows the hypothetical impact on source classes.

| Source class | Source total | Hypothetical holds | Train | Validation | Internal test |
|---|---:|---:|---:|---:|---:|
| early_leaf_spot_1 | 1,731 | 0 | 1,211 | 260 | 260 |
| early_rust_1 | 1,474 | 1 | 1,031 | 221 | 221 |
| healthy_leaf_1 | 1,871 | 9 | 1,304 | 279 | 279 |
| late_leaf_spot_1 | 1,896 | 0 | 1,328 | 284 | 284 |
| nutrition_deficiency_1 | 1,665 | 8 | 1,160 | 249 | 248 |
| rust_1 | 1,724 | 0 | 1,207 | 258 | 259 |

All 1,715 candidate relationships remain unresolved, including those that share a partition in either scenario. The complete candidate comparison and scenario B manifest preserve source IDs and both scenarios' assignments. Scenario A remains available in the unchanged T004 partition manifest.

## Human review and exclusion decisions

The cross-split workbook includes all 834 original cross-partition pairs. Priority 1 flags cross-label evidence (0 pairs). Priority 2 flags close dHash matches with equal dimensions and a shared filename pattern prefix (131 pairs). Priority 3 covers remaining uncertainty (703 pairs). Within a priority, rows are sorted by Hamming distance and record IDs. These are heuristics. The contact sheets cover the top 24 high-priority pairs and the CSV covers all pairs.

Human decision, notes, reviewer and date are blank. Allowed pair decisions are `CONFIRMED_EQUIVALENT`, `CONFIRMED_DISTINCT` and `UNRESOLVED`. Any confirmation requires evidence beyond appearance and filename. This run found zero new confirmed relationships.

The exclusion worksheet documents 16 proposed conflicting label quarantines and 2 proposed redundant-copy holds. Both conflicting records remain proposed for quarantine unless authoritative correction evidence becomes available. Each same-label proposal identifies its retained byte-identical reference. All human approvals are **PENDING**. Both partition scenarios are **PENDING** review and selection.

## Scientific limitations

The original-image ancestry and plant or specimen identities are unknown. Similar leaf texture, filename patterns, or small dHash distances can arise in unrelated images. Crops, rotations, and other transformations can hide actual relatives from dHash. Labels on byte-identical images conflict, and the correct labels still require authoritative evidence. Original publisher train/test folders do not establish specimen independence. Lowering candidate crossings reduces the measured proxy while leaving unmeasured augmentation-related leakage possible. This internal test draws from a single publisher dataset. An independent field-image test needs separate collection and provenance. The conservative scenario may alter the class distribution through its proposed holds, as shown in the comparison.

## Reproducibility and tests

All 9 machine-generated artifacts reproduced byte-for-byte. Rechecked the T004 and source artifact digests after generation. Contact sheet source reads also checked image SHA-256 against the verified manifest. Source files, T003 proposals and T004 artifacts were opened read-only. No exclusion approval, materialization, cloud operation or training took place.

- T004B_ALL_CANDIDATE_COMPARISON.csv SHA-256 `df49b0ce5ce6b4162467794aa855a2ca11efe70ef3ffd3fc4ebad606a47de9ad`
- T004B_CONTACT_01.png SHA-256 `7c0d2ce437c2ec6ee3dc3f6516273f93a1071584928ccc11884e52aff556b1ea`
- T004B_CONTACT_02.png SHA-256 `d0d7846a9618295f2e9c5473694ac284ba385c8ad3baccaaab3dbeaa356776b9`
- T004B_CONTACT_03.png SHA-256 `fd02bc5f43c33e2945149f69257e79e26a53d0c403efd458ed429d8e03d27d3a`
- T004B_CONTACT_04.png SHA-256 `ab9d5cb5127f6020763034576627b9e4b52d99cc1c5d40f407d2d5e6bd5f8453`
- T004B_CROSS_SPLIT_REVIEW.csv SHA-256 `dbfd6f276528eb6a785ca0edc81c7852426456f7e6c7790a04564799ff6d4fb9`
- T004B_EXCLUSION_DECISIONS.csv SHA-256 `a0221a4aed0e73fd6ffab41f466b49a7fa5f0df2e8cb927e7a2fe32b396d9f76`
- T004B_SCENARIO_B_MANIFEST.csv SHA-256 `b418bb1e165c338721872cbbe8bf7d2ed6dc520a808fba8d9d1aa34fa159351b`
- T004B_SCENARIO_EVIDENCE.json SHA-256 `c6084e81c14adbb6902cba4d841f960d1192bfba57d0170e2e1608675154d285`

**python -m pytest -q**

```text
.......................................                                  [100%]
39 passed in 1.00s
```
**python -m pip check**

```text
No broken requirements found.
```

## Deliverables

- [Split comparison](groundnut/T004B_SPLIT_COMPARISON.md)
- [Research limitations](groundnut/T004B_RESEARCH_LIMITATIONS.md)
- [Cross-split review workbook](groundnut/T004B_CROSS_SPLIT_REVIEW.csv)
- [Exclusion decisions workbook](groundnut/T004B_EXCLUSION_DECISIONS.csv)
- [Scenario B manifest](groundnut/T004B_SCENARIO_B_MANIFEST.csv)
- [All candidate comparisons](groundnut/T004B_ALL_CANDIDATE_COMPARISON.csv)
- Contact sheets [T004B_CONTACT_01.png](groundnut/T004B_CONTACT_01.png), [T004B_CONTACT_02.png](groundnut/T004B_CONTACT_02.png), [T004B_CONTACT_03.png](groundnut/T004B_CONTACT_03.png), [T004B_CONTACT_04.png](groundnut/T004B_CONTACT_04.png)
