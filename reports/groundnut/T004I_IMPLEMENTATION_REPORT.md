# T004-I Scenario G Gate Implementation

## Status

Scenario G remains a proposal only. No human review, approval, dataset materialization, weight download, or training run was created or performed. `TRAINING_ENABLED` remains `False`.

The pinned Scenario G manifest is `2dadc6830da158299ac06a5238a4f8e978f19b2a6be37b0ad59dd04ee94cf339`.

## Implemented

- `groundnut_split.require_approval` is now explicitly Scenario B-only, binds approval to the Scenario B manifest, and requires a separately supplied approval-file SHA-256. Unsupported scenarios fail closed.
- Added the separate versioned Scenario G gate in `groundnut_scenario_g_gate.py`. Its bundle descriptor pins the proposal, manifest, policy, approved holds, source inventory/archive, duplicate audits, review inventory, and preserved history.
- Scenario G validation reconciles all 10,361 source records, 10,343 assigned records, 18 existing holds, all six label IDs, expected split counts, exact hashes, and all 1,715 near-duplicate candidates. `scenario_g_component_id` and exact-SHA groups may not cross assigned partitions.
- Scenario G materialization requires a hash-verified approval and completed G-bound 25-pair review before writing. It stages output atomically, rejects path traversal, links, collisions, existing output, and invalid source hashes, and places `train_val` and internal `test` in separate sibling roots.
- G readiness verifies the signed materialization authorization, receipt, tree hashes, partition counts, and test separation. The B readiness pathway remains B-specific.
- Added a distinct training-authorization validator bound to readiness hashes, materialization approval, and both output-tree hashes.
- The Colab notebook now selects B or G readiness explicitly, checks the separate training authorization, feeds Ultralytics only the validated train/validation root, and backs up the scenario-specific manifest. The test tree is never used as training data.

## Verified Scenario G counts

| Partition | Images |
|---|---:|
| Train | 7,241 |
| Validation | 1,551 |
| Internal test | 1,551 |
| Assigned total | 10,343 |
| Preserved holds | 18 |
| Source total | 10,361 |

The six-class mapping and per-class counts are pinned and checked by the gate. The 25-pair review record and a valid Scenario G approval do not yet exist; validation therefore remains blocked until human review and authorization are completed.

## Validation results

- `python -m pytest -q` — **86 passed**
- `python -m ruff check src tests` — **passed**
- `python -m pip check` — **No broken requirements found**
- Scenario G real-bundle validation exercised by the automated suite; all source records, hashes, candidate audits, and exact-duplicate constraints reconciled.
- Synthetic tests cover missing/mismatched authorization hashes, unsupported and mismatched scenarios, incomplete pair review, missing hold dispositions, class-count deviations, component/exact-hash leakage, source-image tampering, traversal, refusal to write on authorization failure, separate test placement, output tampering, and nested train/test roots.

## Remaining requirements and limitations

1. Human reviewers must resolve or explicitly disposition all 25 inventory relationships, bind their review to the pinned manifest/inventory, and record unresolved scientific risk without inferring image ancestry, specimen identity, or augmentation lineage.
2. The dataset owner and independent reviewer must supply distinct, dated signatures and explicit selection, materialization, hold-disposition, and unresolved-risk decisions in a Scenario G approval whose external SHA-256 and artifact hashes match the bundle.
3. Only after that approval may an operator run the G materializer. The resulting output hashes and counts must then pass G readiness.
4. Training requires a separate signed, hash-bound training authorization. `TRAINING_ENABLED` must remain false until that independent authorization is reviewed; no training was started here.
5. Reviewer signature fields are checked for presence, distinctness, role, date, and document hash binding. This repository does not have a cryptographic identity/trust-root service, so the signatures are attestations that still require external human identity verification.
6. Near-duplicate links remain algorithmic screening evidence and precautionary grouping constraints, not proof of shared provenance or confirmed equivalence. Missing original-image ancestry, specimen identity, and augmentation lineage remain unresolved.
