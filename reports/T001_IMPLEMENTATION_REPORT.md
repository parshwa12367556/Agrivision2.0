# T001 implementation report

## Task and workspace

AgriVision 2.0 T001 covers the Windows, VS Code and Google Colab foundation.
Workspace: C:\Users\patil\Documents\AgriVision-2-Foundation. The existing Documents/AgriVision-2 directory contained debug.log, so a new sibling was selected.

## Architecture and files created

The src layout contains dataset, preprocessing, training, evaluation, inference and utility packages. Configuration and artifacts live outside the importable package. VS Code uses the workspace virtual environment, pytest and Ruff. The file inventory excludes generated environment files.

- .github/workflows/.gitkeep
- .gitignore
- .vscode/extensions.json
- .vscode/settings.json
- configs/datasets/registry.json
- configs/evaluation/.gitkeep
- configs/training/groundnut_yolov8n_cls.yaml
- data/archives/.gitkeep
- data/manifests/.gitkeep
- data/processed/.gitkeep
- data/raw/.gitkeep
- docs/BACKUP_AND_RECOVERY.md
- docs/COLAB_SETUP.md
- docs/RESEARCH_METHODOLOGY.md
- docs/SETUP_WINDOWS.md
- experiments/.gitkeep
- LICENSE_NOTES.md
- models/.gitkeep
- notebooks/colab/agrivision_training.ipynb
- pyproject.toml
- README.md
- requirements-colab.txt
- requirements-local.txt
- scripts/.gitkeep
- src/agrivision/__init__.py
- src/agrivision/datasets/__init__.py
- src/agrivision/datasets/quality.py
- src/agrivision/datasets/registry.py
- src/agrivision/datasets/verification.py
- src/agrivision/evaluation/__init__.py
- src/agrivision/inference/__init__.py
- src/agrivision/preprocessing/__init__.py
- src/agrivision/training/__init__.py
- src/agrivision/training/config.py
- src/agrivision/utils/__init__.py
- src/agrivision/utils/artifacts.py
- tests/test_foundation.py
- reports/T001_IMPLEMENTATION_REPORT.md

## Registry and notebook

Seven records are marked NOT_ACQUIRED in this order: Groundnut, Sugarcane, Paddy, Jowar, Turmeric, Chilli and Tobacco. The Groundnut source and historical hash are candidate and reference metadata. Quality interfaces cover future acquisition and auditing. The staged-tree verifier checks a reviewed manifest and partition integrity.

Notebook sections A–K cover introduction, runtime, dependencies, Drive, GitHub checkout, dataset verification, model configuration, disabled training and continuation, evaluation, backups, and recovery.

## Backup structure

AgriVision-Backups contains datasets, checkpoints/<run-id>/<snapshot-id>, experiments, manifests and research-reports. Snapshots use unique paths and per-file SHA-256 verification. No Drive mount or upload was performed.

## Git and verification evidence

Local main branch only. Git status and ignore rules are reviewed locally. Commit creation is reserved for the project review step.

~~~text
> git init --initial-branch=main [exit 0]
Initialized empty Git repository in C:/Users/patil/Documents/AgriVision-2-Foundation/.git/
> C:/Users/patil/AppData/Local/Programs/Python/Python312/python.exe -m venv .venv [exit 0]
> .\.venv\Scripts\python.exe --version [exit 0]
Python 3.12.10
> .\.venv\Scripts\python.exe -m pip install -e .[dev] [exit 0]
Obtaining file:///C:/Users/patil/Documents/AgriVision-2-Foundation
  Installing build dependencies: started
  Installing build dependencies: finished with status 'done'
  Checking if build backend supports build_editable: started
  Checking if build backend supports build_editable: finished with status 'done'
  Getting requirements to build editable: started
  Getting requirements to build editable: finished with status 'done'
  Preparing editable metadata (pyproject.toml): started
  Preparing editable metadata (pyproject.toml): finished with status 'done'
Collecting PyYAML==6.0.2 (from agrivision==0.1.0)
  Downloading PyYAML-6.0.2-cp312-cp312-win_amd64.whl.metadata (2.1 kB)
Collecting pytest==8.3.5 (from agrivision==0.1.0)
  Downloading pytest-8.3.5-py3-none-any.whl.metadata (7.6 kB)
Collecting build==1.2.2.post1 (from agrivision==0.1.0)
  Downloading build-1.2.2.post1-py3-none-any.whl.metadata (6.5 kB)
