import argparse
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

CLASS_NAMES = [
    "early_leaf_spot_1",
    "early_rust_1",
    "healthy_leaf_1",
    "late_leaf_spot_1",
    "nutrition_deficiency_1",
    "rust_1",
]


def evaluate(model_path: Path, test_root: Path, output: Path) -> dict:
    from ultralytics import YOLO
    import numpy as np
    from sklearn.metrics import (
        accuracy_score,
        confusion_matrix,
        f1_score,
        precision_recall_fscore_support,
    )
    from agrivision.datasets.provisional_g_artifacts import verify_provisional_dataset
    from agrivision.utils.artifacts import sha256_file

    model_path = model_path.resolve(strict=True)
    test_root = test_root.resolve(strict=True)
    output = output.resolve()

    if test_root.name != "test" or test_root.parent.name == "train_val":
        raise ValueError("Internal test must be physically separate from train/validation")
    if not test_root.is_dir():
        raise FileNotFoundError(test_root)
    dataset = verify_provisional_dataset(test_root.parent)
    if (
        dataset["experiment_label"] != "PROVISIONAL_EXPERIMENT"
        or dataset["manifest_sha256"]
        != "2dadc6830da158299ac06a5238a4f8e978f19b2a6be37b0ad59dd04ee94cf339"
    ):
        raise ValueError("Internal test is not the verified provisional Scenario G test")
    run_root = model_path.parent.parent
    completion = run_root / "full_complete.json"
    if not completion.is_file():
        raise ValueError("Internal test evaluation requires a finalized full-run marker")
    finalized = json.loads(completion.read_text(encoding="utf-8"))
    if (
        finalized.get("experiment_label") != "PROVISIONAL_EXPERIMENT"
        or finalized.get("mode") != "full"
        or finalized.get("manifest_sha256") != dataset["manifest_sha256"]
        or finalized.get("dataset_receipt_sha256")
        != sha256_file(test_root.parent / "PROVISIONAL_DATASET_RECEIPT.json")
        or finalized.get("model_artifacts_sha256", {}).get("weights/best.pt")
        != sha256_file(model_path)
    ):
        raise ValueError("Model is not the finalized best checkpoint for this verified dataset")

    model = YOLO(str(model_path))
    model_names = model.names
    if isinstance(model_names, dict):
        model_names = [model_names[index] for index in sorted(model_names)]
    if list(model_names) != CLASS_NAMES:
        raise ValueError("Finalized checkpoint class order differs from Scenario G")
    y_true = []
    y_pred = []
    for class_index, class_name in enumerate(CLASS_NAMES):
        class_dir = test_root / class_name
        for image in sorted(class_dir.iterdir()):
            if not image.is_file() or image.suffix.lower() not in {
                ".jpg", ".jpeg", ".png", ".bmp", ".tif", ".tiff", ".webp"
            }:
                continue
            result = model.predict(source=str(image), imgsz=224, device=0, verbose=False)[0]
            y_true.append(class_index)
            y_pred.append(int(result.probs.top1))

    y_true = np.asarray(y_true)
    y_pred = np.asarray(y_pred)
    if len(y_true) != dataset["test_image_count"]:
        raise ValueError("Internal test prediction count differs from the verified test inventory")
    precision, recall, f1, support = precision_recall_fscore_support(
        y_true, y_pred, labels=list(range(len(CLASS_NAMES))), zero_division=0
    )
    macro_f1 = f1_score(y_true, y_pred, labels=list(range(len(CLASS_NAMES))), average="macro")
    matrix = confusion_matrix(y_true, y_pred, labels=list(range(len(CLASS_NAMES))))
    report = {
        "experiment_label": "PROVISIONAL_EXPERIMENT",
        "evaluation_stage": "INTERNAL_TEST_AFTER_FINALIZATION",
        "model": str(model_path),
        "test_root": str(test_root),
        "class_names": CLASS_NAMES,
        "accuracy": float(accuracy_score(y_true, y_pred)),
        "macro_precision": float(np.mean(precision)),
        "macro_recall": float(np.mean(recall)),
        "macro_f1": float(macro_f1),
        "weighted_f1": float(f1_score(
            y_true, y_pred, labels=list(range(len(CLASS_NAMES))), average="weighted"
        )),
        "precision": precision.tolist(),
        "recall": recall.tolist(),
        "f1": f1.tolist(),
        "support": support.tolist(),
        "internal_test_tree_sha256": dataset["independent_test_output_sha256"],
        "model_sha256": sha256_file(model_path),
        "confusion_matrix": matrix.tolist(),
        "source_ancestry": "UNKNOWN",
        "augmentation_lineage": "UNKNOWN",
        "limitations": (
            "Internal test is physically separate, but common provenance, augmentation "
            "lineage and dataset construction may limit independence; no publication-grade "
            "validation or independent field generalization is claimed."
        ),
    }
    output.mkdir(parents=True, exist_ok=True)
    (output / "provisional_internal_test_metrics.json").write_text(
        json.dumps(report, indent=2, sort_keys=True) + "\n",
        encoding="utf-8",
    )
    np.savetxt(output / "provisional_internal_test_confusion_matrix.csv", matrix, delimiter=",", fmt="%d")
    print(json.dumps(report, indent=2))
    return report


def main():
    parser = argparse.ArgumentParser(description="Evaluate a finalized provisional model on the separate internal test")
    parser.add_argument("--model", required=True)
    parser.add_argument("--test-root", required=True)
    parser.add_argument("--output", required=True)
    args = parser.parse_args()
    evaluate(Path(args.model), Path(args.test_root), Path(args.output))


if __name__ == "__main__":
    main()
