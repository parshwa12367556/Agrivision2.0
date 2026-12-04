"""Verify a staged classification tree against a reviewed manifest."""

import json
from pathlib import Path

from agrivision.utils.artifacts import safe_path, sha256_file

IMAGE_SUFFIXES = {".jpg", ".jpeg", ".png", ".bmp", ".tif", ".tiff", ".webp"}


def verify_dataset(root: Path, archive: Path, archive_sha256: str,
                   manifest: Path, manifest_sha256: str) -> dict:
    if not root.is_dir() or sha256_file(archive) != archive_sha256:
        raise ValueError("Missing dataset directory or archive checksum mismatch")
    if sha256_file(manifest) != manifest_sha256:
        raise ValueError("Manifest checksum mismatch")
    record = json.loads(manifest.read_text(encoding="utf-8"))
    classes = record["classes"]
    if not classes or classes != {name: index for index, name in enumerate(sorted(classes))}:
        raise ValueError("Expected the alphabetical class-to-index mapping")
    excluded = set()
    for row in record["exclusions"]:
        if not row["reason"].strip() or row["source_file"] in excluded:
            raise ValueError("Exclusions require unique sources and an audit reason")
        excluded.add(row["source_file"])
    counts = {}
    for split in ("train", "val"):
        folder = safe_path(root, split)
        if {entry.name for entry in folder.iterdir() if entry.is_dir()} != classes.keys():
            raise ValueError(f"Class directories do not match for {split}")
        counts[split] = {name: 0 for name in classes}
    families, digests, seen = {}, {}, set()
    for row in record["files"]:
        split, label = row["partition"], row["class_name"]
        family, digest = row["candidate_family_id"], row["sha256"]
        relative = row["path"]
        parts = relative.split("/")
        if (
            split not in counts or label not in classes or len(parts) < 3
            or parts[:2] != [split, label] or not family or relative in seen
            or row["source_file"] in excluded
        ):
            raise ValueError(f"Invalid manifest row: {relative}")
        path = safe_path(root, relative)
        if path.suffix.lower() not in IMAGE_SUFFIXES or sha256_file(path) != digest:
            raise ValueError(f"Unsupported file or checksum mismatch: {relative}")
        if families.setdefault(family, split) != split or digests.setdefault(digest, split) != split:
            raise ValueError("Family or exact duplicate crosses partitions")
        counts[split][label] += 1
        seen.add(relative)
    actual = {
        path.relative_to(root).as_posix()
        for split in counts for path in (root / split).rglob("*")
        if path.is_file()
    }
    if actual != seen or "test" in {entry.name for entry in root.iterdir()} or any(
        not count for split_counts in counts.values() for count in split_counts.values()
    ):
        raise ValueError("Expected a complete, nonempty train/val tree without test data")
    return {"classes": classes, "counts": counts, "manifest_sha256": manifest_sha256}
