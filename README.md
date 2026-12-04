# AgriVision 2.0

Research infrastructure for agricultural leaf disease and condition classification across Groundnut, Sugarcane, Paddy / Rice, Jowar / Sorghum, Turmeric, Chilli and Tobacco. Work proceeds crop by crop, starting with Groundnut.

Use Windows, VS Code and Python 3.12 for local development and CPU tests. The Colab notebook provides an opt-in template for future GPU runs. All seven datasets are unacquired.

- [Windows setup](docs/SETUP_WINDOWS.md)
- [Colab setup](docs/COLAB_SETUP.md)
- [Backup and recovery](docs/BACKUP_AND_RECOVERY.md)
- [Research methodology](docs/RESEARCH_METHODOLOGY.md)
- [License notes](LICENSE_NOTES.md)
- [T001 implementation report](reports/T001_IMPLEMENTATION_REPORT.md)

The Python package uses the editable [src layout](https://packaging.python.org/en/latest/discussions/src-layout-vs-flat-layout/). Store archive copies and raw files under the ignored directories in `data/`. Track reviewed, small metadata under `data/manifests/`. Store local checkpoints and logs in the ignored model and experiment directories.
