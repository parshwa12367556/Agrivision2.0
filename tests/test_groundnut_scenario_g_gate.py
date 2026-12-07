import csv
import json
from collections import Counter
from pathlib import Path

import pytest

from agrivision.datasets import groundnut_scenario_g_gate as gate
from agrivision.datasets.groundnut_review import record_id
from agrivision.training.readiness import validate_training_authorization
from agrivision.utils.artifacts import sha256_file


ROOT = Path(__file__).resolve().parents[1]
DATE = "2026-01-02T03:04:05Z"


def _reviewers():
    return {
        "dataset_owner": {
            "name": "Synthetic Owner",
            "organization": "Test Fixture",
            "role": "dataset_owner",
            "decision_date_utc": DATE,
            "signature": "synthetic-owner-signature",
        },
        "independent_reviewer": {
            "name": "Synthetic Reviewer",
            "organization": "Test Fixture",
            "role": "independent_reviewer",
            "decision_date_utc": DATE,
            "signature": "synthetic-reviewer-signature",
        },
    }


def _approval_context(tmp_path):
    inventory = tmp_path / "inventory.csv"
    fields = (
        "inventory_id", "candidate_id", "record_a", "record_b", "source_a", "source_b",
    )
    rows = [
        {
            "inventory_id": f"pair-{index}",
            "candidate_id": f"candidate-{index}",
            "record_a": f"record-a-{index}",
            "record_b": f"record-b-{index}",
            "source_a": f"Groundnut_Leaf_dataset/test/class-{index}/a.jpg",
            "source_b": f"Groundnut_Leaf_dataset/test/class-{index}/b.jpg",
        }
        for index in range(25)
    ]
    with inventory.open("w", encoding="utf-8", newline="") as stream:
        writer = csv.DictWriter(stream, fieldnames=fields, lineterminator="\n")
        writer.writeheader()
        writer.writerows(rows)
    holds = tmp_path / "holds.json"
    hold_ids = [f"hold-{index}" for index in range(18)]
    holds.write_text(json.dumps({
        "approved_holds": [{"record_id": identifier} for identifier in hold_ids],
    }))
    artifact_hashes = {
        "manifest": "a" * 64,
        "proposal": "b" * 64,
        "policy": "c" * 64,
        "holds": sha256_file(holds),
        "verification_summary": "d" * 64,
        "near_audit": "e" * 64,
        "exact_audit": "f" * 64,
        "pair_inventory": sha256_file(inventory),
        "archive": "1" * 64,
    }
    context = {
        "workspace": tmp_path,
        "descriptor_sha256": "2" * 64,
        "artifact_sha256": artifact_hashes,
        "paths": {"pair_inventory": inventory, "holds": holds},
        "review_record_path": tmp_path / "pair-review.json",
    }
    review = {
        "schema_version": gate.REVIEW_SCHEMA_VERSION,
        "document_type": "SCENARIO_G_25_PAIR_REVIEW",
        "status": "REVIEWED",
        "scenario": "G",
        "exported_at_utc": DATE,
        "manifest_sha256": artifact_hashes["manifest"],
        "pair_inventory_sha256": artifact_hashes["pair_inventory"],
        "reviewers": _reviewers(),
        "unresolved_risk_disposition": {
            "decision": "ACCEPTED",
            "rationale": "Synthetic fixture only.",
            "evidence_references": ["Synthetic fixture only."],
        },
        "pairs": [
            {
                "inventory_id": row["inventory_id"],
                "candidate_id": row["candidate_id"],
                "record_a": row["record_a"],
                "record_b": row["record_b"],
                "decision": "UNRESOLVED",
                "observations": "Synthetic fixture observation.",
                "evidence": "Synthetic fixture reason for unresolved status.",
                "evidence_references": [row["source_a"]],
                "reviewer": "Synthetic Owner",
                "saved_at_utc": DATE,
                "unknown_provenance_acknowledged": {
                    "source_image_ancestry": True,
                    "capture_identity": True,
                    "specimen_identity": True,
                    "augmentation_lineage": True,
                },
            }
            for row in rows
        ],
    }
    context["review_record_path"].write_text(json.dumps(review))
    return context, review, hold_ids


