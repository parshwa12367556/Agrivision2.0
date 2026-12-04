"""Contracts for later dataset acquisition, auditing and preparatory work."""

from dataclasses import dataclass
from pathlib import Path
from typing import Protocol


@dataclass(frozen=True)
class ManifestRow:
    source_file: str
    class_name: str
    partition: str
    sha256: str
    candidate_family_id: str
    augmentation_parent: str | None = None


class DatasetQuality(Protocol):
    def acquire(self, source_url: str, destination: Path) -> Path: ...
    def verify_checksum(self, archive: Path, expected_sha256: str) -> None: ...
    def inspect_archive(self, archive: Path) -> list[str]: ...
    def check_image_decoding(self, source: Path) -> list[str]: ...
    def inventory_raw_labels(self, source: Path) -> dict[str, int]: ...
    def find_exact_duplicates(self, rows: list[ManifestRow]) -> list[list[str]]: ...
    def report_near_duplicate_candidates(self, source: Path) -> list[list[str]]: ...
    def track_augmentation_lineage(self, rows: list[ManifestRow]) -> dict[str, str]: ...
    def validate_annotations(self, source: Path) -> list[str]: ...
    def partition_by_family(self, rows: list[ManifestRow], seed: int) -> list[ManifestRow]: ...
    def write_exclusion_manifest(self, reasons: dict[str, str], destination: Path) -> None: ...


@dataclass(frozen=True)
class SourceImage:
    """Publisher image metadata before any research partition or lineage decisions."""

    source_file: str
    class_name: str
    publisher_split: str
    sha256: str
    size_bytes: int
    width: int | None
    height: int | None
    image_format: str | None
    dhash: str | None
    decode_error: str | None
