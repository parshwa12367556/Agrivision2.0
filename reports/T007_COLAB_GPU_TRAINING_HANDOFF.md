# T007 — Colab GPU training handoff

## Status

**Local dataset verified and upload package ready. Colab pilot/full training NOT RUN.**

The integrated Colab page was signed out and showed its public landing page. There is no
connected Colab runtime or accessible GPU. The local Python environment also has no
PyTorch. No CUDA/T4/package versions, GPU logs, checkpoints, training results, or test
metrics are claimed.

## Verified local inputs

- Scenario G manifest SHA-256:
  `2dadc6830da158299ac06a5238a4f8e978f19b2a6be37b0ad59dd04ee94cf339`
- Train images: `7,241`
- Validation images: `1,551`
- Physically separate internal-test images: `1,551`
- Train/validation tree SHA-256:
  `b3bcbfe4032e5e43da1f038111bdfccaf805ba87d14d0a5673d1e25a5f68abb5`
- Internal-test tree SHA-256:
  `78d12300b131bcf3edc79608fc01b50df51f4768ed6e640f68555b74c41fcc4d`
- Provisional ZIP SHA-256:
  `cfefd445ba5974737c9dcef53459ca915e7d885bfa2dc9a377adaafc204416a3`
- ZIP size: `119,242,434` bytes.
- ZIP was extracted into a temporary directory and reverified; both tree hashes and all
  image counts matched.
- Full local tests: `100 passed`.
- Notebook schema and every Python code cell passed local syntax compilation.
- The integrated Colab browser page was a signed-out public landing page; no runtime
  could be attached or inspected.

## Deliverables and exact local upload steps

Dataset package:

- `experiments/PROVISIONAL_SCENARIO_G/PROVISIONAL_SCENARIO_G_DATASET.zip`
- `experiments/PROVISIONAL_SCENARIO_G/PROVISIONAL_SCENARIO_G_DATASET.zip.sha256`

The ZIP and sidecar are already present in this workspace. Verify them from the
repository root:

```powershell
python -m agrivision.datasets.provisional_g_artifacts verify --dataset-root experiments\PROVISIONAL_SCENARIO_G\dataset
Get-FileHash experiments\PROVISIONAL_SCENARIO_G\PROVISIONAL_SCENARIO_G_DATASET.zip -Algorithm SHA256
Get-Content experiments\PROVISIONAL_SCENARIO_G\PROVISIONAL_SCENARIO_G_DATASET.zip.sha256
```

Upload both files through the Drive web UI to:

`MyDrive/AgriVision-Backups/datasets/`

To generate a fresh archive only after intentionally choosing a new output filename:

```powershell
python -m agrivision.datasets.provisional_g_artifacts package --dataset-root experiments\PROVISIONAL_SCENARIO_G\dataset --archive experiments\PROVISIONAL_SCENARIO_G\PROVISIONAL_SCENARIO_G_DATASET_NEXT.zip
```

The Colab notebook refuses to extract unless the ZIP and sidecar both exist and the
sidecar matches the archive SHA-256. Extraction rejects traversal, duplicate files,
links, unexpected receipt data, wrong class/count contract and output overwrite.

## Colab workflow

Notebook: `notebooks/colab/agrivision_training.ipynb`

It mounts Drive, pins the repository to a full commit SHA, checks T4/CUDA, memory and
storage, runs a CUDA torchvision NMS operation, verifies PyTorch/torchvision and
Ultralytics `8.3.78`, downloads the official YOLOv8n-cls checkpoint and checks SHA-256
`11fa19f2aea79bc960d680a13f82f22105982b325eb9e17a4a5e1a9f8245980a`, then verifies the
Drive dataset before training. Configuration is 224px, seed 42, batch 16 and 50 full
epochs; the 3-epoch pilot must be completed first.

The notebook invokes these commands after variables are set and runtime gates pass:

```bash
python /content/agrivision/scripts/train_groundnut.py pilot --data /content/agrivision/experiments/PROVISIONAL_SCENARIO_G/dataset/train_val --checkpoint /content/agrivision/experiments/PROVISIONAL_SCENARIO_G/models/yolov8n-cls-v8.3.0.pt --runs /content/agrivision/experiments/PROVISIONAL_SCENARIO_G/runs --drive-root /content/drive/MyDrive/AgriVision-Backups --pilot-epochs 3 --batch 16
python /content/agrivision/scripts/train_groundnut.py full --data /content/agrivision/experiments/PROVISIONAL_SCENARIO_G/dataset/train_val --checkpoint /content/agrivision/experiments/PROVISIONAL_SCENARIO_G/models/yolov8n-cls-v8.3.0.pt --runs /content/agrivision/experiments/PROVISIONAL_SCENARIO_G/runs --drive-root /content/drive/MyDrive/AgriVision-Backups --full-epochs 50 --batch 16 --patience 10
```

Training saves verified snapshots to Drive every five epochs and on completion. Each
snapshot includes available checkpoints, `results.csv`, plots, args/config, runtime
metadata, and the dataset receipt. Resume accepts a snapshot directory, verifies its
inventory and dataset identity, restores it without merging with existing local run
files, then uses its checksummed `last.pt`. Internal-test evaluation requires the
finalized full-run marker and matching `best.pt` hash.

## Required next user action

1. Push the provisional workflow changes to the configured GitHub repository. Then
   replace `REPLACE_WITH_FULL_40_CHARACTER_COMMIT_SHA` in the Colab notebook with the
   full SHA of that commit.
2. Upload the ZIP and `.sha256` sidecar to the Drive folder above.
3. Sign in to Google Colab, select **Runtime → Change runtime type → T4 GPU**, connect,
   open the notebook, and run its cells top-to-bottom. If any runtime or dependency
   check fails, stop and retain the actual error output.
4. Save the actual notebook outputs and Drive snapshots; run internal-test evaluation
   only after final model selection.

No human image-review or approval phase is added to this provisional workflow. It
continues to disclose unknown source-image ancestry and augmentation lineage and makes
no publication-grade or independent field-generalization claim.
