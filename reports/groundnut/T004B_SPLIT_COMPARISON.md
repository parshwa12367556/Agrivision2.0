# T004-B split comparison

**Technical status** COMPLETE

**Human review and partition approval** PENDING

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
