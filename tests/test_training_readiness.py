import csv
import json

import pytest

from agrivision.datasets.groundnut_decisions import MANIFEST_SHA
from agrivision.datasets.groundnut_split import FIELDS, record_id
from agrivision.utils.artifacts import sha256_file
from agrivision.training import readiness


SMALL_COUNTS = {
    partition: {name: 1 for name in readiness.CLASS_TO_INDEX}
    for partition in ("train", "val", "test")
}


def _review_payload():
    pairs = [
        {
            "pair_id": f"pair-{index}",
            "record_a": f"record-a-{index}",
            "record_b": f"record-b-{index}",
            "revised_partition_a": "train",
            "revised_partition_b": "val",
        }
        for index in range(12)
    ]
    decisions = [
        {
            "pair_id": row["pair_id"],
            "record_a": row["record_a"],
            "record_b": row["record_b"],
            "decision": "CONFIRMED_DISTINCT",
            "evidence": "Reviewed source provenance.",
            "notes": "",
            "reviewer": "test reviewer",
            "saved_at_utc": "2026-01-02T03:04:05.000Z",
        }
        for row in pairs
    ]
    return pairs, {"schema_version": 1, "scenario_manifest_sha256": MANIFEST_SHA,
                   "decisions": decisions}


def _fixture(tmp_path, monkeypatch):
    monkeypatch.setattr(readiness, "PARTITION_COUNTS", SMALL_COUNTS)
    pairs, payload = _review_payload()
    monkeypatch.setattr(readiness, "verify_inputs", lambda repository: (pairs, {}))

    def validate(payload_arg, pairs_arg):
        from agrivision.datasets.groundnut_decisions import validate_export

        return validate_export(payload_arg, pairs_arg)

    monkeypatch.setattr(
        "agrivision.training.readiness.validate_export",
        lambda value, unused_pairs: validate(value, pairs),
    )
    repository = tmp_path / "repo"
    (repository / "configs/datasets").mkdir(parents=True)
    (repository / "configs/datasets/registry.json").write_text("{}")
    monkeypatch.setattr(
        readiness,
        "load_registry",
        lambda unused_path: [{"crop_id": "groundnut", "archive_sha256": archive_hash}],
    )

    archive = tmp_path / "archive.zip"
    archive.write_bytes(b"synthetic archive")
    archive_hash = sha256_file(archive)
    review_export = tmp_path / "review.json"
    review_export.write_text(json.dumps(payload))

    bundle = tmp_path / "bundle"
    bundle.mkdir()
    rows = []
    train_val_root = tmp_path / "train-val"
    test_root = tmp_path / "test"
    for partition in ("train", "val", "test"):
        root = test_root if partition == "test" else train_val_root
        for label in readiness.CLASS_TO_INDEX:
            source = f"Groundnut_Leaf_dataset/train/{label}/{partition}.jpg"
            identifier = record_id(source)
            relative = f"{partition}/{label}/{identifier}.jpg"
            staged_relative = relative.split("/", 1)[1] if partition == "test" else relative
            image = root / staged_relative
            image.parent.mkdir(parents=True, exist_ok=True)
            image.write_bytes(f"{partition}:{label}".encode())
            digest = sha256_file(image)
            rows.append({
                "record_id": identifier,
                "source_file": source,
                "class_name": label,
                "publisher_split": "train",
                "sha256": digest,
                "candidate_family_id": f"family-{partition}-{label}",
                "partition": partition,
                "scenario_status": "ELIGIBLE",
                "output_path": relative,
            })

    manifest_path = bundle / "t004_partition_manifest.csv"
    with manifest_path.open("w", encoding="utf-8", newline="") as stream:
        writer = csv.DictWriter(stream, fieldnames=FIELDS, lineterminator="\n")
        writer.writeheader()
        writer.writerows(rows)
    policy_path = bundle / "t004_exclusion_policy.json"
    policy_path.write_text(json.dumps({"records": []}))
    manifest_hash = sha256_file(manifest_path)
    policy_hash = sha256_file(policy_path)
    proposal = {
        "scenario": "B",
        "scenario_manifest_sha256": manifest_hash,
        "class_to_index": readiness.CLASS_TO_INDEX,
        "partitions": {
            name: {"classes": counts} for name, counts in SMALL_COUNTS.items()
        },
    }
    proposal_path = bundle / "t004_partition_proposal.json"
    proposal_path.write_text(json.dumps(proposal))
    monkeypatch.setattr(
        readiness,
        "require_approval",
        lambda unused_bundle, unused_approval, explicit, unused_digest: (
            set() if explicit else (_ for _ in ()).throw(PermissionError("approval required"))
        ),
    )
    args = {
        "repository": repository,
        "review_export": review_export,
        "bundle": bundle,
        "approval": tmp_path / "approval.json",
        "approval_sha256": "a" * 64,
        "materialization_authorized": True,
        "dataset_root": train_val_root,
        "test_root": test_root,
        "archive": archive,
        "archive_sha256": archive_hash,
        "manifest_sha256": manifest_hash,
        "policy_sha256": policy_hash,
    }
    return args, payload


def test_training_readiness_requires_review_approval_and_separate_test(tmp_path, monkeypatch):
    args, _ = _fixture(tmp_path, monkeypatch)

    result = readiness.validate_training_readiness(**args)

    assert result["review_validation"]["missing_review"] == 0
    assert result["counts"] == SMALL_COUNTS
    assert result["test_partition_excluded"] is True
    assert result["review_export_sha256"] == sha256_file(args["review_export"])


def test_training_readiness_refuses_incomplete_review(tmp_path, monkeypatch):
    args, payload = _fixture(tmp_path, monkeypatch)
    payload["decisions"][0]["saved_at_utc"] = ""
    payload["decisions"][0]["decision"] = "UNRESOLVED"
    payload["decisions"][0]["evidence"] = ""
    payload["decisions"][0]["reviewer"] = ""
    args["review_export"].write_text(json.dumps(payload))

    with pytest.raises(PermissionError, match="T004-D review"):
        readiness.validate_training_readiness(**args)


def test_training_readiness_refuses_missing_review_export(tmp_path, monkeypatch):
    args, _ = _fixture(tmp_path, monkeypatch)
    args["review_export"] = tmp_path / "missing-review.json"

    with pytest.raises(FileNotFoundError, match="T004-D exported review JSON"):
        readiness.validate_training_readiness(**args)


def test_training_readiness_refuses_test_data_inside_training_root(tmp_path, monkeypatch):
    args, _ = _fixture(tmp_path, monkeypatch)
    args["test_root"] = args["dataset_root"] / "test"
    args["test_root"].mkdir()

    with pytest.raises(ValueError, match="outside the train/validation root"):
        readiness.validate_training_readiness(**args)


def test_training_readiness_refuses_changed_test_image(tmp_path, monkeypatch):
    args, _ = _fixture(tmp_path, monkeypatch)
    image = next(args["test_root"].rglob("*.jpg"))
    image.write_bytes(b"changed")

    with pytest.raises(ValueError, match="Test image checksum mismatch"):
        readiness.validate_training_readiness(**args)


def test_training_readiness_requires_explicit_materialization_authorization(tmp_path, monkeypatch):
    args, _ = _fixture(tmp_path, monkeypatch)
    args["materialization_authorized"] = False

    with pytest.raises(PermissionError, match="approval required"):
        readiness.validate_training_readiness(**args)
