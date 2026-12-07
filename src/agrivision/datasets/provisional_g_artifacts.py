"""Verify, package, and safely restore a PROVISIONAL Scenario G dataset."""

from __future__ import annotations

import argparse
import hashlib
import json
import os
import shutil
import tempfile
import zipfile
from pathlib import Path, PurePosixPath

from agrivision.datasets.groundnut_scenario_g_gate import (
    CLASS_TO_INDEX,
    PARTITION_COUNTS,
    PINNED_MANIFEST_SHA256,
)
from agrivision.utils.artifacts import safe_path, sha256_file

EXPERIMENT_LABEL = "PROVISIONAL_EXPERIMENT"
RECEIPT_NAME = "PROVISIONAL_DATASET_RECEIPT.json"
EXPECTED_FILE_COUNTS = {"train_val": 8792, "test": 1551}
IMAGE_SUFFIXES = {".jpg", ".jpeg", ".png", ".bmp", ".tif", ".tiff", ".webp"}


def tree_sha256(root: Path) -> tuple[str, int, int]:
    root = Path(root).resolve(strict=True)
    records = []
    total_bytes = 0
    for path in sorted(root.rglob("*")):
        is_junction = getattr(Path, "is_junction", lambda item: False)
        if path.is_symlink() or is_junction(path):
            raise ValueError(f"Dataset tree cannot contain links: {path}")
        if not path.is_file():
            continue
        if path.suffix.lower() not in IMAGE_SUFFIXES:
            raise ValueError(f"Unexpected non-image file in dataset tree: {path}")
        digest = sha256_file(path)
        records.append({"path": path.relative_to(root).as_posix(), "sha256": digest})
        total_bytes += path.stat().st_size
    payload = json.dumps(records, sort_keys=True, separators=(",", ":")).encode("utf-8")
    return hashlib.sha256(payload).hexdigest(), len(records), total_bytes


def _partition_counts(dataset: Path) -> dict:
    counts = {}
    for split in ("train", "val", "test"):
        root = dataset / ("train_val" if split != "test" else "test") / split if split != "test" else dataset / "test"
        class_counts = {}
        for label in CLASS_TO_INDEX:
            folder = root / label
            if not folder.is_dir():
                raise ValueError(f"Missing provisional class directory: {folder}")
            class_counts[label] = sum(
                path.is_file() and path.suffix.lower() in IMAGE_SUFFIXES
                for path in folder.iterdir()
            )
        if {path.name for path in root.iterdir() if path.is_dir()} != set(CLASS_TO_INDEX):
            raise ValueError(f"Unexpected class folders in {root}")
        counts[split] = class_counts
    return counts


def verify_provisional_dataset(dataset_root: Path) -> dict:
    dataset_root = Path(dataset_root)
    is_junction = getattr(Path, "is_junction", lambda path: False)
    if dataset_root.is_symlink() or is_junction(dataset_root):
        raise ValueError(f"Dataset root cannot be a link: {dataset_root}")
    dataset_root = dataset_root.resolve(strict=True)
    receipt_path = dataset_root / RECEIPT_NAME
    if not receipt_path.is_file() or receipt_path.is_symlink():
        raise FileNotFoundError(f"Missing or linked provisional dataset receipt: {receipt_path}")
    receipt = json.loads(receipt_path.read_text(encoding="utf-8"))
    if (
        receipt.get("experiment_label") != EXPERIMENT_LABEL
        or receipt.get("scenario") != "G"
        or receipt.get("publication_grade") is not False
        or receipt.get("missing_reviews_and_approvals_disclosed") is not True
        or receipt.get("manifest_sha256") != PINNED_MANIFEST_SHA256
        or receipt.get("class_to_index") != CLASS_TO_INDEX
        or receipt.get("partition_counts") != PARTITION_COUNTS
        or receipt.get("source_records") != 10361
        or receipt.get("assigned_records") != 10343
        or receipt.get("held_records") != 18
    ):
        raise ValueError("Provisional dataset receipt does not match the pinned Scenario G contract")
    if {path.name for path in dataset_root.iterdir()} != {
        "train_val",
        "test",
        RECEIPT_NAME,
    }:
        raise ValueError("Unexpected entries at the provisional dataset root")
    train_val_root = dataset_root / "train_val"
    if {path.name for path in train_val_root.iterdir()} != {"train", "val"}:
        raise ValueError("Train/validation root must contain only train and val")

    train_val_hash, train_val_files, train_val_bytes = tree_sha256(train_val_root)
    test_hash, test_files, test_bytes = tree_sha256(dataset_root / "test")
    if (
        train_val_hash != receipt.get("train_val_output_sha256")
        or test_hash != receipt.get("independent_test_output_sha256")
        or train_val_files != EXPECTED_FILE_COUNTS["train_val"]
        or test_files != EXPECTED_FILE_COUNTS["test"]
    ):
        raise ValueError("Provisional dataset tree checksum or file count mismatch")
    counts = _partition_counts(dataset_root)
    if counts != PARTITION_COUNTS:
        raise ValueError("Provisional train/validation/test image counts differ from the manifest")
    return {
        "experiment_label": EXPERIMENT_LABEL,
        "manifest_sha256": PINNED_MANIFEST_SHA256,
        "archive_sha256": receipt["archive_sha256"],
        "train_val_output_sha256": train_val_hash,
        "independent_test_output_sha256": test_hash,
        "train_val_image_count": train_val_files,
        "test_image_count": test_files,
        "train_val_bytes": train_val_bytes,
        "test_bytes": test_bytes,
        "partition_counts": counts,
        "receipt": receipt,
    }


