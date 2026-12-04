"""Checksums, safe paths and independently verifiable run snapshots."""

import hashlib
import json
import shutil
from dataclasses import asdict, dataclass
from datetime import datetime, timezone
from pathlib import Path, PureWindowsPath
from uuid import uuid4


def sha256_file(path: Path) -> str:
    with path.open("rb") as stream:
        return hashlib.file_digest(stream, "sha256").hexdigest()


def safe_path(root: Path, relative: str) -> Path:
    windows = PureWindowsPath(relative)
    parts = relative.replace(chr(92), "/").split("/")
    if windows.drive or windows.root or any(
        part in {"", ".", ".."} or ":" in part for part in parts
    ):
        raise ValueError(f"Unsafe relative path: {relative}")
    root = root.resolve()
    target = root.joinpath(*parts).resolve()
    if not target.is_relative_to(root):
        raise ValueError(f"Path escapes its root: {relative}")
    return target


def experiment_id(crop_id: str) -> str:
    if not crop_id.isascii() or not crop_id.isalpha() or not crop_id.islower():
        raise ValueError("Expected a lowercase crop identifier")
    stamp = datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%SZ")
    return f"{crop_id}-{stamp}-{uuid4().hex}"


@dataclass(frozen=True)
class CheckpointMetadata:
    filename: str
    sha256: str
    size_bytes: int

    @classmethod
    def from_file(cls, path: Path):
        return cls(path.name, sha256_file(path), path.stat().st_size)

    def to_json(self) -> str:
        return json.dumps(asdict(self), sort_keys=True)


def backup_destination(persistent_root: Path, run_id: str, runtime_root: Path) -> Path:
    root = persistent_root.resolve(strict=True)
    if not root.is_dir() or root.is_relative_to(runtime_root.resolve()):
        raise ValueError("Backup root must be a persistent directory outside runtime storage")
    if safe_path(root, run_id).parent != root:
        raise ValueError("Run ID must be a single directory name")
    return safe_path(root, f"checkpoints/{run_id}/{uuid4().hex}")


def snapshot(files: dict[str, Path], destination: Path) -> Path:
    """Publish checksums only after every copied file matches its source."""
    if not files or "checksums.json" in files:
        raise ValueError("Provide artifacts and reserve checksums.json")
    destination.mkdir(parents=True, exist_ok=False)
    inventory = {}
    for name, source in files.items():
        target = safe_path(destination, name)
        target.parent.mkdir(parents=True, exist_ok=True)
        expected = sha256_file(source)
        shutil.copyfile(source, target)
        if sha256_file(target) != expected or sha256_file(source) != expected:
            raise ValueError(f"Artifact changed during backup: {name}")
        inventory[name] = expected
    marker = destination / "checksums.json"
    with marker.open("x", encoding="utf-8") as stream:
        json.dump(inventory, stream, indent=2, sort_keys=True)
    verify_snapshot(destination)
    return destination


def verify_snapshot(directory: Path) -> dict[str, str]:
    inventory = json.loads((directory / "checksums.json").read_text(encoding="utf-8"))
    if not isinstance(inventory, dict) or not inventory:
        raise ValueError("Snapshot inventory is missing or empty")
    for name, digest in inventory.items():
        if sha256_file(safe_path(directory, name)) != digest:
            raise ValueError(f"Backup checksum mismatch: {name}")
    return inventory
