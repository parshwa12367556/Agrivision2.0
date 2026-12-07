import json
from pathlib import Path

import pytest

from agrivision.datasets import provisional_g_artifacts as artifacts


def _dataset(tmp_path, monkeypatch):
    classes = artifacts.CLASS_TO_INDEX
    counts = {
        split: {label: 1 for label in classes}
        for split in ("train", "val", "test")
    }
    monkeypatch.setattr(artifacts, "PARTITION_COUNTS", counts)
    monkeypatch.setattr(artifacts, "EXPECTED_FILE_COUNTS", {"train_val": 12, "test": 6})
    root = tmp_path / "dataset"
    for split in ("train", "val"):
        for label in classes:
            path = root / "train_val" / split / label / "one.jpg"
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_bytes(f"{split}-{label}".encode())
    for label in classes:
        path = root / "test" / label / "one.jpg"
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_bytes(f"test-{label}".encode())
    train_hash, _, _ = artifacts.tree_sha256(root / "train_val")
    test_hash, _, _ = artifacts.tree_sha256(root / "test")
    receipt = {
        "experiment_label": artifacts.EXPERIMENT_LABEL,
        "scenario": "G",
        "publication_grade": False,
        "missing_reviews_and_approvals_disclosed": True,
        "manifest_sha256": artifacts.PINNED_MANIFEST_SHA256,
        "archive_sha256": "a" * 64,
        "class_to_index": classes,
        "partition_counts": counts,
        "source_records": 10361,
        "assigned_records": 10343,
        "held_records": 18,
        "train_val_output_sha256": train_hash,
        "independent_test_output_sha256": test_hash,
    }
    (root / artifacts.RECEIPT_NAME).write_text(json.dumps(receipt), encoding="utf-8")
    return root


def test_verification_rejects_changed_tree_hash(tmp_path, monkeypatch):
    root = _dataset(tmp_path, monkeypatch)
    result = artifacts.verify_provisional_dataset(root)
    assert result["train_val_image_count"] == 12
    assert result["test_image_count"] == 6
    (root / "test" / "rust_1" / "one.jpg").write_bytes(b"tampered")
    with pytest.raises(ValueError, match="tree checksum"):
        artifacts.verify_provisional_dataset(root)


def test_upload_archive_round_trip_is_verified_and_never_overwrites(tmp_path, monkeypatch):
    root = _dataset(tmp_path, monkeypatch)
    archive = tmp_path / "upload.zip"
    packaged = artifacts.package_dataset(root, archive)
    restored = tmp_path / "restored"
    result = artifacts.extract_upload_archive(
        archive, Path(packaged["sha256_file"]), restored
    )
    assert result["train_val_output_sha256"] == packaged["train_val_output_sha256"]
    assert result["independent_test_output_sha256"] == packaged["independent_test_output_sha256"]
    with pytest.raises(FileExistsError, match="Refusing to overwrite"):
        artifacts.extract_upload_archive(
            archive, Path(packaged["sha256_file"]), restored
        )
