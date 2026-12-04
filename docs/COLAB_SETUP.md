# Google Colab setup

Open `notebooks/colab/agrivision_training.ipynb` in VS Code or upload it manually through Colab's notebook picker. Section B probes the runtime. T001 ends with offline notebook validation.

For future approved work, use Runtime → Change runtime type to select an available GPU, run B, and check the CUDA device, GPU memory and storage. Colab resources and session life vary. Acquire the approved repository commit in E before invoking C. Mount Drive in D only when you authorize access. [Google Colab FAQ](https://research.google.com/colaboratory/faq.html)

The cloud requirements pin a YOLOv8-era Ultralytics release and compatible Python-data package baselines. The notebook checks Python 3.12 or 3.13 and a working runtime-provided Torch/torchvision GPU pair, then constrains pip to retain that pair. Record the resolved package list and CUDA build for each approved run. The cloud pins require resolution and a GPU smoke check in the chosen runtime. [Ultralytics release metadata](https://pypi.org/project/ultralytics/8.3.78/)

Review data provenance and licensing before calling F or H. The configuration specifies YOLOv8n classification, a train/val directory, 224px inputs to limit compute, a 50-epoch initial budget, batch 16 adjustable to GPU memory, device 0, seed 42, AdamW, patience 10, deterministic mode, validation and checkpoint saving. These values are planning defaults. Keep independent test data separate. [Ultralytics classification](https://docs.ultralytics.com/tasks/classify/)

The pinned Ultralytics release caps NumPy at 2.1.1. OpenCV 4.11 is pinned alongside it. A dedicated compatible runtime may be necessary if the stock Colab image has conflicting packages. [Ultralytics dependency declarations](https://github.com/ultralytics/ultralytics/blob/v8.3.78/pyproject.toml)