Collecting ruff==0.11.13 (from agrivision==0.1.0)
  Downloading ruff-0.11.13-py3-none-win_amd64.whl.metadata (26 kB)
Collecting nbformat==5.10.4 (from agrivision==0.1.0)
  Downloading nbformat-5.10.4-py3-none-any.whl.metadata (3.6 kB)
Collecting packaging>=19.1 (from build==1.2.2.post1->agrivision==0.1.0)
  Downloading packaging-26.4-py3-none-any.whl.metadata (3.5 kB)
Collecting pyproject_hooks (from build==1.2.2.post1->agrivision==0.1.0)
  Downloading pyproject_hooks-1.3.3-py3-none-any.whl.metadata (1.3 kB)
Collecting colorama (from build==1.2.2.post1->agrivision==0.1.0)
  Downloading colorama-0.4.6-py2.py3-none-any.whl.metadata (17 kB)
Collecting fastjsonschema>=2.15 (from nbformat==5.10.4->agrivision==0.1.0)
  Downloading fastjsonschema-2.22.3-py3-none-any.whl.metadata (2.1 kB)
Collecting jsonschema>=2.6 (from nbformat==5.10.4->agrivision==0.1.0)
  Downloading jsonschema-4.26.0-py3-none-any.whl.metadata (7.6 kB)
Collecting jupyter-core!=5.0.*,>=4.12 (from nbformat==5.10.4->agrivision==0.1.0)
  Downloading jupyter_core-5.9.1-py3-none-any.whl.metadata (1.5 kB)
Collecting traitlets>=5.1 (from nbformat==5.10.4->agrivision==0.1.0)
  Downloading traitlets-5.16.1-py3-none-any.whl.metadata (10 kB)
Collecting iniconfig (from pytest==8.3.5->agrivision==0.1.0)
  Downloading iniconfig-2.3.1-py3-none-any.whl.metadata (2.8 kB)
Collecting pluggy<2,>=1.5 (from pytest==8.3.5->agrivision==0.1.0)
  Downloading pluggy-1.7.0-py3-none-any.whl.metadata (5.0 kB)
Collecting attrs>=22.2.0 (from jsonschema>=2.6->nbformat==5.10.4->agrivision==0.1.0)
  Downloading attrs-26.1.0-py3-none-any.whl.metadata (8.8 kB)
Collecting jsonschema-specifications>=2023.03.6 (from jsonschema>=2.6->nbformat==5.10.4->agrivision==0.1.0)
  Downloading jsonschema_specifications-2025.9.1-py3-none-any.whl.metadata (2.9 kB)
Collecting referencing>=0.28.4 (from jsonschema>=2.6->nbformat==5.10.4->agrivision==0.1.0)
  Downloading referencing-0.37.0-py3-none-any.whl.metadata (2.8 kB)
Collecting rpds-py>=0.25.0 (from jsonschema>=2.6->nbformat==5.10.4->agrivision==0.1.0)
  Downloading rpds_py-2026.9.1-cp312-cp312-win_amd64.whl.metadata (4.2 kB)
Collecting platformdirs>=2.5 (from jupyter-core!=5.0.*,>=4.12->nbformat==5.10.4->agrivision==0.1.0)
  Downloading platformdirs-4.14.9-py3-none-any.whl.metadata (5.7 kB)
Collecting typing-extensions>=4.4.0 (from referencing>=0.28.4->jsonschema>=2.6->nbformat==5.10.4->agrivision==0.1.0)
  Downloading typing_extensions-4.16.0-py3-none-any.whl.metadata (3.3 kB)
Downloading PyYAML-6.0.2-cp312-cp312-win_amd64.whl (156 kB)
Downloading build-1.2.2.post1-py3-none-any.whl (22 kB)
Downloading nbformat-5.10.4-py3-none-any.whl (78 kB)
Downloading pytest-8.3.5-py3-none-any.whl (343 kB)
Downloading ruff-0.11.13-py3-none-win_amd64.whl (11.5 MB)
   ---------------------------------------- 11.5/11.5 MB 84.0 kB/s eta 0:00:00
