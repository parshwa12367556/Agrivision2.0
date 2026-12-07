import json

import pytest

from agrivision.datasets.groundnut_split import (
    FILES,
    LABELS,
    MANIFEST,
    POLICY,
    PROPOSAL,
    RATIOS,
    allocate,
    copy_verified,
    grouped,
    partition_rows,
    record_id,
    require_approval,
    sha256_file,
    unresolved_rows,
    validate_rows,
    write_json,
)
from agrivision.datasets.quality import SourceImage


def sample():
    images = {}
    for label in LABELS:
        for index in range(20):
            source = f"Groundnut_Leaf_dataset/train/{label}/{index}.jpg"
            identifier = record_id(source)
            images[identifier] = SourceImage(source, label, "train", identifier[-64:], 1,
                                             1, 1, "JPEG", "0" * 16, None)
    return images


def test_allocation_is_stable_stratified_and_groups_reviewed_links():
    images = sample()
    a, b = list(images)[:2]
    links = [{"kind": "REVIEWED_TRANSFORMATION", "record_a": a, "record_b": b,
              "reviewer": "synthetic", "evidence": "fixture evidence"}]
    families = grouped(images, links)
    assigned, counts = allocate(images, families, set())
    assert assigned == allocate(dict(reversed(list(images.items()))), families, set())[0]
    assert assigned[a] == assigned[b]
    assert len(assigned) == len(images)
    assert all(set(count) == set(LABELS) for count in counts.values())
    for split, ratio in RATIOS.items():
        assert all(abs(count - 20 * ratio) <= 1 for count in counts[split].values())
    rows = list(partition_rows(images, families, assigned))
    assert validate_rows(rows)[0] == counts
    with pytest.raises(ValueError, match="overlapping"):
        validate_rows(rows + rows[:1])
    altered = dict(assigned)
    altered[b] = next(split for split in RATIOS if split != altered[a])
    with pytest.raises(ValueError, match="crosses partitions"):
        validate_rows(list(partition_rows(images, families, altered)))


def test_unresolved_cross_split_does_not_merge_or_remove_records():
    images = sample()
    a, b = list(images)[:2]
    families = grouped(images, ())
    candidate = {"source_file_a": images[a].source_file, "source_file_b": images[b].source_file,
                 "hamming_distance": "1", "cross_label": "0"}
    risk, = unresolved_rows([candidate], images, families, {a: "train", b: "val"})
    assert risk["status"] == "CROSS_SPLIT"
    assert families[a] != families[b]
    held, = unresolved_rows([candidate], images, families, {a: "train"})
    assert held["status"] == "HYPOTHETICAL_HOLD_ENDPOINT"


def test_materialization_approval_cannot_apply_pending_holds(tmp_path):
    for name in FILES:
        (tmp_path / name).touch()
    write_json(tmp_path / POLICY, {"records": [{"record_id": "a", "decision_state": "PENDING_REVIEW"}]})
    write_json(tmp_path / PROPOSAL, {
        "scenario": "B",
        "scenario_manifest_sha256": sha256_file(tmp_path / MANIFEST),
        "status": "PROVISIONAL_UNAPPROVED",
        "artifact_sha256": {name: sha256_file(tmp_path / name) for name in FILES if name != PROPOSAL},
    })
    approval = tmp_path / "approval.json"
    decision = {
        "scenario": "B",
        "manifest_sha256": sha256_file(tmp_path / MANIFEST),
        "reviewer": "fixture", "materialization": "APPROVED",
        "proposal_sha256": sha256_file(tmp_path / PROPOSAL),
        "policy_sha256": sha256_file(tmp_path / POLICY), "record_decisions": {"a": "PENDING_REVIEW"},
    }
    approval.write_text(json.dumps(decision))
    with pytest.raises(PermissionError, match="separate approval file"):
        require_approval(tmp_path, approval, False)
    with pytest.raises(PermissionError, match="All scenario holds"):
        require_approval(tmp_path, approval, True, sha256_file(approval))
    decision["record_decisions"]["a"] = "APPROVED_EXCLUSION"
    approval.write_text(json.dumps(decision))
    assert require_approval(tmp_path, approval, True, sha256_file(approval)) == {"a"}
    changed = next(name for name in FILES if name not in {PROPOSAL, POLICY, MANIFEST})
    (tmp_path / changed).write_text("changed")
    with pytest.raises(ValueError, match="checksums"):
        require_approval(tmp_path, approval, True, sha256_file(approval))


def test_scenario_b_approval_rejects_non_b_proposals(tmp_path):
    for name in FILES:
        (tmp_path / name).touch()
    write_json(tmp_path / POLICY, {"records": []})
    write_json(tmp_path / PROPOSAL, {
        "scenario": "C",
        "status": "PROVISIONAL_UNAPPROVED",
        "artifact_sha256": {
            name: sha256_file(tmp_path / name) for name in FILES if name != PROPOSAL
        },
    })
    approval = tmp_path / "approval.json"
    approval.write_text(json.dumps({"scenario": "C"}))

    with pytest.raises(PermissionError, match="Scenario B materializer accepts only"):
        require_approval(tmp_path, approval, True, sha256_file(approval))


def test_copy_is_idempotent_and_preserves_source(tmp_path):
    source = tmp_path / "source.jpg"
    target = tmp_path / "target" / "image.jpg"
    source.write_bytes(b"original")
    digest = sha256_file(source)
    with pytest.raises(FileNotFoundError):
        copy_verified(tmp_path / "missing.jpg", target, digest)
    assert not target.exists()
    copy_verified(source, target, digest)
    copy_verified(source, target, digest)
    assert target.read_bytes() == source.read_bytes() == b"original"
    target.write_bytes(b"collision")
    with pytest.raises(FileExistsError, match="collision"):
        copy_verified(source, target, digest)
    assert source.read_bytes() == b"original"
