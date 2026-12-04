"""Load dataset metadata without acquiring datasets."""

import json
from pathlib import Path

CROP_IDS = ("groundnut", "sugarcane", "paddy", "jowar", "turmeric", "chilli", "tobacco")
FIELDS = frozenset("""
    crop_id crop_name source_url publisher dataset_version license citation
    archive_filename archive_sha256 archive_size_bytes acquisition_status
    annotation_type label_inventory provenance_status quality_audit_status
    split_status historical_archive_sha256
""".split())


def load_registry(path: Path) -> list[dict]:
    registry = json.loads(path.read_text(encoding="utf-8"))
    if registry.get("schema_version") != 1 or not isinstance(registry.get("datasets"), list):
        raise ValueError("Invalid dataset registry schema")
    entries = registry["datasets"]
    for entry in entries:
        if not isinstance(entry, dict) or FIELDS - entry.keys():
            raise ValueError("Dataset registry entry is incomplete")
        if not isinstance(entry["label_inventory"], list):
            raise ValueError("Label inventory must be a list")
        if entry["acquisition_status"] == "NOT_ACQUIRED" and any(
            entry[key] is not None
            for key in ("archive_filename", "archive_sha256", "archive_size_bytes")
        ):
            raise ValueError("Unacquired entries cannot claim a verified local archive")
    if tuple(entry["crop_id"] for entry in entries) != CROP_IDS:
        raise ValueError("Unexpected crop IDs or ordering")
    return entries