Downloading fastjsonschema-2.22.3-py3-none-any.whl (28 kB)
Downloading jsonschema-4.26.0-py3-none-any.whl (90 kB)
Downloading jupyter_core-5.9.1-py3-none-any.whl (29 kB)
Downloading packaging-26.4-py3-none-any.whl (140 kB)
Downloading pluggy-1.7.0-py3-none-any.whl (27 kB)
Downloading traitlets-5.16.1-py3-none-any.whl (86 kB)
Downloading colorama-0.4.6-py2.py3-none-any.whl (25 kB)
Downloading iniconfig-2.3.1-py3-none-any.whl (7.6 kB)
Downloading pyproject_hooks-1.3.3-py3-none-any.whl (10 kB)
Downloading attrs-26.1.0-py3-none-any.whl (67 kB)
Downloading jsonschema_specifications-2025.9.1-py3-none-any.whl (18 kB)
Downloading platformdirs-4.14.9-py3-none-any.whl (94 kB)
Downloading referencing-0.37.0-py3-none-any.whl (26 kB)
Downloading rpds_py-2026.9.1-cp312-cp312-win_amd64.whl (222 kB)
Downloading typing_extensions-4.16.0-py3-none-any.whl (45 kB)
Building wheels for collected packages: agrivision
  Building editable for agrivision (pyproject.toml): started
  Building editable for agrivision (pyproject.toml): finished with status 'done'
  Created wheel for agrivision: filename=agrivision-0.1.0-0.editable-py3-none-any.whl size=2629 sha256=7731b58570604645f108648089fc5eb1ee261645c7b8ce790ce316bcf9f0d584
  Stored in directory: C:\Users\patil\AppData\Local\Temp\pip-ephem-wheel-cache-dnwk3h2e\wheels\cc\89\fc\2f64b37f11799d3e5af409ecbe3c898551d66454c23d2744af
Successfully built agrivision
Installing collected packages: typing-extensions, traitlets, ruff, rpds-py, PyYAML, pyproject_hooks, pluggy, platformdirs, packaging, iniconfig, fastjsonschema, colorama, attrs, referencing, pytest, jupyter-core, build, agrivision, jsonschema-specifications, jsonschema, nbformat
Successfully installed PyYAML-6.0.2 agrivision-0.1.0 attrs-26.1.0 build-1.2.2.post1 colorama-0.4.6 fastjsonschema-2.22.3 iniconfig-2.3.1 jsonschema-4.26.0 jsonschema-specifications-2025.9.1 jupyter-core-5.9.1 nbformat-5.10.4 packaging-26.4 platformdirs-4.14.9 pluggy-1.7.0 pyproject_hooks-1.3.3 pytest-8.3.5 referencing-0.37.0 rpds-py-2026.9.1 ruff-0.11.13 traitlets-5.16.1 typing-extensions-4.16.0
System.Management.Automation.RemoteException
[notice] A new release of pip is available: 25.0.1 -> 26.3
[notice] To update, run: C:\Users\patil\Documents\AgriVision-2-Foundation\.venv\Scripts\python.exe -m pip install --upgrade pip
> .\.venv\Scripts\python.exe -c import agrivision, sys; print('IMPORT_OK'); print(sys.executable) [exit 0]
IMPORT_OK
C:\Users\patil\Documents\AgriVision-2-Foundation\.venv\Scripts\python.exe
> .\.venv\Scripts\python.exe -m pytest -q [exit 0]
.............                                                            [100%]
13 passed in 2.19s
> .\.venv\Scripts\python.exe -m pip check [exit 0]
No broken requirements found.
> .\.venv\Scripts\python.exe -m pip list --format=freeze [exit 0]
agrivision==0.1.0
attrs==26.1.0
build==1.2.2.post1
colorama==0.4.6
fastjsonschema==2.22.3
iniconfig==2.3.1
jsonschema==4.26.0
jsonschema-specifications==2025.9.1
jupyter_core==5.9.1
nbformat==5.10.4
packaging==26.4
pip==25.0.1
platformdirs==4.14.9
pluggy==1.7.0
pyproject_hooks==1.3.3
pytest==8.3.5
PyYAML==6.0.2
referencing==0.37.0
rpds-py==2026.9.1
ruff==0.11.13
traitlets==5.16.1
typing_extensions==4.16.0
> git branch --show-current [exit 0]
main
> git remote -v [exit 0]
> git diff --check [exit 0]
Ignored paths (True): data/raw/example.jpg, data/processed/example.png, data/archives/example.zip, models/last.pt, experiments/run/results.csv, .env, .venv/Scripts/python.exe
Dataset, weight and training-output scan matches: 0
~~~

## Limitations and remaining risks

Colab access, cloud dependency resolution, CUDA and resume are untested. Identical continuation depends on training state and the runtime. Project licensing and dataset files and provenance require owner review. No crop archive or checkpoint was downloaded and no model was trained.

## Final status

COMPLETE

## Next task

Review T001, then approve T002 for Groundnut dataset reacquisition and verification.
