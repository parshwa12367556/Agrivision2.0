import csv
import hashlib
import json

import pytest

from agrivision.datasets.groundnut_review import (
    BASE_FILES,
    build_review,
    classify_group,
    exclusion,
    filename_hint,
    record_id,
    validate_exclusions,
    verify_input,
)
from agrivision.datasets.quality import SourceImage


def image(path, label="early_rust_1", digest="a" * 64, dhash="0" * 16):
    return SourceImage(path, label, "train", digest, 1, 16, 16, "JPEG", dhash, None)


def test_group_classification():
    a = image("root/a.jpg")
    assert classify_group([a, image("root/b.jpg")]) == "same_label_duplicate"
    assert classify_group([a, image("root/b.jpg", "rust_1")]) == "cross_label_conflict"
    assert classify_group([a, image("root/c.jpg", digest="b" * 64)]) == "unresolved"
    assert classify_group([a]) == "unresolved"


@pytest.mark.parametrize("path", ["", "root/.jpg", "root/name with spaces.JPG", "root/é.jpg"])
def test_stable_reference_and_unusual_filenames(path):
    assert record_id(path) == "groundnut-v3-" + hashlib.sha256(path.encode()).hexdigest()
    assert filename_hint(path) is None


def test_filename_hint_does_not_generate_parent_id():
    assert filename_hint("root/dr_0_123.jpg") == "dr"


def test_exclusion_validation():
    row = image("root/.jpg")
    evidence = [f"exact_duplicates.jsonl#sha256={row.sha256}"]
    item = exclusion(row, "cross_label_conflict", evidence, "quarantine_pending_label_review")
    by_path = {row.source_file: row}
    validate_exclusions([item], by_path)
    with pytest.raises(ValueError):
        validate_exclusions([item, item], by_path)
    with pytest.raises(ValueError):
        validate_exclusions([{**item, "decision_status": "APPROVED"}], by_path)
    with pytest.raises(ValueError):
        validate_exclusions([{**item, "evidence_references": []}], by_path)


def test_missing_source_and_corrupt_metadata(tmp_path):
    from agrivision.datasets.groundnut_review import SOURCE

    audit = tmp_path / "audit"
    audit.mkdir()
    with pytest.raises(FileNotFoundError, match="raw source"):
        verify_input(tmp_path, audit, tmp_path)
    (tmp_path / SOURCE).mkdir(parents=True)
    (audit / "source_provenance.json").write_text(
        json.dumps({"artifact_sha256": {"../bad": "bad"}})
    )
    with pytest.raises(ValueError, match="unexpected or missing"):
        verify_input(tmp_path, audit, tmp_path)
    (audit / "source_provenance.json").write_text(json.dumps({
        "artifact_sha256": {name: "bad" for name in BASE_FILES - {"source_provenance.json"}}
    }))
    for name in BASE_FILES - {"source_provenance.json"}:
        (audit / name).touch()
    with pytest.raises(ValueError, match="checksum mismatch"):
        verify_input(tmp_path, audit, tmp_path)


def test_repeated_artifacts_preserve_images_and_order(tmp_path):
    from dataclasses import asdict

    from PIL import Image

    from agrivision.datasets.groundnut_review import LABELS, SOURCE

    source = tmp_path / SOURCE
    source.mkdir(parents=True)
    audit = tmp_path / "audit"
    audit.mkdir()
    a = image(".jpg")
    b = image("other.jpg", "rust_1")
    c = image("separate.jpg", "rust_1", "b" * 64, "0000000000000001")
    rows = [a, b, c] + [
        image(f"{label}.jpg", label, str(index) * 64)
        for index, label in enumerate(LABELS) if label not in {"early_rust_1", "rust_1"}
    ]
    for row in rows:
        Image.new("RGB", (16, 16)).save(source / row.source_file, format="JPEG")
    originals = {path.name: path.read_bytes() for path in source.iterdir()}
    (audit / "images.jsonl").write_text("\n".join(json.dumps(asdict(row)) for row in rows))
    (audit / "exact_duplicates.jsonl").write_text(json.dumps({
        "source_files": [b.source_file, a.source_file],
    }))
    (audit / "near_duplicate_candidates.csv").write_text("source_file_a,source_file_b\nother.jpg,separate.jpg\n")
    outputs = [tmp_path / name for name in ("first", "repeat")]
    for output in outputs:
        output.mkdir()
    assert build_review(tmp_path, audit, outputs[0], {}) == build_review(tmp_path, audit, outputs[1], {})
    for item in outputs[0].iterdir():
        assert item.read_bytes() == (outputs[1] / item.name).read_bytes()
    with (outputs[0] / "T003_LABEL_REVIEW.csv").open(newline="") as stream:
        entries = list(csv.DictReader(stream))
    assert [entry["priority"] for entry in entries] == ["1", "1", "2"]
    assert all(not entry["reviewer_decision"] for entry in entries)
    assert {path.name: path.read_bytes() for path in source.iterdir()} == originals
