# PROVISIONAL Scenario G Colab handoff

This handoff is an experimental classification workflow, not publication-grade validation.
It does not assert that missing pair reviews or approvals passed. Historical review
records and strict approved-data outputs remain separate and unchanged. Source-image
ancestry and augmentation lineage are unknown.

## 1. Verify and package the local dataset

From the repository root, verify the existing materialization and upload archive:

```powershell
python -m agrivision.datasets.provisional_g_artifacts verify --dataset-root experiments\PROVISIONAL_SCENARIO_G\dataset
Get-FileHash experiments\PROVISIONAL_SCENARIO_G\PROVISIONAL_SCENARIO_G_DATASET.zip -Algorithm SHA256
Get-Content experiments\PROVISIONAL_SCENARIO_G\PROVISIONAL_SCENARIO_G_DATASET.zip.sha256
```

The verifier checks the receipt, the pinned Scenario G manifest digest, both output-tree
hashes, the six-class mapping, expected split counts and file totals. To create a new
deterministic, uncompressed transfer archive, use:

```powershell
python -m agrivision.datasets.provisional_g_artifacts package --dataset-root experiments\PROVISIONAL_SCENARIO_G\dataset --archive experiments\PROVISIONAL_SCENARIO_G\PROVISIONAL_SCENARIO_G_DATASET.zip
```

This writes the ZIP and a `.zip.sha256` sidecar. Upload both files through the Google
Drive web UI into `MyDrive/AgriVision-Backups/datasets`. The package contains the
verified dataset receipt, train/validation images and the physically separate internal
test. It does not contain source archives, review paperwork, or approval material.

The package is about 115 MB uncompressed (actual ZIP size is printed by the packaging
command). The full extracted dataset is about 116 MB. Check Drive quota and Colab
runtime disk space before extraction.

## 2. Open and connect Colab

Open `notebooks/colab/agrivision_training.ipynb` in Colab after the current workflow
changes are available at a reviewed full Git commit. In the runtime type menu, select
**T4 GPU** and connect. Sign in to the Google account containing the uploaded ZIP.

The notebook deliberately checks for an NVIDIA T4, CUDA-enabled PyTorch, working
`torchvision.ops.nms` CUDA execution, free GPU memory, free runtime storage, and
Ultralytics `8.3.78`. It stops if the expected runtime is absent or incompatible.
Do not install or upgrade Torch/torchvision independently of Colab's runtime.

Before running the notebook, replace
`REPLACE_WITH_FULL_40_CHARACTER_COMMIT_SHA` with the full commit SHA that contains the
current provisional workflow and push that commit to the configured repository.
The notebook checks out that exact commit.

Run cells top-to-bottom. The notebook mounts Drive, installs the pinned repository
requirements, verifies/downloads the official YOLOv8n-cls checkpoint by SHA-256,
extracts and verifies the Drive dataset package, runs the 3-epoch pilot, and then
starts the configured 50-epoch full run. Training uses 224px, seed 42, batch size 16,
AdamW, CUDA device 0, and early stopping patience 10.

## 3. Checkpoints, resume, and test

Training requires a mounted persistent Drive root. The script snapshots the run every
five epochs and at completion into unique directories under
`MyDrive/AgriVision-Backups/checkpoints/`. Snapshot inventories verify every copied
file. They include available `best.pt`, `last.pt`, `results.csv`, plots, args/config,
provisional runtime metadata and the dataset receipt.

After a runtime disconnect, reconnect to a T4, reopen the same notebook, check out the
same commit, re-run the runtime/dependency/checkpoint/dataset verification cells, and
run the resume cell. Set `RESUME_SNAPSHOT` to the chosen Drive snapshot directory (not
to `last.pt`). The resume command verifies the snapshot inventory, dataset receipt,
Scenario G manifest and split hashes before restoring a local run copy and resuming
from its checksummed `last.pt`.

If the original Colab runtime and local `/content` run directory still exist, it can
instead resume from the checksum-bound local run without merging files:

```bash
python /content/agrivision/scripts/train_groundnut.py full --data /content/agrivision/experiments/PROVISIONAL_SCENARIO_G/dataset/train_val --checkpoint /content/agrivision/experiments/PROVISIONAL_SCENARIO_G/models/yolov8n-cls-v8.3.0.pt --runs /content/agrivision/experiments/PROVISIONAL_SCENARIO_G/runs --drive-root /content/drive/MyDrive/AgriVision-Backups --resume-local --full-epochs 50 --batch 16 --patience 10
```

Run the final internal-test cell only after the full-run `best.pt` is finalized. The
evaluation script checks that the model marker and checkpoint hash bind to the
verified provisional dataset, then reports accuracy, per-class and macro precision,
recall and F1, macro-F1, weighted F1, and the confusion matrix. The test data is never
passed into training or validation. Upload final metrics and logs through the notebook's
final Drive snapshot.

Internal-test results remain provisional: unknown ancestry and augmentation lineage
limit independence. They do not establish publication-grade validation or independent
field generalization.
