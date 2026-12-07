import argparse
import json
import shutil
import sys
import time
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))


def sha256_file(path: Path) -> str:
    from agrivision.utils.artifacts import sha256_file as calculate_sha256

    return calculate_sha256(path)

CHECKPOINT_SHA256 = "11fa19f2aea79bc960d680a13f82f22105982b325eb9e17a4a5e1a9f8245980a"
CHECKPOINT_URL = "https://github.com/ultralytics/assets/releases/download/v8.3.0/yolov8n-cls.pt"

CLASS_TO_INDEX = {
    "early_leaf_spot_1": 0,
    "early_rust_1": 1,
    "healthy_leaf_1": 2,
    "late_leaf_spot_1": 3,
    "nutrition_deficiency_1": 4,
    "rust_1": 5,
}


def verify_runtime(checkpoint: Path, require_t4=True):
    import torch
    import torchvision
    from ultralytics import YOLO

    if not torch.cuda.is_available():
        raise RuntimeError("GPU training requires a verified CUDA runtime")
    device = torch.cuda.current_device()
    name = torch.cuda.get_device_name(device)
    free_bytes, total_bytes = torch.cuda.mem_get_info(device)
    if "T4" not in name:
        raise RuntimeError(f"Expected an NVIDIA T4 GPU; detected {name}")
    if free_bytes < 6 * 1024**3:
        raise RuntimeError(
            f"NVIDIA T4 free memory is too low: {free_bytes / 1024**3:.2f} GiB"
        )
    boxes = torch.tensor([[0.0, 0.0, 10.0, 10.0]], device="cuda")
    scores = torch.tensor([0.9], device="cuda")
    try:
        torchvision.ops.nms(boxes, scores, 0.5)
    except Exception as error:
        raise RuntimeError("torchvision CUDA NMS smoke test failed") from error
    try:
        YOLO(str(checkpoint))
    except Exception as error:
        raise RuntimeError("Ultralytics cannot initialize YOLOv8n-cls") from error
    return {
        "torch": torch.__version__,
        "torchvision": torchvision.__version__,
        "ultralytics": __import__("ultralytics").__version__,
        "cuda": torch.version.cuda,
        "gpu": name,
        "free_memory_bytes": free_bytes,
        "total_memory_bytes": total_bytes,
    }


def verify_checkpoint(path: Path) -> dict:
    path = Path(path).resolve(strict=True)
    digest = sha256_file(path)
    if digest != CHECKPOINT_SHA256:
        raise ValueError(
            f"Checkpoint SHA-256 mismatch: expected {CHECKPOINT_SHA256}, got {digest}"
        )
    return {
        "path": str(path),
        "sha256": digest,
        "size_bytes": path.stat().st_size,
        "source_url": CHECKPOINT_URL,
    }


def verify_dataset(root: Path) -> dict:
    from agrivision.datasets.provisional_g_artifacts import verify_provisional_dataset

    root = Path(root).resolve(strict=True)
    if not root.is_dir():
        raise FileNotFoundError(root)
    dataset_root = root.parent
    data = verify_provisional_dataset(dataset_root)
    if root.name != "train_val" or "test" in {path.name for path in root.iterdir()}:
        raise ValueError("Training root must not contain a test partition")
    if root.resolve() == (dataset_root / "test").resolve():
        raise ValueError("Internal test cannot be used for training")
    for split in ("train", "val"):
        split_root = root / split
        if {path.name for path in split_root.iterdir() if path.is_dir()} != set(CLASS_TO_INDEX):
            raise ValueError(f"{split} classes do not match the six-class mapping")
    return data


