# T004-B research limitations

**Technical status** COMPLETE

**Human review and partition approval** PENDING

## Scientific limitations

The original-image ancestry and plant or specimen identities are unknown. Similar leaf texture, filename patterns, or small dHash distances can arise in unrelated images. Crops, rotations, and other transformations can hide actual relatives from dHash. Labels on byte-identical images conflict, and the correct labels still require authoritative evidence. Original publisher train/test folders do not establish specimen independence. Lowering candidate crossings reduces the measured proxy while leaving unmeasured augmentation-related leakage possible. This internal test draws from a single publisher dataset. An independent field-image test needs separate collection and provenance. The conservative scenario may alter the class distribution through its proposed holds, as shown in the comparison.

## Human review and exclusion decisions

The cross-split workbook includes all 834 original cross-partition pairs. Priority 1 flags cross-label evidence (0 pairs). Priority 2 flags close dHash matches with equal dimensions and a shared filename pattern prefix (131 pairs). Priority 3 covers remaining uncertainty (703 pairs). Within a priority, rows are sorted by Hamming distance and record IDs. These are heuristics. The contact sheets cover the top 24 high-priority pairs and the CSV covers all pairs.

Human decision, notes, reviewer and date are blank. Allowed pair decisions are `CONFIRMED_EQUIVALENT`, `CONFIRMED_DISTINCT` and `UNRESOLVED`. Any confirmation requires evidence beyond appearance and filename. This run found zero new confirmed relationships.

The exclusion worksheet documents 16 proposed conflicting label quarantines and 2 proposed redundant-copy holds. Both conflicting records remain proposed for quarantine unless authoritative correction evidence becomes available. Each same-label proposal identifies its retained byte-identical reference. All human approvals are **PENDING**. Both partition scenarios are **PENDING** review and selection.
