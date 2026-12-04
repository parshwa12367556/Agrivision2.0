import json

import pytest

from agrivision.datasets.groundnut_preflight import compare_manifests, remaining_review
from agrivision.datasets.groundnut_split import (
    FILES,
    LABELS,
    MANIFEST,
    POLICY,
    PROPOSAL,
    SOURCE,
    FIELDS,
    grouped,
    materialization_plan,
    materialize,
    partition_rows,
    record_id,
    require_approval,
    sha256_file,
    write_csv,
    write_json,
)
from agrivision.datasets.quality import SourceImage


def sample(tmp_path):
    images = {}
    for index in range(14):
        name = f"Groundnut_Leaf_dataset/train/{LABELS[0]}/image{index}.jpg"
        path = tmp_path / SOURCE / name
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_bytes(f"synthetic-{index}".encode())
        images[record_id(name)] = SourceImage(name, LABELS[0], "train", sha256_file(path),
                                              path.stat().st_size, 1, 1, "JPEG", "0" * 16, None)
    ids = list(images)
    return images, ids


def fixture_bundle(tmp_path):
    images, ids = sample(tmp_path)
    assignments = {identifier: ("train" if index == 0 else "val")
                   for index, identifier in enumerate(ids[:-1])}
    rows = list(partition_rows(images, grouped(images, []), assignments))
    counts, _ = materialization_plan(rows, {ids[-1]})
    bundle = tmp_path / "bundle"
    bundle.mkdir()
    for name in FILES:
        if name != MANIFEST:
            (bundle / name).touch()
    write_csv(bundle / MANIFEST, FIELDS, rows)
    write_json(bundle / POLICY, {"records": [{"record_id": ids[-1], "decision_state": "PENDING_REVIEW"}]})
    write_json(bundle / PROPOSAL, {
        "scenario": "B", "scenario_manifest_sha256": sha256_file(bundle / MANIFEST),
        "status": "PROVISIONAL_UNAPPROVED",
        "partitions": {split: {"classes": count} for split, count in counts.items()},
        "artifact_sha256": {name: sha256_file(bundle / name) for name in FILES if name != PROPOSAL},
    })
    approval_path = tmp_path / "fixture-approval.json"
    fake = {
        "scenario": "B", "reviewer": "synthetic test fixture", "materialization": "APPROVED",
        "proposal_sha256": sha256_file(bundle / PROPOSAL),
        "policy_sha256": sha256_file(bundle / POLICY),
        "manifest_sha256": sha256_file(bundle / MANIFEST),
        "record_decisions": {ids[-1]: "APPROVED_EXCLUSION"},
    }
    return rows, images, ids[-1], bundle, approval_path, fake


def test_approval_requires_explicit_selection_and_external_document_hash(tmp_path):
    _, _, held, bundle, approval, fake = fixture_bundle(tmp_path)
    with pytest.raises(PermissionError, match="separate approval"):
        materialize(tmp_path, bundle)
    approval.write_text(json.dumps(fake))
    with pytest.raises(PermissionError, match="separately supplied"):
        require_approval(bundle, approval, True)
    digest = sha256_file(approval)
    assert require_approval(bundle, approval, True, digest) == {held}
    approval.write_text(json.dumps({**fake, "scenario": "A"}))
    with pytest.raises(PermissionError, match="document SHA-256"):
        require_approval(bundle, approval, True, digest)
    with pytest.raises(PermissionError, match="select Scenario B"):
        require_approval(bundle, approval, True, sha256_file(approval))
    approval.write_text(json.dumps({**fake, "materialization": "RECOMMENDED"}))
    with pytest.raises(PermissionError, match="explicit approval"):
        require_approval(bundle, approval, True, sha256_file(approval))


def test_synthetic_copy_verification_resume_and_partial_collision(tmp_path):
    rows, images, held, bundle, approval, fake = fixture_bundle(tmp_path)
    approval.write_text(json.dumps(fake))
    digest = sha256_file(approval)
    assert materialize(tmp_path, bundle, approval, True, digest) == 13
    assert materialize(tmp_path, bundle, approval, True, digest) == 13
    root = tmp_path / "data/processed/classification/groundnut"
    _, planned = materialization_plan(rows, {held})
    assert {path.relative_to(root).as_posix() for path in root.rglob("*.jpg")} == {
        row["output_path"] for row in planned
    }
    target = root / planned[0]["output_path"]
    target.write_bytes(b"interrupted copy")
    with pytest.raises(FileExistsError, match="checksum mismatch"):
        materialize(tmp_path, bundle, approval, True, digest)
    for image in images.values():
        assert sha256_file(tmp_path / SOURCE / image.source_file) == image.sha256


def test_planning_is_deterministic_and_rejects_changed_ids_and_split_duplicates(tmp_path):
    rows, images, held, _, _, _ = fixture_bundle(tmp_path)
    assert materialization_plan(rows, {held}) == materialization_plan(list(reversed(rows)), {held})
    compare_manifests(rows, list(reversed(rows)))
    with pytest.raises(ValueError, match="Duplicate"):
        compare_manifests(rows, [*rows[:-1], rows[0]])
    with pytest.raises(ValueError, match="holds"):
        materialization_plan(rows, set())
    with pytest.raises(ValueError, match="count or class"):
        materialization_plan(rows, {held}, {})
    first = next(row for row in rows if row["partition"] == "train")
    other = next(row for row in rows if row["partition"] == "val")
    duplicate = {**other, "sha256": images[first["record_id"]].sha256}
    with pytest.raises(ValueError, match="crosses partitions"):
        materialization_plan([duplicate if row is other else row for row in rows], {held})


def test_all_twelve_crossings_are_kept_with_unresolved_and_blank_reviews(tmp_path):
    images, ids = sample(tmp_path)
    assignments = {ids[0]: "train", **dict.fromkeys(ids[1:13], "val"), ids[13]: ""}
    pairs = [{"record_a": ids[0], "record_b": identifier, "partition_a": "train",
              "partition_b": assignments[identifier], "cross_label": "0",
              "status": "CROSS_SPLIT"} for identifier in ids[1:]]
    evidence = {(ids[0], identifier): (3, 5, "NO_SHARED_PATTERN", False) for identifier in ids[1:]}
    rows, counts = remaining_review(pairs, images, evidence, assignments)
    assert counts == {"CROSS_SPLIT": 12, "HYPOTHETICAL_HOLD_ENDPOINT": 1}
    assert {row["record_b"] for row in rows} == set(ids[1:13])
    assert all(row["relationship_status"] == "UNRESOLVED" and not row["human_decision"] for row in rows)
