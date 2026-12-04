"""Load and validate planning defaults."""

from pathlib import Path

import yaml

from agrivision.datasets.registry import CROP_IDS


def load_training_config(path: Path) -> dict:
    config = yaml.safe_load(path.read_text(encoding="utf-8"))
    if not isinstance(config, dict):
        raise ValueError("Expected a YAML mapping")
    if config.get("crop_id") not in CROP_IDS:
        raise ValueError("Unknown crop")
    if config.get("task") != "classify" or config.get("model") != "yolov8n-cls":
        raise ValueError("Expected YOLOv8n classification")
    root = config.get("dataset_root")
    if not isinstance(root, str) or not root.strip() or Path(root).suffix.lower() in {".yaml", ".yml"}:
        raise ValueError("Expected a classification dataset directory")
    for key, minimum in {"imgsz": 1, "epochs": 1, "batch": 1, "patience": 0, "seed": 0, "device": 0}.items():
        value = config.get(key)
        if type(value) is not int or value < minimum:
            raise ValueError(f"Invalid {key}")
    if not isinstance(config.get("optimizer"), str) or not config["optimizer"]:
        raise ValueError("Optimizer is required")
    if any(type(config.get(key)) is not bool for key in ("val", "save", "deterministic")):
        raise ValueError("Expected Boolean flags")
    return config