def _authorization(context, hold_ids):
    context["pair_review_sha256"] = sha256_file(context["review_record_path"])
    hashes = {
        **context["artifact_sha256"],
        "bundle_descriptor": context["descriptor_sha256"],
        "pair_review_record": context["pair_review_sha256"],
    }
    return {
        "schema_version": gate.SCHEMA_VERSION,
        "document_type": "SCENARIO_G_MATERIALIZATION_APPROVAL",
        "status": "APPROVED_FOR_MATERIALIZATION",
        "scenario": "G",
        "manifest_sha256": context["artifact_sha256"]["manifest"],
        "artifact_sha256": hashes,
        "reviewers": _reviewers(),
        "selection_decision": {
            "decision": "APPROVED",
            "decision_date_utc": DATE,
            "rationale": "Synthetic fixture only.",
        },
        "materialization_decision": {
            "decision": "APPROVED",
            "decision_date_utc": DATE,
            "rationale": "Synthetic fixture only.",
        },
        "training_decision": {"decision": "NOT_AUTHORIZED"},
        "unresolved_risk_disposition": {
            "decision": "ACCEPTED",
            "decision_date_utc": DATE,
            "rationale": "Synthetic fixture only.",
        },
        "hold_disposition": {
            "decision": "REAFFIRMED_FOR_G",
            "decision_date_utc": DATE,
            "rationale": "Synthetic fixture only.",
            "record_ids": sorted(hold_ids),
        },
    }


def test_current_g_bundle_verifies_all_source_records_and_candidate_audits():
    context = gate.validate_scenario_g_bundle(ROOT)

    assert len(context["rows"]) == gate.SOURCE_RECORDS == 10361
    assert sum(bool(row["partition"]) for row in context["rows"]) == 10343
    assert len(context["held_ids"]) == 18
    assert context["summary"]["near_candidates"]["total"] == 1715
    assert context["artifact_sha256"]["manifest"] == gate.PINNED_MANIFEST_SHA256


def test_g_approval_requires_all_signatures_hashes_and_hold_decisions(tmp_path):
    context, _, hold_ids = _approval_context(tmp_path)
    approval = _authorization(context, hold_ids)
    path = tmp_path / "approval.json"
    path.write_text(json.dumps(approval))
    digest = sha256_file(path)

    assert gate.validate_g_approval(context, path, digest)["sha256"] == digest

    approval["reviewers"]["independent_reviewer"]["signature"] = ""
    path.write_text(json.dumps(approval))
    with pytest.raises(PermissionError, match="requires signature"):
        gate.validate_g_approval(context, path, sha256_file(path))


def test_g_approval_rejects_missing_hashes_wrong_scenario_and_holds(tmp_path):
    context, _, hold_ids = _approval_context(tmp_path)
    path = tmp_path / "approval.json"
    approval = _authorization(context, hold_ids)
    path.write_text(json.dumps(approval))

    with pytest.raises(PermissionError, match="external approval-file SHA-256"):
        gate.validate_g_approval(context, path, None)

    approval["scenario"] = "C"
    path.write_text(json.dumps(approval))
    with pytest.raises(PermissionError, match="schema, status, or manifest"):
        gate.validate_g_approval(context, path, sha256_file(path))

    approval = _authorization(context, hold_ids)
    approval["hold_disposition"]["record_ids"].pop()
    path.write_text(json.dumps(approval))
    with pytest.raises(PermissionError, match="18 B-scoped holds"):
        gate.validate_g_approval(context, path, sha256_file(path))


def test_g_pair_review_requires_exact_25_inventory_and_explicit_risk(tmp_path):
    context, review, _ = _approval_context(tmp_path)
    assert gate.validate_g_pair_review(context)["sha256"] == sha256_file(
        context["review_record_path"]
    )

    review["pairs"].pop()
    context["review_record_path"].write_text(json.dumps(review))
    with pytest.raises(ValueError, match="exactly the 25"):
        gate.validate_g_pair_review(context)


@pytest.mark.parametrize(
    ("mutation", "error"),
    [
        ("duplicate_id", "do not exactly match"),
        ("unknown_id", "do not exactly match"),
        ("endpoint", "endpoints differ"),
        ("decision", "Invalid human pair decision"),
    ],
)
def test_g_pair_review_rejects_tampered_pair_identity_or_decision(
    tmp_path, mutation, error
):
    context, review, _ = _approval_context(tmp_path)
    if mutation == "duplicate_id":
        review["pairs"][1]["inventory_id"] = review["pairs"][0]["inventory_id"]
    elif mutation == "unknown_id":
        review["pairs"][0]["inventory_id"] = "unknown-pair"
    elif mutation == "endpoint":
        review["pairs"][0]["record_a"] = "different-record"
    else:
        review["pairs"][0]["decision"] = "AUTO_CONFIRMED"
    context["review_record_path"].write_text(json.dumps(review))

    with pytest.raises(ValueError, match=error):
        gate.validate_g_pair_review(context)


