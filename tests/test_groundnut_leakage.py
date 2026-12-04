import hashlib

import pytest
from PIL import Image

from agrivision.datasets.groundnut_leakage import (
    build,
    characterize,
    load_inputs,
    review_rows,
    revise,
    risk_status,
    validate_decision,
    verify_hashes,
)
from agrivision.datasets.groundnut_split import LABELS, SOURCE, grouped, partition_rows, record_id, validate_rows
from agrivision.datasets.quality import SourceImage


def item(index, label=LABELS[0], digest=None):
    return SourceImage(f"Groundnut_Leaf_dataset/train/{label}/dr_0_{index}.jpg",
                       label, "train", digest or f"{index:064x}", 1, 16, 16, "JPEG",
                       f"{index:016x}", None)


def sample(images=None):
    images = images or [item(i) for i in range(1, 6)]
    by_id = {record_id(image.source_file): image for image in images}
    a, b, copy, neutral, held = by_id
    families = grouped(by_id, [])
    positions = {a: "train", b: "val", copy: "train", neutral: "val"}
    rows = list(partition_rows(by_id, families, positions))
    pair = {"record_a": a, "record_b": b, "partition_a": "train", "partition_b": "val",
            "status": "CROSS_SPLIT", "hamming_distance": "2", "cross_label": "0"}
    evidence = {(a, b): (2, 2, "SHARED_PATTERN_PREFIX", True)}
    return rows, by_id, [pair], evidence, held


def test_candidate_classification_and_decision_schema():
    a, b = item(1), item(2)
    assert characterize({"hamming_distance": "2", "cross_label": "0"}, a, b) == (
        2, 2, "SHARED_PATTERN_PREFIX", True
    )
    assert characterize({"hamming_distance": "2", "cross_label": "1"}, a, b)[0] == 1
    with pytest.raises(ValueError, match="Inconsistent"):
        characterize({"hamming_distance": "0", "cross_label": "0"}, a, b)
    for decision in ("", "CONFIRMED_EQUIVALENT", "CONFIRMED_DISTINCT", "UNRESOLVED"):
        validate_decision(decision)
    with pytest.raises(ValueError, match="Invalid"):
        validate_decision("APPROVED")


def test_deterministic_group_swaps_preserve_distribution():
    rows, images, pairs, evidence, _ = sample([item(1), item(2), item(3, digest=f"{1:064x}"),
                                              item(4), item(5)])
    changed, swaps = revise(rows, pairs, evidence)
    assert (changed, swaps) == revise(rows, pairs, evidence)
    assert validate_rows(changed)[0] == validate_rows(rows)[0]
    positions = {row["record_id"]: row["partition"] for row in changed}
    by_digest = {}
    for identifier, image in images.items():
        assert by_digest.setdefault(image.sha256, positions[identifier]) == positions[identifier]
    assert len(changed) == len(positions)


def test_ranking_and_risk_status():
    rows, images, pairs, evidence, held = sample()
    changed, swaps = revise(rows, pairs, evidence)
    assert swaps > 0
    positions = {row["record_id"]: row["partition"] for row in changed}
    review = review_rows(pairs, images, evidence, positions)[0]
    assert review["priority"] == 2 and review["human_decision"] == ""
    assert review["status_a_original"] == "CROSS_SPLIT"
    assert review["status_b_revised"] == "SAME_SPLIT"
    assert risk_status(positions[held], "val") == "HYPOTHETICAL_HOLD_ENDPOINT"
    modified = {**pairs[0], "record_b": held, "partition_b": "",
                "status": "HYPOTHETICAL_HOLD_ENDPOINT"}
    mixed = {**evidence, (modified["record_a"], held): (3, 4, "NO_SHARED_PATTERN", False)}
    assert review_rows(pairs + [modified], images, mixed, positions) == review_rows(
        [modified] + pairs, images, mixed, positions
    )


def test_proposal_integrity_rejects_missing_or_changed_input(tmp_path):
    with pytest.raises(FileNotFoundError):
        load_inputs(tmp_path)
    item = tmp_path / "proposal.json"
    item.write_bytes(b"original")
    digest = hashlib.sha256(b"original").hexdigest()
    verify_hashes(tmp_path, {"proposal.json": digest})
    item.write_bytes(b"changed")
    with pytest.raises(ValueError, match="Input SHA-256 mismatch"):
        verify_hashes(tmp_path, {"proposal.json": digest})


def test_repeated_artifact_generation_preserves_source(tmp_path):
    images = []
    original = {}
    for i in range(1, 6):
        row = item(i)
        path = tmp_path / SOURCE / row.source_file
        path.parent.mkdir(parents=True, exist_ok=True)
        color = 1 if i == 5 else i
        Image.new("RGB", (16, 16), (color, 0, 0)).save(path, quality=100)
        original[path] = path.read_bytes()
        images.append(item(i, digest=hashlib.sha256(original[path]).hexdigest()))
    # The held fixture and retained reference must be byte-identical.
    assert images[0].sha256 == images[-1].sha256
    rows, by_id, pairs, evidence, held = sample(images)
    evidence_ref = f"exact_duplicates.jsonl#sha256={by_id[held].sha256}"
    holds = [{"record_id": held, "reason": "confirmed_byte_duplicate", "evidence_references": [evidence_ref]}]
    a, b = tmp_path / "first", tmp_path / "second"
    assert build(tmp_path, a, (rows, by_id, holds, pairs, evidence)) == build(
        tmp_path, b, (rows, by_id, holds, pairs, evidence)
    )
    assert {path.name: path.read_bytes() for path in a.iterdir()} == {
        path.name: path.read_bytes() for path in b.iterdir()
    }
    assert all(path.read_bytes() == content for path, content in original.items())
