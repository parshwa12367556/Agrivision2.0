# T005-A Colab environment and training-readiness report

## Scope and safeguards

Prepared the existing `notebooks/colab/agrivision_training.ipynb` and added a reusable, fail-closed readiness check. This work does not modify T004-D files or the Scenario B manifest/exclusion policy. No real Groundnut training, model-weight download, dataset materialization, Drive mount/write, or GitHub push was performed.

The [T004-D final review validation](groundnut/T004D_FINAL_REVIEW_VALIDATION.md) inspected at the start of T005-A was **NOT READY**: the exported review JSON was missing and all twelve saved reviews were unverified. Later T004-D recovery work is separate; the notebook consumes and revalidates the resulting export and never assumes that a report alone constitutes approval. Training remains disabled.

## Notebook and source changes

- Preserved the A–K notebook structure and existing verified project conventions where possible.
- Added runtime reporting for detected Python/package versions, Torch/CUDA build, CUDA availability, GPU names and memory, plus free/total storage for available runtime locations. The notebook does not assume a Colab GPU model or hard-code a Python version.
- Added opt-in dependency verification and installation. The existing Torch/torchvision versions are constrained during installation; the CUDA NMS operation and `pip check` are verified. No automatic PyTorch/CUDA upgrade is requested.
- Restricted repository acquisition to the approved AgriVision GitHub URL and a full reviewed commit SHA. Private authentication is delegated to a separately configured Git credential helper; no credentials appear in notebook source.
- Added optional Drive path configuration for archives, manifests, checkpoints, experiment metadata, and reports. Mounting and each snapshot write require explicit function calls; no Drive upload runs automatically.
- Added [`src/agrivision/training/readiness.py`](../src/agrivision/training/readiness.py), which invokes the existing T004-D read-only validators and Scenario B `require_approval` check. It requires a complete review export with no cross-partition confirmed-equivalent pairs, explicit materialization authorization, matching approved archive/manifest/policy hashes, the exact six-class mapping and approved partition counts, verified train/validation bytes, and a distinct test tree with verified file checksums. The test tree is never passed to Ultralytics.
- Kept a disabled YOLOv8n-cls training template (`TRAINING_ENABLED = False`) with 224px inputs, seed 42, configurable epochs/batch size, CUDA device selection only when available, local checksum-verified weights, a unique experiment ID, explicit output paths, and compatibility checks for resume.
- Added unique checkpoint snapshots preserving `best.pt`, `last.pt`, run configuration, environment, manifest, results, and SHA-256 inventory. Recovery requires verified snapshot contents and compatible experiment metadata.

## Dependency requirements

`requirements-colab.txt` pins Ultralytics 8.3.78, NumPy 2.1.1, OpenCV 4.11.0.86, pandas 2.2.3, Pillow 11.2.1, scikit-learn 1.6.1, and installs the repository package. PyTorch and torchvision remain runtime-provided. Before install, the notebook records their detected versions and constrains pip to those exact versions. After install, it verifies the pinned package versions, Torch/torchvision CPU and available CUDA operators, and dependency consistency.

The chosen dependency set has not been resolved or exercised in a live Colab runtime during this task.

## Runtime and GPU readiness

Notebook section B is a read-only runtime probe. It reports detected Python version, Torch/torchvision/Ultralytics and related package versions, CUDA availability/build, GPU device names and memory, and storage capacity. The dependency smoke test checks CPU NMS and CUDA NMS only if CUDA is available. No live Colab session was used; **GPU readiness has not been tested or established**.

## Drive storage

Drive mounting is optional and user-invoked. The notebook provides locations for archives, manifests, checkpoints, metadata, and reports. Backup code requires a mounted MyDrive path and a completed run, creates an exclusive versioned snapshot, and verifies copied checksums. No automatic mount or upload occurs.

## Dataset gate behavior

Training readiness fails closed unless all of the following hold:

1. The repository's existing T004-D input/evidence verification and review-export validation succeed for all 12 pairs; no reviews are missing and no confirmed equivalence crosses Scenario B partitions.
2. Scenario B materialization is explicitly authorized through the existing approval-file and separately supplied approval SHA-256 mechanism.
3. Archive, approved CSV manifest, and exclusion-policy hashes match the provided approved digests and repository evidence.
4. The six alphabetical classes and exact approved Scenario B train/validation/test counts match.
5. Materialized train/validation files and independently staged test files match the approved manifest checksums and layout.
6. The test partition is outside the train/validation root; only that train/validation root is passed to classification training.

This gate does not materialize any dataset or change the approval workflow. The T004-D export and approvals must be supplied and revalidated before readiness can pass.

## Tests and checks

- `python -m pytest -q`: **59 passed**.
- `python -m pip check`: **No broken requirements found**.
- Ruff on the changed Python source and tests: **All checks passed**.
- Notebook code cells compiled and notebook schema/section checks passed in the full test suite.

## Remaining prerequisites

- Complete and validate T004-D review-export recovery separately; retain its validated export.
- Complete required human review and obtain the explicit Scenario B materialization approval and its SHA-256.
- Materialize and verify the approved Scenario B dataset using the existing workflow; stage train/validation separately from test.
- Supply approved archive, manifest, policy, and approval digests, and independently stage locally reviewed YOLOv8n-cls weights.
- Test dependency resolution and GPU smoke checks on the intended Colab runtime before any future training task.
- Keep training disabled until the separate prerequisites and approvals are complete.
