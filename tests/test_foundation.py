import hashlib
import json
import subprocess
import sys
from pathlib import Path

import nbformat
import pytest

import agrivision
from agrivision.datasets.registry import CROP_IDS, load_registry
from agrivision.datasets.verification import verify_dataset
from agrivision.training.config import load_training_config
from agrivision.utils.artifacts import (
    CheckpointMetadata,
    backup_destination,
    experiment_id,
    safe_path,
    sha256_file,
    snapshot,
    verify_snapshot,
)

ROOT = Path(__file__).resolve().parents[1]
CONFIG = ROOT / "configs/training/groundnut_yolov8n_cls.yaml"


def test_package_import():
    assert agrivision.__name__ == "agrivision"


def test_registry_schema_and_ids():
    entries = load_registry(ROOT / "configs/datasets/registry.json")
    assert tuple(entry["crop_id"] for entry in entries) == CROP_IDS
    assert len(entries) == 7
    assert all(entry["acquisition_status"] == "NOT_ACQUIRED" for entry in entries[1:])
    assert entries[0]["historical_archive_sha256"]
    assert entries[0]["archive_sha256"] == entries[0]["historical_archive_sha256"]


def test_config_parsing_and_validation(tmp_path):
    config = load_training_config(CONFIG)
    assert (config["imgsz"], config["epochs"], config["seed"]) == (224, 50, 42)
    malformed = tmp_path / "invalid.yaml"
    malformed.write_text(CONFIG.read_text().replace("batch: 16", "batch: true"))
    with pytest.raises(ValueError, match="batch"):
        load_training_config(malformed)


def test_sha256_and_checkpoint_metadata(tmp_path):
    artifact = tmp_path / "sample.bin"
    artifact.write_bytes(b"abc")
    expected = hashlib.sha256(b"abc").hexdigest()
    assert sha256_file(artifact) == expected
    assert json.loads(CheckpointMetadata.from_file(artifact).to_json()) == {
        "filename": "sample.bin", "sha256": expected, "size_bytes": 3,
    }


@pytest.mark.parametrize("path", ["../escape", "C:/escape", "/escape", "a//b"])
def test_safe_path(tmp_path, path):
    assert safe_path(tmp_path, "a/b") == tmp_path / "a" / "b"
    with pytest.raises(ValueError):
        safe_path(tmp_path, path)


def test_experiment_identifier():
    first = experiment_id("groundnut")
    assert first.startswith("groundnut-")
    assert first != experiment_id("groundnut")
    with pytest.raises(ValueError):
        experiment_id("../groundnut")


def test_backup_destination_and_integrity(tmp_path):
    runtime = tmp_path / "runtime"
    persistent = tmp_path / "persistent"
    runtime.mkdir()
    persistent.mkdir()
    with pytest.raises(ValueError):
        backup_destination(runtime, "run", runtime)
    source = runtime / "fixture"
    source.write_bytes(b"synthetic")
    destination = backup_destination(persistent, "run", runtime)
    assert snapshot({"artifact.bin": source}, destination) == destination
    assert verify_snapshot(destination) == {"artifact.bin": sha256_file(source)}
    with pytest.raises(FileExistsError):
        snapshot({"artifact.bin": source}, destination)
    (destination / "artifact.bin").write_bytes(b"changed")
    with pytest.raises(ValueError, match="checksum"):
        verify_snapshot(destination)


def test_dataset_verification_and_family_isolation(tmp_path):
    archive = tmp_path / "archive.fixture"
    archive.write_bytes(b"synthetic archive")
    root = tmp_path / "staged"
    rows = []
    for split in ("train", "val"):
        relative = f"{split}/healthy/example.jpg"
        image = root / relative
        image.parent.mkdir(parents=True)
        image.write_bytes(split.encode())
        rows.append({"partition": split, "class_name": "healthy", "path": relative,
                     "source_file": f"{split}.jpg", "candidate_family_id": split,
                     "sha256": sha256_file(image)})
    manifest = tmp_path / "manifest.json"
    data = {"classes": {"healthy": 0}, "exclusions": [], "files": rows}
    manifest.write_text(json.dumps(data))
    args = (root, archive, sha256_file(archive), manifest)
    assert verify_dataset(*args, sha256_file(manifest))["counts"]["val"] == {"healthy": 1}
    rows[1]["candidate_family_id"] = "train"
    manifest.write_text(json.dumps(data))
    with pytest.raises(ValueError, match="crosses partitions"):
        verify_dataset(*args, sha256_file(manifest))


def test_notebook_schema_and_sections():
    notebook = nbformat.read(ROOT / "notebooks/colab/agrivision_training.ipynb", as_version=4)
    nbformat.validate(notebook)
    assert [cell.source[3] for cell in notebook.cells if cell.cell_type == "markdown"] == list("ABCDEFGHIJK")
    sources = "\n".join(cell.source for cell in notebook.cells)
    assert "PROVISIONAL_EXPERIMENT" in sources
    assert "2dadc6830da158299ac06a5238a4f8e978f19b2a6be37b0ad59dd04ee94cf339" in sources
    assert "11fa19f2aea79bc960d680a13f82f22105982b325eb9e17a4a5e1a9f8245980a" in sources
    assert "NVIDIA T4" in sources
    assert "pilot" in sources.lower()
    assert "last.pt" in sources
    assert "INTERNAL_TEST" in sources
    assert "best.pt" in sources
    assert "backup_provisional_run" in sources
    assert "mount_drive()" in sources
    for cell in notebook.cells:
        if cell.cell_type == "code":
            compile(cell.source, cell.id, "exec")
            assert cell.execution_count is None
            assert not cell.outputs


def test_imports_and_notebook_have_no_download_side_effects(tmp_path):
    notebook = nbformat.read(ROOT / "notebooks/colab/agrivision_training.ipynb", as_version=4)
    sources = "\n".join(cell.source for cell in notebook.cells if cell.cell_type == "code")
    compile(sources, str(ROOT / "notebooks/colab/agrivision_training.ipynb"), "exec")
    assert not list(tmp_path.iterdir())
