# Windows setup

Use a verified directory outside OneDrive and any deleted-file recovery area. Open it in VS Code as a normal user. Install the recommended Python, Jupyter and Ruff extensions. In a new PowerShell terminal run:

```powershell
py -3.12 --version
git --version
code --version
py -3.12 -m venv .venv
.\.venv\Scripts\Activate.ps1
python -c "import sys; print(sys.executable)"
python -m pip install -e ".[dev]"
python -c "import agrivision; print('IMPORT_OK')"
python -m pytest -q
python -m pip check
```

If activation is restricted, run the same Python commands via `.\.venv\Scripts\python.exe`. Use the interpreter picker to select that executable if another interpreter is already selected. Python.org's last Python 3.12 Windows installer was 3.12.10. Later 3.12 security releases are source-only from Python.org. Use a maintained distribution if your environment requires those patches. [Python 3.12 releases](https://www.python.org/downloads/release/python-31216/)

The local editable install has exact direct development versions in `pyproject.toml`. PyYAML supports YAML config parsing, pytest provides CPU tests, build provides packaging checks, Ruff supports VS Code formatting, and nbformat validates schema. These are selected baseline versions with wheels for local Python 3.12, with transitive resolution left to pip. The cloud requirements are separate.

Review `git status --short`, `git diff --check` and any staged diff before committing. After approval, create a new empty GitHub repository, verify its URL, then use `git remote add origin <approved-new-url>` and `git push -u origin main`. Review the historical project independently before importing anything.
