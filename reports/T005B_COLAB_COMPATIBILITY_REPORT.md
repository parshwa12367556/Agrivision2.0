# T005-B Live Colab GPU and dependency compatibility report

## Final status

**LIVE COLAB VERIFICATION BLOCKED — NOT ESTABLISHED.** No active Colab runtime output was supplied or connected during this task. The inspected Colab browser page was the welcome/intro notebook, and the workspace notebook had no executed cells. No GPU, CUDA operator, or full Colab package resolution result is claimed.

The notebook now contains callable runtime diagnostics, a runtime-constrained pip dry run, and non-training smoke tests. They have not been executed in Colab. No training package was installed, no model was initialized, and no dataset was materialized.

## Runtime evidence

| Environment | Observed result |
|---|---|
| Workspace Python | 3.12.10 |
| Workspace platform | Windows x86-64 |
| Workspace PyTorch / torchvision / Ultralytics | Not installed |
| Workspace CUDA / NVIDIA GPU | Not applicable; no Torch runtime |
| Colab Python / Torch / torchvision / CUDA build | Not observed |
| Colab GPU model / memory / storage | Not observed |

The local Python 3.12.10 satisfies this repository's `requires-python = ">=3.12,<3.14"`. It is not evidence about the Google Colab runtime.

## Required versions and published compatibility metadata

The Colab requirements install the project (`-e .`) and pin Ultralytics 8.3.78, NumPy 2.1.1, OpenCV 4.11.0.86, pandas 2.2.3, Pillow 11.2.1, and scikit-learn 1.6.1. The project pins PyYAML 6.0.2. Torch and torchvision are intentionally not pinned in project requirements; the runtime supplies them.

| Package | Required version | Published metadata relevant to compatibility |
|---|---:|---|
| AgriVision | 0.1.0 | Python `>=3.12,<3.14`; PyYAML 6.0.2 |
| Ultralytics | 8.3.78 | Python `>=3.8`; requires NumPy `>=1.23.0,<=2.1.1`, Torch `>=1.8.0`, torchvision `>=0.9.0`; its tagged project metadata includes the Windows Torch 2.4.0 exclusion |
| NumPy | 2.1.1 | Python `>=3.10`; PyPI publishes CPython 3.12 and 3.13 wheels; exact pin meets Ultralytics' upper bound |
| OpenCV | 4.11.0.86 | Python `>=3.6`; requires NumPy `>=1.26.0` on Python `>=3.12`; the NumPy 2.1.1 pin satisfies that constraint; PyPI uses ABI-compatible wheels |
| pandas | 2.2.3 | Python `>=3.9`; requires NumPy `>=1.26.0` on Python `>=3.12`; NumPy 2.1.1 satisfies it; CPython 3.12/3.13 wheels are published |
| Pillow | 11.2.1 | Python `>=3.9`; CPython 3.12/3.13 wheels are published |
| scikit-learn | 1.6.1 | Python `>=3.9`; requires NumPy `>=1.19.5` and SciPy `>=1.6.0`; CPython 3.12/3.13 wheels are published |
| PyYAML | 6.0.2 | Python `>=3.8`; CPython 3.12/3.13 wheels are published |

