# T004-C implementation report

**Technical status** COMPLETE

**Materialization** BLOCKED pending explicit human approval

## Verified Scenario B evidence

Rechecked all pinned T004 and selected T004-B file digests, the upstream source evidence digests and the publisher archive. Rehashed all **10,361 extracted records** against the verified T002 image manifest (116,595,373 bytes). Scenario B retains the exact published T004-B manifest bytes. Record identities, labels, source paths, group references and holds match Scenario A. There are zero overlapping IDs and zero verified groups or exact duplicates crossing partitions. The comparison independently reproduced all candidate statuses, including **12 unresolved cross-partition pairs**.

| Artifact | SHA-256 |
|---|---|
| Source archive | `b15a69b3ce431ae239e96d94fd2d68b02f6a4fb95e70c7c419c8860e42b387c3` |
| Scenario B manifest | `b418bb1e165c338721872cbbe8bf7d2ed6dc520a808fba8d9d1aa34fa159351b` |
| Exclusion policy | `b8b52343828de82c4a6bfa1725bb673d9e44321ee489258bfc2c6c26d4154a42` |
| Unsigned Scenario B proposal | `e4429339ed9f704567a1a2ce20afe02e690298d94fb3045a79f2bc72c514aaa3` |

## Pending human decisions

Recommend Scenario B for review because the screening count is 12 cross-partition candidates versus 834 in Scenario A, with identical per-class counts. The twelve review rows remain **UNRESOLVED** and the reviewer fields are blank. Record a decision and evidence, or explicitly document why an unresolved pair can remain. An equivalence finding that crosses partitions requires a revised proposal before approval.

Recommend reversible quarantine of all 16 conflicting exact-duplicate records pending authoritative label evidence and holding 2 redundant same-label copies. The T004-B exclusion worksheet identifies the retained byte-identical reference for each redundant copy. Source images stay in place. No human exclusions or split selection were approved, and no approval document was generated.

If approved later, the proposed holds leave **10,343 eligible records** with **7,241 train**, **1,551 validation**, and **1,551 internal test**.

| Publisher class | Index | Train | Validation | Internal test |
|---|---:|---:|---:|---:|
| early_leaf_spot_1 | 0 | 1,211 | 260 | 260 |
| early_rust_1 | 1 | 1,031 | 221 | 221 |
| healthy_leaf_1 | 2 | 1,304 | 279 | 279 |
| late_leaf_spot_1 | 3 | 1,328 | 284 | 284 |
| nutrition_deficiency_1 | 4 | 1,160 | 249 | 248 |
| rust_1 | 5 | 1,207 | 258 | 259 |

Original-image ancestry and specimen identity remain unknown. The observed reduction is a screening result. The provisional internal test uses the same publisher dataset and cannot establish independent field performance.

## Materialization preflight

The original materializer consumed a five-file bundle, so the unsigned Scenario B bundle reuses that format and includes the exact reviewed B manifest and existing exclusion policy. Its new proposal binds both by SHA-256. The Scenario B gate requires the explicit materialization flag, a separately supplied SHA-256 for the human-authored approval document, selection of B and the exact manifest hash, matching proposal and policy hashes, reviewer identity, and complete approved hold decisions. The real workspace refused both calls without an approval document. No production dataset directories were created.

The deterministic plan verifies expected class counts and folder names, excludes held records, and checks every source file before writing. The existing copy path publishes verified bytes atomically, verifies matching files on resume, and refuses unexpected paths or partial and colliding files. Tests exercised copies and approval documents only in synthetic temporary fixtures. An interrupted run with an orphan temporary file fails closed and requires inspection before retry.

Disk snapshot showed **315,338,276,864 bytes free** of 402,668,908,544 bytes on the project volume. The planned image payload is **116,166,998 bytes** plus filesystem overhead and temporary storage. Recheck disk space at the time of execution. Git checks verified the archive, raw images and processed dataset paths are ignored and that only placeholder files are tracked in their storage folders.

## Future Colab handoff

The handoff JSON carries the archive, proposal, policy and partition manifest digests, class mapping, expected partition and class counts, and per-partition image bytes. Use the approved manifest's output path and SHA-256 columns to verify each transferred file. Keep internal test storage separate from the train/val root. In the future Colab runtime, build the T001 verifier's JSON projection from approved train/val rows, using its class map and recording exclusions from the approved policy. Store checkpoints under the documented persistent Drive backup path and verify snapshots before cleanup. No transfer or Colab execution occurred.

## Verification and artifact hashes

**python -m pytest -q**

```text
...........................................                              [100%]
43 passed in 1.85s
```
**python -m pip check**

```text
No broken requirements found.
```

- T004C_COLAB_HANDOFF.json SHA-256 `e15eb6da04198adc28c30fb1196f51509dbad5992c0d5ed328cde6173b7c32ab`
- T004C_REMAINING_12_PAIRS.csv SHA-256 `013f7ca7fac4e1d2f515571111088f98df0af46a8967726f09252a4dfc046e01`
- T004C_REMAINING_12_PAIRS.png SHA-256 `caddd2ac2dea5fa6175fc1259a6c92247a6ee53328042e05cd843495538b3fa6`
- T004C_SCENARIO_B_BUNDLE/t004_exclusion_policy.json SHA-256 `b8b52343828de82c4a6bfa1725bb673d9e44321ee489258bfc2c6c26d4154a42`
- T004C_SCENARIO_B_BUNDLE/t004_partition_manifest.csv SHA-256 `b418bb1e165c338721872cbbe8bf7d2ed6dc520a808fba8d9d1aa34fa159351b`
- T004C_SCENARIO_B_BUNDLE/t004_partition_proposal.json SHA-256 `e4429339ed9f704567a1a2ce20afe02e690298d94fb3045a79f2bc72c514aaa3`
- T004C_SCENARIO_B_BUNDLE/t004_split_integrity.json SHA-256 `b948ebcfc55e6d57c88b19dd1453d8febd3f03e83ac8c1e518ead0795653b933`
- T004C_SCENARIO_B_BUNDLE/t004_unresolved_candidates.csv SHA-256 `013f7ca7fac4e1d2f515571111088f98df0af46a8967726f09252a4dfc046e01`

## Deliverables

- [Approval package](groundnut/T004C_APPROVAL_PACKAGE.md)
- [Materialization preflight](groundnut/T004C_MATERIALIZATION_PREFLIGHT.md)
- [Remaining twelve pairs](groundnut/T004C_REMAINING_12_PAIRS.csv) and [contact sheet](groundnut/T004C_REMAINING_12_PAIRS.png)
- [Unsigned Scenario B bundle](groundnut/T004C_SCENARIO_B_BUNDLE/t004_partition_proposal.json)
- [Future Colab handoff](groundnut/T004C_COLAB_HANDOFF.json)