def package_dataset(dataset_root: Path, archive_path: Path) -> dict:
    dataset_root = Path(dataset_root).resolve(strict=True)
    verified = verify_provisional_dataset(dataset_root)
    archive_path = Path(archive_path).resolve(strict=False)
    checksum_path = archive_path.with_suffix(archive_path.suffix + ".sha256")
    if archive_path.exists() or checksum_path.exists():
        raise FileExistsError(f"Refusing to overwrite upload package: {archive_path}")
    archive_path.parent.mkdir(parents=True, exist_ok=True)

    files = [dataset_root / RECEIPT_NAME]
    files.extend(sorted(path for path in (dataset_root / "train_val").rglob("*") if path.is_file()))
    files.extend(sorted(path for path in (dataset_root / "test").rglob("*") if path.is_file()))
    try:
        with zipfile.ZipFile(archive_path, "x", compression=zipfile.ZIP_STORED) as output:
            for path in files:
                relative = path.relative_to(dataset_root).as_posix()
                info = zipfile.ZipInfo(relative, date_time=(1980, 1, 1, 0, 0, 0))
                info.compress_type = zipfile.ZIP_STORED
                info.create_system = 3
                info.external_attr = 0o100644 << 16
                with path.open("rb") as source, output.open(info, "w") as destination:
                    shutil.copyfileobj(source, destination, length=1024 * 1024)
        digest = sha256_file(archive_path)
        with checksum_path.open("x", encoding="ascii", newline="\n") as stream:
            stream.write(f"{digest}  {archive_path.name}\n")
    except Exception:
        archive_path.unlink(missing_ok=True)
        checksum_path.unlink(missing_ok=True)
        raise
    return {
        **{key: value for key, value in verified.items() if key != "receipt"},
        "upload_archive": str(archive_path),
        "upload_archive_sha256": digest,
        "sha256_file": str(checksum_path),
        "upload_bytes": archive_path.stat().st_size,
    }


def extract_upload_archive(
    archive_path: Path,
    checksum_path: Path,
    output_root: Path,
) -> dict:
    archive_path = Path(archive_path).resolve(strict=True)
    checksum_path = Path(checksum_path).resolve(strict=True)
    expected = checksum_path.read_text(encoding="ascii").split()[0]
    if len(expected) != 64 or sha256_file(archive_path) != expected:
        raise ValueError("Uploaded dataset archive SHA-256 does not match its sidecar")

    output_root = Path(output_root).resolve(strict=False)
    if output_root.exists() or output_root.is_symlink():
        raise FileExistsError(f"Refusing to overwrite uploaded dataset directory: {output_root}")
    output_root.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(prefix=".provisional-g-upload-", dir=output_root.parent) as temp:
        staged = Path(temp) / "dataset"
        staged.mkdir()
        seen = set()
        with zipfile.ZipFile(archive_path) as source:
            for info in source.infolist():
                name = info.filename
                parsed = PurePosixPath(name)
                mode = info.external_attr >> 16
                if (
                    not name
                    or parsed.is_absolute()
                    or any(part in {"", ".", ".."} for part in parsed.parts)
                    or "\\" in name
                    or name in seen
                    or (mode & 0o170000) == 0o120000
                ):
                    raise ValueError(f"Unsafe or duplicate upload archive member: {name}")
                seen.add(name)
                target = safe_path(staged, name)
                if info.is_dir():
                    target.mkdir(parents=True, exist_ok=True)
                    continue
                target.parent.mkdir(parents=True, exist_ok=True)
                with source.open(info) as input_stream, target.open("xb") as output_stream:
                    shutil.copyfileobj(input_stream, output_stream, length=1024 * 1024)
        result = verify_provisional_dataset(staged)
        os.rename(staged, output_root)
    return {
        **{key: value for key, value in result.items() if key != "receipt"},
        "dataset_root": str(output_root),
    }


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(dest="command", required=True)
    package_parser = commands.add_parser("package")
    package_parser.add_argument("--dataset-root", type=Path, required=True)
    package_parser.add_argument("--archive", type=Path, required=True)
    extract_parser = commands.add_parser("extract")
    extract_parser.add_argument("--archive", type=Path, required=True)
    extract_parser.add_argument("--sha256-file", type=Path, required=True)
    extract_parser.add_argument("--output", type=Path, required=True)
    verify_parser = commands.add_parser("verify")
    verify_parser.add_argument("--dataset-root", type=Path, required=True)
    args = parser.parse_args()
    if args.command == "package":
        result = package_dataset(args.dataset_root, args.archive)
    elif args.command == "extract":
        result = extract_upload_archive(args.archive, args.sha256_file, args.output)
    else:
        verified = verify_provisional_dataset(args.dataset_root)
        result = {key: value for key, value in verified.items() if key != "receipt"}
    print(json.dumps(result, indent=2, sort_keys=True))


if __name__ == "__main__":
    main()