Evidence: [Ultralytics 8.3.78 PyPI metadata](https://pypi.org/pypi/ultralytics/8.3.78/json), [tagged Ultralytics dependency declaration](https://raw.githubusercontent.com/ultralytics/ultralytics/v8.3.78/pyproject.toml), and the corresponding [NumPy](https://pypi.org/pypi/numpy/2.1.1/json), [OpenCV](https://pypi.org/pypi/opencv-python/4.11.0.86/json), [pandas](https://pypi.org/pypi/pandas/2.2.3/json), [Pillow](https://pypi.org/pypi/Pillow/11.2.1/json), [scikit-learn](https://pypi.org/pypi/scikit-learn/1.6.1/json), and [PyYAML](https://pypi.org/pypi/PyYAML/6.0.2/json) release metadata.

The pinned NumPy/OpenCV/pandas requirements are mutually consistent by published version constraints for Python 3.12+. The Colab dependency file does not install the optional development extra. That extra pins Pillow 12.2.0, while the Colab file pins Pillow 11.2.1; do not combine `.[dev]` with the Colab requirements in the same environment.

Ultralytics 8.3.78's metadata requires Python `>=3.8` and publishes a universal wheel, but its classifiers only list through Python 3.12; Python 3.13 is therefore not classifier-affirmed by that release. This metadata check also does not establish that the currently supplied Colab Torch and torchvision builds are mutually ABI/CUDA compatible. Those versions must be detected in the live runtime and tested with the CUDA NMS smoke test.

## Package-resolution evidence

The local environment had no installed Torch/torchvision. A local `pip install --dry-run --report ... -r requirements-colab.txt` was attempted under Windows Python 3.12.10. Pip's partial output selected candidate metadata for Torch 2.15.0 and torchvision 0.29.2 and began downloading package wheels, including large unrelated platform wheels. The command was stopped before it completed or produced a report to avoid unnecessary downloads.

This is **not a successful full resolution** and is **not Colab evidence**: the resolver had no runtime-provided Torch pair to constrain against, and the Windows candidate choices are not a Colab Linux/CUDA plan. No package was installed by this attempt. The notebook's `resolve_colab_dependencies()` now runs an explicit, runtime-specific `pip --dry-run --report` constrained to the detected Torch and torchvision versions; installation requires inspection and explicit review of that plan. No alternative pins were proposed or written because no Colab resolver conflict was observed.

## Notebook diagnostics and safe smoke tests

The updated `notebooks/colab/agrivision_training.ipynb`:

- Reports detected Python and package versions, Torch/CUDA build, CUDA availability, GPU name and memory, and runtime storage.
- Offers a pip dry run bound to the exact runtime Python, Torch, torchvision, CUDA build and availability. It does not install packages. The installer refuses to proceed unless a dry run was produced, reviewed, and the runtime is unchanged.
- Provides `run_nontraining_smoke_tests()` to allocate CPU and (if available) CUDA tensors, test CPU/CUDA NMS, import Ultralytics, load the classification config, and verify that missing T004-D review export and materialization approval fail closed. It does not instantiate YOLO or download weights.
- Keeps `TRAINING_ENABLED = False`.

The notebook's schema and code cells were checked locally, but the diagnostic and smoke-test cells were not run because no Colab kernel was connected and Torch/torchvision/Ultralytics are absent locally.

## Training-gate safeguards

The readiness gate in `src/agrivision/training/readiness.py` requires a valid T004-D export with all twelve reviews accounted for and no confirmed cross-partition equivalence; the existing Scenario B approval verifier and explicit approval SHA-256; verified archive, manifest, and policy hashes; the exact six-class mapping and approved partition counts; verified materialized train/validation bytes; and an independently staged, checksum-verified test partition outside the training root.

Local readiness tests cover complete synthetic fixtures, missing/incomplete review exports, absent materialization authorization, test-root separation, and changed test-image checksums. T004-D human review and materialization remain pending as stated in the task. The gate has not been run against an approved real dataset.

## Automated checks

- `python -m pytest -q`: **60 passed**.
- `python -m pip check`: **No broken requirements found** in the local development environment; this does not validate a Colab package set.
- Ruff on changed Python source/tests: **All checks passed**.
- Notebook nbformat validation, compilation of all code cells, and clean execution/output state: **passed**.

## Remaining requirements and conclusion

1. Connect the approved notebook to an actual Colab runtime and record its Python, Torch, torchvision, CUDA build, GPU model/memory, and free storage.
2. Run and inspect the notebook's runtime-constrained pip dry-run report before considering installation. Preserve the existing Torch/CUDA stack; do not upgrade it silently.
3. If resolution fails or CUDA NMS fails, stop and review a compatible dependency set against the actual runtime before changing project pins.
4. Run the non-training smoke tests only after the dependencies are present; retain their actual output.
5. Complete T004-D validation and Scenario B materialization/approval separately before using the training-readiness gate.

**Conclusion:** published package constraints appear mutually consistent with supported Python 3.12/3.13 wheels for the pinned non-Torch packages, but **actual Colab GPU and Torch/torchvision compatibility remains unverified**. No training or dataset operation was performed.