@pytest.mark.parametrize(
    ("field", "value", "error"),
    [
        ("observations", "", "requires observations"),
        ("evidence_references", ["unverified-provenance-claim"], "actual source image"),
        ("reviewer", "Unknown Person", "unknown reviewer"),
        ("saved_at_utc", "not-a-time", "UTC"),
        (
            "unknown_provenance_acknowledged",
            {
                "source_image_ancestry": True,
                "capture_identity": True,
                "specimen_identity": False,
                "augmentation_lineage": True,
            },
            "UNKNOWN provenance acknowledgements",
        ),
    ],
)
def test_g_review_rejects_missing_pair_evidence_or_acknowledgements(
    tmp_path, field, value, error
):
    context, review, _ = _approval_context(tmp_path)
    review["pairs"][0][field] = value
    context["review_record_path"].write_text(json.dumps(review))

    with pytest.raises((ValueError, PermissionError), match=error):
        gate.validate_g_pair_review(context)


def test_component_and_exact_hash_groups_cannot_cross_partitions():
    rows = [
        {
            "partition": "train",
            "scenario_g_component_id": "component-a",
            "sha256": "a" * 64,
        },
        {
            "partition": "val",
            "scenario_g_component_id": "component-a",
            "sha256": "b" * 64,
        },
    ]
    with pytest.raises(ValueError, match="component crosses"):
        gate.validate_component_integrity(rows)

    rows[1]["scenario_g_component_id"] = "component-b"
    rows[1]["sha256"] = "a" * 64
    with pytest.raises(ValueError, match="exact SHA-256"):
        gate.validate_component_integrity(rows)


def test_scenario_g_rejects_class_count_deviation():
    counts = {
        split: Counter(values)
        for split, values in gate.PARTITION_COUNTS.items()
    }
    counts["test"]["rust_1"] -= 1
    counts["test"]["early_leaf_spot_1"] += 1

    with pytest.raises(ValueError, match="class counts"):
        gate.validate_partition_counts(counts)


def test_tampered_g_source_image_fails_before_materialization(tmp_path):
    source = "Groundnut_Leaf_dataset/train/healthy_leaf_1/sample.jpg"
    source_path = tmp_path / source
    source_path.parent.mkdir(parents=True)
    source_path.write_bytes(b"tampered")
    row = {
        "record_id": record_id(source),
        "source_file": source,
        "class_name": "healthy_leaf_1",
        "publisher_split": "train",
        "sha256": "a" * 64,
    }
    metadata = {
        source: {
            "class_name": row["class_name"],
            "publisher_split": row["publisher_split"],
            "sha256": row["sha256"],
        }
    }

    with pytest.raises(ValueError, match="raw source hash"):
        gate._validate_source_record(tmp_path, metadata, row)


def test_materialization_authorization_failure_does_not_create_output(tmp_path, monkeypatch):
    output_root = tmp_path / "not-created" / "scenario-g"
    context = {
        "workspace": tmp_path,
        "output_root": output_root,
        "source_root": tmp_path / "raw",
        "rows": [],
    }
    monkeypatch.setattr(gate, "validate_scenario_g_bundle", lambda *args: context)

    def reject(*args, **kwargs):
        raise PermissionError("missing authorization")

    monkeypatch.setattr(gate, "validate_g_approval", reject)
    with pytest.raises(PermissionError, match="missing authorization"):
        gate.materialize_scenario_g(
            tmp_path, tmp_path / "approval.json", "0" * 64, explicit=True
        )
    assert not output_root.exists()
    assert not output_root.parent.exists()


