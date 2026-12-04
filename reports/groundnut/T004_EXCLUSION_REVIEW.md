# T004 Groundnut exclusion review

**Status** COMPLETE

## Verified inputs

Recomputed the T002 audit from the pinned archive and existing publisher tree and matched all six T002 files. Reproduced all three T003 review artifacts, including the proposed holds, and matched their hashes. The source comprises **10,361 images** across **6 labels**. Publisher counts remain {'test': 2451, 'train': 7910} and the original publisher folder and SHA-256 are recorded per image.

## Hypothetical exclusion policy

There are **zero approved exclusions and zero approved retentions**. 16 exact cross-label records have unresolved conflicts and 2 redundant same-label copies are pending review. For this dry run only, holding all 18 proposed records leaves **10,343 hypothetically eligible**. Held rows remain in the manifest with their source references and no proposed partition. Any human retention decision requires a revised proposal before materialization.

## Proposed split

Allocation used seed 42 and seeded group ordering with greedy target-normalized class and global squared-error allocation. Exact byte groups stay together. The pipeline also supports traceable reviewed equivalence, transformation and source-provenance relationships. No reviewed links were supplied for this run. Weak dHash chains were left as unresolved edges.

| Partition | Target | Proposed records | Actual ratio | Deviation (pp) | Groups |
|---|---:|---:|---:|---:|---:|
| train | 70% | 7,241 | 70.009% | +0.009 | 7,241 |
| val | 15% | 1,551 | 14.996% | -0.004 | 1,551 |
| test | 15% | 1,551 | 14.996% | -0.004 | 1,551 |

| Label | Train | Validation | Internal test |
|---|---:|---:|---:|
| early_leaf_spot_1 | 1,211 | 260 | 260 |
| early_rust_1 | 1,031 | 221 | 221 |
| healthy_leaf_1 | 1,304 | 279 | 279 |
| late_leaf_spot_1 | 1,328 | 284 | 284 |
| nutrition_deficiency_1 | 1,160 | 249 | 248 |
| rust_1 | 1,207 | 258 | 259 |

## Leakage checks and remaining risks

Zero overlapping record IDs, zero exact SHA-256 groups split across partitions, and zero verified groups split across partitions. Of 1,715 input near pairs, **834 unresolved pairs cross the proposed partitions**, 879 unresolved pairs share a partition, and 2 unresolved pairs have a hypothetical hold endpoint. 0 candidate edges fall inside already verified groups. Review the cross-split rows before approving the proposal. Similarity and filename hints do not establish shared ancestry. Unknown augmentation ancestry and specimen overlap still limit independence. The provisional internal test comes from the same publisher dataset and cannot establish independent field performance.

## Reproducibility and tests

All five T004 files reproduced byte-for-byte in a second generation. Source artifact digests are recorded in the proposal.

- t004_exclusion_policy.json SHA-256 `b8b52343828de82c4a6bfa1725bb673d9e44321ee489258bfc2c6c26d4154a42`
- t004_partition_manifest.csv SHA-256 `962be86b69daa8e5f8357604a132c941f1a22e39df08be216a6360af8fc30a40`
- t004_partition_proposal.json SHA-256 `80bc194b8e5628841c5401898e2870c1806151b7bed37c6a2e14a60e757f5162`
- t004_split_integrity.json SHA-256 `a3f3822b00a9f7d936f830965cc3760da7ead0d72463b4e80e8a9035d7fa23c5`
- t004_unresolved_candidates.csv SHA-256 `dffdd867e2745efe39588c986ba3389bb37aed2e03e4c7d13344e621fd2e2ce7`

**python -m pytest -q**

```text
..................................                                       [100%]
34 passed in 0.91s
```
**python -m pip check**

```text
No broken requirements found.
```

## Materialization and cloud readiness

The checked materializer requires a separate approval document tied to the proposal and policy hashes, completed record-level exclusion decisions, and an explicit approval flag. It verifies source bytes, refuses collisions and supports resuming by verifying existing files. No processed dataset was created. The cloud design stages train and validation separately from the internal test for the existing Colab verifier. No cloud transfer, GPU execution, or training ran.

Approve the exclusion policy and the exact partition proposal, including handling of unresolved cross-partition candidates, before materialization.
