# T006 — PROVISIONAL_EXPERIMENT Scenario G verification report

## Status

**Local integrity and isolated materialization: VERIFIED.**

**Colab GPU training, pilot, full run and internal-test metrics: NOT RUN.**

No verified Colab T4 runtime was connected during this task. No GPU training logs, actual
model metrics, precision, recall, F1, macro-F1 or confusion matrix are claimed.

## Local verification

- Full local test suite: `98 passed`.
- Scenario G manifest actual SHA-256:
  `2dadc6830da158299ac06a5238a4f8e978f19b2a6be37b0ad59dd04ee94cf339`
- Source archive SHA-256:
  `b15a69b3ce431ae239e96d94fd2d68b02f6a4fb95e70c7c419c8860e42b387c3`
- Source records: `10,361`
- Assigned records: `10,343`
- Preserved held records: `18`
- Six-class mapping and Scenario G train/validation/test counts reconciled.
- Component separation and exact-duplicate integrity were checked by the existing fail-closed gate.
- The source archive and every staged manifest source image were checksum-verified.
- Path traversal and archive duplicate/member hazards were rejected.
- Existing strict publication-grade materialization locations were excluded as output roots.

## Isolated output

The local provisional dataset is at:

`experiments/PROVISIONAL_SCENARIO_G/dataset`

It contains separate:

- `train_val/train`
- `train_val/val`
- `test`

The dataset receipt and both output-tree hashes are at:

- `experiments/PROVISIONAL_SCENARIO_G/dataset/PROVISIONAL_DATASET_RECEIPT.json`
- Train/validation tree SHA-256:
  `b3bcbfe4032e5e43da1f038111bdfccaf805ba87d14d0a5673d1e25a5f68abb5`
- Internal-test tree SHA-256:
  `78d12300b131bcf3edc79608fc01b50df51f4768ed6e640f68555b74c41fcc4d`

## Checkpoint

The pinned YOLOv8n-cls checkpoint used by the notebooks and scripts is
`yolov8n-cls.pt` release `v8.3.0`, from the official Ultralytics assets repository:

- SHA-256:
  `11fa19f2aea79bc960d680a13f82f22105982b325eb9e17a4a5e1a9f8245980a`

The checkpoint was not downloaded to the project because Colab GPU execution was not
available. The notebook and training script reject a checkpoint unless this exact
SHA-256 matches.

## Limitations and disclosure

- Source-image ancestry and capture identity remain unknown.
- Augmentation lineage remains unknown.
- Internal-test independence is limited by the repository's source lineage and
  augmentation information.
- The internal test is physically separated from train/validation but may not be
  independently generalizable.
- No publication-grade validation or independent field generalization is claimed.
- Missing pair reviews and approvals are disclosed and were not asserted to have passed.
- Historical review records and the strict approved-data path were left unchanged.