def test_g_materialization_readiness_keeps_internal_test_separate(tmp_path, monkeypatch):
    class_to_index = gate.CLASS_TO_INDEX
    counts = {
        split: {label: 1 for label in class_to_index}
        for split in ("train", "val", "test")
    }
    monkeypatch.setattr(gate, "PARTITION_COUNTS", counts)
    monkeypatch.setattr(gate, "SOURCE_RECORDS", 19)
    monkeypatch.setattr(gate, "ASSIGNED_RECORDS", 18)
    monkeypatch.setattr(gate, "HELD_RECORDS", 1)

    source_root = tmp_path / "raw"
    output_root = tmp_path / "output" / "scenario-g"
    archive = tmp_path / "source.zip"
    archive.write_bytes(b"fixture archive")
    rows = []
    for split in ("train", "val", "test"):
        for label in class_to_index:
            source = f"Groundnut_Leaf_dataset/{split}/{label}/source.jpg"
            source_path = source_root / source
            source_path.parent.mkdir(parents=True, exist_ok=True)
            source_path.write_bytes(f"{split}-{label}".encode())
            identifier = record_id(source)
            output_path = f"{split}/{label}/{identifier}.jpg"
            rows.append({
                "record_id": identifier,
                "source_file": source,
                "class_name": label,
                "scenario_g_component_id": identifier,
                "partition": split,
                "output_path": output_path,
                "sha256": sha256_file(source_path),
            })
    held_source = "Groundnut_Leaf_dataset/train/held/sample.jpg"
    held_path = source_root / held_source
    held_path.parent.mkdir(parents=True)
    held_path.write_bytes(b"held")
    rows.append({
        "record_id": "held-record",
        "source_file": held_source,
        "class_name": "healthy_leaf_1",
        "scenario_g_component_id": "held-record",
        "partition": "",
        "output_path": "",
        "sha256": sha256_file(held_path),
    })
    holds = tmp_path / "holds.json"
    holds.write_text(json.dumps({
        "approved_holds": [{"record_id": "held-record", "source_file": held_source}],
    }))
    context = {
        "workspace": tmp_path,
        "output_root": output_root,
        "source_root": source_root,
        "rows": rows,
        "paths": {
            "holds": holds,
            "archive": archive,
            "manifest": tmp_path / "manifest.csv",
        },
        "artifact_sha256": {
            "manifest": "a" * 64,
            "policy": "b" * 64,
            "archive": sha256_file(archive),
        },
        "pair_review_sha256": "c" * 64,
    }
    monkeypatch.setattr(gate, "validate_scenario_g_bundle", lambda *args: context)
    monkeypatch.setattr(
        gate, "validate_g_approval", lambda *args: {"sha256": "d" * 64}
    )

    result = gate.materialize_scenario_g(
        tmp_path, tmp_path / "approval.json", "e" * 64, explicit=True
    )
    train_val_root = Path(result["train_val_root"])
    test_root = Path(result["independent_test_root"])
    assert train_val_root.parent == test_root.parent
    assert train_val_root != test_root
    assert not (train_val_root / "test").exists()
    readiness = gate.validate_scenario_g_readiness(
        tmp_path,
        tmp_path / "approval.json",
        "e" * 64,
        materialization_authorized=True,
        dataset_root=train_val_root,
        test_root=test_root,
    )
    assert readiness["test_partition_excluded"] is True
    assert readiness["counts"] == counts


def test_scenario_g_training_authorization_is_separate_and_output_bound(tmp_path):
    train_root = tmp_path / "train-val"
    test_root = tmp_path / "test"
    train_image = train_root / "train" / "healthy_leaf_1" / "a.jpg"
    test_image = test_root / "healthy_leaf_1" / "b.jpg"
    train_image.parent.mkdir(parents=True)
    test_image.parent.mkdir(parents=True)
    train_image.write_bytes(b"train")
    test_image.write_bytes(b"test")
    readiness = {
        "scenario": "G",
        "manifest_sha256": "a" * 64,
        "archive_sha256": "b" * 64,
        "materialization_approval_sha256": "c" * 64,
        "train_val_output_sha256": gate._tree_sha256(train_root),
        "independent_test_output_sha256": gate._tree_sha256(test_root),
        "train_val_root": str(train_root),
        "independent_test_root": str(test_root),
    }
    approval = {
        "schema_version": 1,
        "document_type": "GROUNDNUT_TRAINING_AUTHORIZATION",
        "status": "APPROVED_FOR_TRAINING",
        "decision": "APPROVED",
        "scenario": "G",
        "manifest_sha256": readiness["manifest_sha256"],
        "archive_sha256": readiness["archive_sha256"],
        "materialization_approval_sha256": readiness["materialization_approval_sha256"],
        "train_val_output_sha256": readiness["train_val_output_sha256"],
        "independent_test_output_sha256": readiness["independent_test_output_sha256"],
        "decision_date_utc": DATE,
        "rationale": "Synthetic fixture only.",
        "reviewers": _reviewers(),
    }
    path = tmp_path / "training-approval.json"
    path.write_text(json.dumps(approval))
    digest = sha256_file(path)

    assert validate_training_authorization(
        approval=path,
        approval_sha256=digest,
        readiness=readiness,
        explicitly_authorized=True,
    )["scenario"] == "G"

    test_image.write_bytes(b"tampered")
    with pytest.raises(PermissionError, match="changed after readiness"):
        validate_training_authorization(
            approval=path,
            approval_sha256=digest,
            readiness=readiness,
            explicitly_authorized=True,
        )

    nested_test = train_root / "test"
    nested_test.mkdir()
    (nested_test / "image.jpg").write_bytes(b"test")
    readiness["independent_test_root"] = str(nested_test)
    readiness["independent_test_output_sha256"] = gate._tree_sha256(nested_test)
    approval["independent_test_output_sha256"] = readiness[
        "independent_test_output_sha256"
    ]
    path.write_text(json.dumps(approval))
    with pytest.raises(PermissionError, match="changed after readiness"):
        validate_training_authorization(
            approval=path,
            approval_sha256=sha256_file(path),
            readiness=readiness,
            explicitly_authorized=True,
        )


@pytest.mark.parametrize("value", ["../outside", "C:\\outside", "/outside"])
def test_g_bundle_paths_reject_traversal(tmp_path, value):
    with pytest.raises(ValueError):
        gate._workspace_path(tmp_path, value)