def train(args):
    import torch
    from ultralytics import YOLO

    root = Path(args.data).resolve(strict=True)
    if root.name != "train_val":
        raise ValueError("The training data root must be a separate train_val directory")
    receipt = verify_dataset(root)
    checkpoint = verify_checkpoint(Path(args.checkpoint))
    runtime = verify_runtime(Path(checkpoint["path"]))
    runtime["started_at_utc"] = datetime.now(timezone.utc).isoformat()
    runtime["torch_cuda_build"] = torch.version.cuda
    runtime["cuda_device_properties"] = str(torch.cuda.get_device_properties(0))
    torch.cuda.reset_peak_memory_stats(0)

    runs = Path(args.runs).resolve()
    runs.mkdir(parents=True, exist_ok=True)
    mode = args.mode
    name = "PROVISIONAL_G_PILOT" if mode == "pilot" else "PROVISIONAL_G_FULL"
    run_dir = runs / name
    if args.resume and args.resume_local:
        raise ValueError("Choose either a Drive snapshot or --resume-local, not both")
    if run_dir.exists() and not args.resume and not args.resume_local:
        raise FileExistsError(f"Refusing to overwrite run directory: {run_dir}")
    if args.resume and run_dir.exists():
        raise FileExistsError(
            f"Refusing to merge a Drive snapshot with existing local run data: {run_dir}"
        )
    if args.resume_local and not run_dir.is_dir():
        raise FileNotFoundError(f"No local run directory to resume: {run_dir}")

    epochs = args.pilot_epochs if mode == "pilot" else args.full_epochs
    resume = args.resume
    resume_inventory = None
    resume_marker = None
    if args.resume_local:
        metadata_path = run_dir / "provisional_runtime.json"
        resume_path = run_dir / "weights" / "last.pt"
        if not metadata_path.is_file() or not resume_path.is_file():
            raise FileNotFoundError("Local resume requires runtime metadata and weights/last.pt")
        resume_marker = json.loads(metadata_path.read_text(encoding="utf-8"))
        resume_digest = sha256_file(resume_path)
        if (
            resume_marker.get("experiment_label") != "PROVISIONAL_EXPERIMENT"
            or resume_marker.get("run_name") != name
            or resume_marker.get("manifest_sha256") != receipt["manifest_sha256"]
            or resume_marker.get("dataset_receipt_sha256")
            != sha256_file(root.parent / "PROVISIONAL_DATASET_RECEIPT.json")
            or resume_marker.get("train_val_output_sha256")
            != receipt["train_val_output_sha256"]
            or resume_marker.get("independent_test_output_sha256")
            != receipt["independent_test_output_sha256"]
            or resume_marker.get("last_checkpoint_sha256") != resume_digest
        ):
            raise ValueError("Local checkpoint metadata or dataset identity mismatch")
        pilot_marker_sha256 = resume_marker.get("pilot_marker_sha256")
        model = YOLO(str(resume_path))
    elif resume:
        from agrivision.utils.artifacts import verify_snapshot

        snapshot_root = Path(resume).resolve(strict=True)
        resume_inventory = verify_snapshot(snapshot_root)
        if "weights/last.pt" not in resume_inventory:
            raise ValueError("Drive snapshot has no checksummed weights/last.pt")
        run_dir.mkdir(parents=True)
        for relative, expected_digest in resume_inventory.items():
            source = snapshot_root / relative
            destination = run_dir / relative
            destination.parent.mkdir(parents=True, exist_ok=True)
            shutil.copyfile(source, destination)
            if sha256_file(destination) != expected_digest:
                raise ValueError(f"Restored checkpoint artifact checksum mismatch: {relative}")
        resume_path = run_dir / "weights" / "last.pt"
        marker_path = snapshot_root / "provisional_runtime.json"
        if not marker_path.is_file():
            raise ValueError("Drive snapshot has no provisional runtime metadata")
        resume_marker = json.loads(marker_path.read_text(encoding="utf-8"))
        if (
            resume_marker.get("experiment_label") != "PROVISIONAL_EXPERIMENT"
            or resume_marker.get("run_name") != name
            or resume_marker.get("manifest_sha256") != receipt["manifest_sha256"]
            or resume_marker.get("dataset_receipt_sha256")
            != sha256_file(root.parent / "PROVISIONAL_DATASET_RECEIPT.json")
            or resume_marker.get("train_val_output_sha256")
            != receipt["train_val_output_sha256"]
            or resume_marker.get("independent_test_output_sha256")
            != receipt["independent_test_output_sha256"]
        ):
            raise ValueError("Drive checkpoint snapshot does not match this provisional dataset/run")
        pilot_marker_sha256 = resume_marker.get("pilot_marker_sha256")
        resume_digest = resume_inventory["weights/last.pt"]
        model = YOLO(str(resume_path))
    else:
        resume_path = None
        resume_digest = None
        pilot_marker_sha256 = None
        model = YOLO(str(checkpoint["path"]))
    if mode == "full":
        pilot_marker = runs / "PROVISIONAL_G_PILOT" / "pilot_complete.json"
        if pilot_marker.is_file():
            pilot_marker_sha256 = sha256_file(pilot_marker)
        elif not (resume or args.resume_local) or not pilot_marker_sha256:
            raise RuntimeError("Run and persist the short pilot before full training")
        if len(pilot_marker_sha256) != 64:
            raise ValueError("Full run is not bound to a completed pilot record")
    resume_requested = bool(resume or args.resume_local)
    kwargs = {
        "data": str(root),
        "imgsz": 224,
        "epochs": epochs,
        "batch": args.batch,
        "device": 0,
        "seed": 42,
        "optimizer": "AdamW",
        "patience": args.patience,
        "val": True,
        "save": True,
        "deterministic": True,
        "project": str(runs),
        "name": name,
        "exist_ok": resume_requested,
        "resume": resume_requested,
    }
    def drive_checkpoint_backup(trainer):
        if trainer is not None and (
            (trainer.epoch + 1) % args.backup_every != 0
            and trainer.epoch + 1 < epochs
        ):
            return
        if not args.drive_root:
            raise RuntimeError("Training requires a mounted persistent Drive backup root")
        drive_root = Path(args.drive_root).resolve(strict=True)
        if not drive_root.is_dir() or drive_root == runs or drive_root in runs.parents:
            raise ValueError("Drive backup root must be a persistent directory outside local runs")
        from agrivision.utils.artifacts import backup_destination, snapshot

        run_path = (
            Path(trainer.save_dir)
            if trainer is not None
            else result_dir
        )
        files = {}
        for path in sorted(run_path.rglob("*")):
            if not path.is_file() or path.name == "checksums.json":
                continue
            relative = path.relative_to(run_path).as_posix()
            files[relative] = path
        dataset_receipt = root.parent / "PROVISIONAL_DATASET_RECEIPT.json"
        files["dataset/PROVISIONAL_DATASET_RECEIPT.json"] = dataset_receipt
        metadata_path = run_path / "provisional_runtime.json"
        metadata_path.write_text(
            json.dumps({
                "experiment_label": "PROVISIONAL_EXPERIMENT",
                "scenario": "G",
                "run_name": name,
                "pilot_marker_sha256": pilot_marker_sha256,
                "manifest_sha256": receipt["manifest_sha256"],
                "dataset_receipt_sha256": sha256_file(dataset_receipt),
                "train_val_output_sha256": receipt["train_val_output_sha256"],
                "independent_test_output_sha256": receipt["independent_test_output_sha256"],
                "checkpoint": checkpoint,
                "runtime": runtime,
                "config": kwargs,
                "resumed_from_sha256": resume_digest,
                "last_checkpoint_sha256": sha256_file(run_path / "weights" / "last.pt"),
                "source_ancestry": "UNKNOWN",
                "augmentation_lineage": "UNKNOWN",
                "publication_grade": False,
            }, indent=2, sort_keys=True) + "\n",
            encoding="utf-8",
        )
        files["provisional_runtime.json"] = metadata_path
        destination = backup_destination(drive_root, name, runs)
        snapshot(files, destination)
        print(f"Drive snapshot saved: {destination}")

    start = time.perf_counter()
    model.add_callback("on_model_save", drive_checkpoint_backup)
    results = model.train(**kwargs)
    runtime["elapsed_seconds"] = time.perf_counter() - start
    runtime["finished_at_utc"] = datetime.now(timezone.utc).isoformat()
    runtime["peak_cuda_allocated_bytes"] = torch.cuda.max_memory_allocated(0)
    runtime["peak_cuda_reserved_bytes"] = torch.cuda.max_memory_reserved(0)
    result_dir = Path(results.save_dir).resolve()
    runtime["runtime_metadata_saved_at_utc"] = datetime.now(timezone.utc).isoformat()

    marker = {
        "experiment_label": "PROVISIONAL_EXPERIMENT",
        "mode": mode,
        "run_name": name,
        "scenario": "G",
        "manifest_sha256": receipt["manifest_sha256"],
        "dataset_receipt_sha256": sha256_file(root.parent / "PROVISIONAL_DATASET_RECEIPT.json"),
        "checkpoint": checkpoint,
        "resume_sha256": resume_digest,
        "pilot_marker_sha256": pilot_marker_sha256,
        "runtime": runtime,
        "config": kwargs,
        "source_ancestry": "UNKNOWN",
        "augmentation_lineage": "UNKNOWN",
        "independence_limitations": receipt["independence_limitations"],
        "publication_grade": False,
    }
    (result_dir / "provisional_runtime.json").write_text(
        json.dumps(marker, indent=2, sort_keys=True) + "\n",
        encoding="utf-8",
    )
    (result_dir / ("pilot_complete.json" if mode == "pilot" else "full_complete.json")).write_text(
        json.dumps(marker, indent=2, sort_keys=True) + "\n",
        encoding="utf-8",
    )
    drive_checkpoint_backup(None)
    print(json.dumps({"result_dir": str(result_dir), "marker": marker}, indent=2))
    return result_dir


def main():
    parser = argparse.ArgumentParser(description="Run the isolated provisional Scenario G YOLOv8n-cls workflow")
    parser.add_argument("mode", choices=("pilot", "full"))
    parser.add_argument("--data", required=True)
    parser.add_argument("--checkpoint", required=True)
    parser.add_argument("--runs", default="experiments/PROVISIONAL_SCENARIO_G/runs")
    parser.add_argument("--pilot-epochs", type=int, default=3)
    parser.add_argument("--full-epochs", type=int, default=50)
    parser.add_argument("--batch", type=int, default=16)
    parser.add_argument("--patience", type=int, default=10)
    parser.add_argument("--resume", type=Path, help="Verified Drive snapshot directory")
    parser.add_argument("--resume-local", action="store_true", help="Resume from a locally verified run")
    parser.add_argument("--drive-root", required=True)
    parser.add_argument("--backup-every", type=int, default=5)
    args = parser.parse_args()
    if args.backup_every < 1:
        parser.error("--backup-every must be at least one")
    if args.batch < 1 or args.pilot_epochs < 1 or args.full_epochs < 1:
        parser.error("batch and epoch counts must be positive")
    train(args)


if __name__ == "__main__":
    main()
