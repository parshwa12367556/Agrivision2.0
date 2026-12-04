# T003 implementation report

**Status** COMPLETE

## Verified input and findings

The pinned archive SHA-256 and byte size were verified. Every archived source file was accessible and matched the existing extraction byte for byte. All six T002 artifacts, including manifest schema, label inventory, duplicate results, and provenance, reproduced byte for byte. Verified **10,361 images**, **6 labels**, and **0 decode failures**.

| Publisher label | Records |
|---|---:|
| early_leaf_spot_1 | 1,731 |

| early_rust_1 | 1,474 |
| healthy_leaf_1 | 1,871 |
| late_leaf_spot_1 | 1,896 |
| nutrition_deficiency_1 | 1,665 |
| rust_1 | 1,724 |

- **Exact duplicates.** 10 groups, 20 affected records, and 10 copies beyond one per group. 8 groups are cross-label conflicts, 2 are same-label duplicates, and 0 lacked enough technical evidence to classify.
- **Near duplicates.** All 1,715 T002 pairs were reviewed algorithmically. 2 have cross-label evidence and 1,713 stay within a label. 294 meet the potential transformed-duplicate heuristic and 1,421 remain uncertain under that heuristic. Its classifications are independent of the label comparison.
- **Publisher split.** 0 exact groups and 0 dHash pairs span publisher train and test under the implemented checks.
- **Proposals.** 18 records have reversible proposals, including 16 proposed label-conflict quarantines, 2 redundant same-label copies proposed for hold, and 0 proposed evidence holds. Near-candidate evidence generated review rows only.

## Traceability and human review

The workbook contains 1,735 rows. Each exact-group member has a review row, and every near pair has a review row. Record IDs hash the full publisher-relative source path and exact evidence references the byte SHA-256. The proposed exclusion manifest links each record to the corresponding T002 exact group. The contact sheet displays 10 disputed pairs from real source images, annotated with publisher labels and record ID prefixes.

Resolve priority 1 byte-identical label conflicts first. Compare the source annotations and document the decision for both records or keep them pending. Priority 2 covers near pairs flagged across labels or source splits. Priority 3 covers within-label near pairs meeting the potential transformation heuristic, priority 4 covers same-label exact matches, and priority 5 covers remaining uncertain near pairs. Within each priority, the workbook sorts by Hamming distance where available and then by publisher-relative paths. Reviewer decisions and notes are blank. Proposed holds require documented human approval.

The potential transformation heuristic uses dHash distance at most two, equal dimensions, and a shared filename pattern prefix. The prefix describes a naming pattern. It provides no unique parent ID. The workbook records dimensions, source paths, both publisher partitions and the underlying SHA-256 and dHash evidence. A different label on any copy in the SHA-256 group is preserved in the pair's evidence even when the representative filenames share a label.

## Scientific limitations

Label contradictions on identical bytes establish inconsistent annotations. The correct class remains unresolved. All near pairs remain pending human review. dHash may flag visually similar but unrelated leaves and may miss cropped, rotated, color-shifted, or otherwise altered copies. Augmentation ancestry and specimen overlap remain unknown. The observed publisher train/test result is provisional and does not establish independent field performance. No original parent identities, labels, final exclusions, or research partitions were assigned.

## Reproducibility and verification

The three machine-generated review artifacts were recreated independently and matched byte for byte. The original archive and extracted images were read only. No training or checkpoint operations ran.

- T003_DISPUTED_EXAMPLES.png SHA-256 `30866b16dd17aa1f8ca7ac2581d17471af9336b7e7f09d3c9abaa42e1b437b16`
- T003_LABEL_REVIEW.csv SHA-256 `376ce5d6e945a81ee3def142b8363d8d2dbed4d36e7933a42a5b2e364219a9c6`
- proposed_exclusions.jsonl SHA-256 `cf27a89ee861785d234300144b4abb74abf77af2b0a7da1b5823254f317bbf9a`

**python -m pytest -q**

```text
..............................                                           [100%]
30 passed in 0.99s
```
**python -m pip check**

```text
No broken requirements found.
```

## Deliverables

- [Label quality report](groundnut/T003_LABEL_QUALITY_REPORT.md)
- [Duplicate integrity report](groundnut/T003_DUPLICATE_INTEGRITY_REPORT.md)
- [Human review CSV](groundnut/T003_LABEL_REVIEW.csv)
- [Disputed examples contact sheet](groundnut/T003_DISPUTED_EXAMPLES.png)
- [Proposed exclusions](../data/manifests/groundnut_v3/proposed_exclusions.jsonl)
