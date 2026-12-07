"""Fail-closed readiness checks for the approved Groundnut training dataset."""

import hashlib
import json
import tempfile
from datetime import datetime, timedelta
from pathlib import Path

from agrivision.datasets.groundnut_decisions import validate_export, verify_inputs
from agrivision.datasets.groundnut_split import (
    MANIFEST,
    POLICY,
    PROPOSAL,
    json_from,
    materialization_plan,
    read_csv,
    require_approval,
)
from agrivision.datasets.registry import load_registry
from agrivision.datasets.verification import verify_dataset
from agrivision.utils.artifacts import safe_path, sha256_file

CLASS_TO_INDEX = {
    "early_leaf_spot_1": 0,
    "early_rust_1": 1,
    "healthy_leaf_1": 2,
    "late_leaf_spot_1": 3,
    "nutrition_deficiency_1": 4,
    "rust_1": 5,
}
PARTITION_COUNTS = {
    "train": {
        "early_leaf_spot_1": 1211,
        "early_rust_1": 1031,
        "healthy_leaf_1": 1304,
        "late_leaf_spot_1": 1328,
        "nutrition_deficiency_1": 1160,
        "rust_1": 1207,
    },
    "val": {
        "early_leaf_spot_1": 260,
        "early_rust_1": 221,
        "healthy_leaf_1": 279,
        "late_leaf_spot_1": 284,
        "nutrition_deficiency_1": 249,
        "rust_1": 258,
    },
    "test": {
        "early_leaf_spot_1": 260,
        "early_rust_1": 221,
        "healthy_leaf_1": 279,
        "late_leaf_spot_1": 284,
        "nutrition_deficiency_1": 248,
        "rust_1": 259,
    },
}


def _require_sha256(value, label):
    if (not isinstance(value, str) or len(value) != 64
            or any(character not in "0123456789abcdef" for character in value)):
        raise ValueError(f"{label} must be a lowercase SHA-256 digest")


def _verify_test_partition(root, rows):
    expected = {}
    for row in rows:
        relative = row["output_path"].split("/", 1)[1]
        if relative in expected:
            raise ValueError("Duplicate test partition path")
        expected[relative] = row["sha256"]
    actual = {
        path.relative_to(root).as_posix()
        for path in root.rglob("*")
        if path.is_file()
    }
    if actual != expected.keys():
        raise ValueError("The test partition does not match the approved manifest")
    directories = {
        path.relative_to(root).as_posix()
        for path in root.rglob("*")
        if path.is_dir()
    }
    if directories != set(CLASS_TO_INDEX):
        raise ValueError("Test class folders do not match the approved six-class mapping")
    for relative, digest in expected.items():
        path = safe_path(root, relative)
        if path.is_symlink() or sha256_file(path) != digest:
            raise ValueError(f"Test image checksum mismatch: {relative}")


def _reject_links(root):
    is_junction = getattr(Path, "is_junction", lambda path: False)
    if root.is_symlink() or is_junction(root):
        raise ValueError(f"Dataset roots cannot be links: {root}")
    if any(path.is_symlink() or is_junction(path) for path in root.rglob("*")):
        raise ValueError(f"Dataset trees cannot contain links: {root}")


def _tree_sha256(root):
    root = Path(root).resolve(strict=True)
    records = []
    for path in sorted(root.rglob("*")):
        if path.is_symlink():
            raise ValueError(f"Dataset output cannot contain symlinks: {path}")
        if not path.is_file():
            continue
        records.append({
            "path": path.relative_to(root).as_posix(),
            "sha256": sha256_file(path),
        })
    payload = json.dumps(records, sort_keys=True, separators=(",", ":")).encode("utf-8")
    return hashlib.sha256(payload).hexdigest()


def _validate_signed_reviewers(reviewers):
    required = ("dataset_owner", "independent_reviewer")
    if not isinstance(reviewers, dict) or set(reviewers) != set(required):
        raise PermissionError("Training authorization requires two independent reviewers")
    names = set()
    signatures = set()
    for role in required:
        record = reviewers[role]
        if not isinstance(record, dict):
            raise PermissionError(f"Training authorization is missing {role}")
        for field in ("name", "organization", "role", "signature"):
            value = record.get(field)
            if not isinstance(value, str) or not value.strip():
                raise PermissionError(f"Training {role} requires {field}")
        if record["role"] != role:
            raise PermissionError(f"Training reviewer role does not match {role}")
        date = record.get("decision_date_utc")
        if not isinstance(date, str) or not date.endswith("Z"):
            raise PermissionError(f"Training {role} requires a UTC signature date")
        try:
            parsed = datetime.fromisoformat(date[:-1] + "+00:00")
        except ValueError as error:
            raise PermissionError(f"Training {role} date is invalid") from error
        if parsed.utcoffset() != timedelta(0):
            raise PermissionError(f"Training {role} date must be UTC")
        names.add(record["name"].strip().casefold())
        signatures.add(record["signature"].strip())
    if len(names) != 2 or len(signatures) != 2:
        raise PermissionError("Training authorization requires distinct reviewer signatures")


def validate_training_authorization(
    *,
    approval,
    approval_sha256,
    readiness,
    explicitly_authorized,
):
    """Require a separately signed, hash-bound approval to start any training run."""
    if explicitly_authorized is not True or approval is None:
        raise PermissionError("Training requires a separate explicit authorization file")
    _require_sha256(approval_sha256, "Training approval SHA-256")
    approval = Path(approval)
    if approval.is_symlink() or not approval.is_file():
        raise FileNotFoundError("Training authorization file is missing or linked")
    if sha256_file(approval) != approval_sha256:
        raise PermissionError("Training authorization SHA-256 does not match")
    document = json.loads(approval.read_text(encoding="utf-8"))
    if not isinstance(document, dict) or (
        document.get("schema_version") != 1
        or document.get("document_type") != "GROUNDNUT_TRAINING_AUTHORIZATION"
        or document.get("status") != "APPROVED_FOR_TRAINING"
        or document.get("decision") != "APPROVED"
        or document.get("scenario") != readiness.get("scenario")
        or document.get("manifest_sha256") != readiness.get("manifest_sha256")
        or document.get("archive_sha256") != readiness.get("archive_sha256")
        or document.get("materialization_approval_sha256")
        != readiness.get("materialization_approval_sha256")
        or document.get("train_val_output_sha256")
        != readiness.get("train_val_output_sha256")
        or document.get("independent_test_output_sha256")
        != readiness.get("independent_test_output_sha256")
    ):
        raise PermissionError("Training authorization does not bind to the validated dataset")
    _validate_signed_reviewers(document.get("reviewers"))
    decision_date = document.get("decision_date_utc")
    if not isinstance(decision_date, str) or not decision_date.endswith("Z"):
        raise PermissionError("Training authorization requires a UTC decision date")
    try:
        parsed = datetime.fromisoformat(decision_date[:-1] + "+00:00")
    except ValueError as error:
        raise PermissionError("Training authorization decision date is invalid") from error
    if parsed.utcoffset() != timedelta(0):
        raise PermissionError("Training authorization decision date must be UTC")
    if not isinstance(document.get("rationale"), str) or not document["rationale"].strip():
        raise PermissionError("Training authorization requires a rationale")
    train_root = Path(readiness["train_val_root"]).resolve(strict=True)
    test_root = Path(readiness["independent_test_root"]).resolve(strict=True)
    _reject_links(train_root)
    _reject_links(test_root)
    if (
        train_root == test_root
        or train_root in test_root.parents
        or test_root in train_root.parents
        or _tree_sha256(train_root) != readiness["train_val_output_sha256"]
        or _tree_sha256(test_root) != readiness["independent_test_output_sha256"]
    ):
        raise PermissionError("Training dataset output changed after readiness validation")
    return {
        "training_approval_sha256": approval_sha256,
        "scenario": readiness["scenario"],
        "manifest_sha256": readiness["manifest_sha256"],
    }


def validate_review_export(review_export, pairs):
    """Validate a saved T004-D export and refuse incomplete or split-changing reviews."""
    if not review_export.is_file():
        raise FileNotFoundError("Provide the T004-D exported review JSON")
    payload = json.loads(review_export.read_text(encoding="utf-8"))
    review = validate_export(payload, pairs)
    if (review["total_candidate_pairs"] != 12 or review["missing_review"] != 0
            or review["cross_partition_confirmed_equivalent"] != 0
            or review["partition_readiness"]
            != "NOT_READY_RESIDUAL_RISK_AND_MATERIALIZATION_AUTHORIZATION_PENDING"):
        raise PermissionError("T004-D review is incomplete or requires a Scenario B revision")
    return review


def validate_training_readiness(
    *,
    repository,
    review_export,
    bundle,
    approval,
    approval_sha256,
    materialization_authorized,
    dataset_root,
    test_root,
    archive,
    archive_sha256,
    manifest_sha256,
    policy_sha256,
):
    """Validate all human, approval, checksum, class and partition gates."""
    for value, label in (
        (approval_sha256, "Approval document SHA-256"),
        (archive_sha256, "Archive SHA-256"),
        (manifest_sha256, "Approved manifest SHA-256"),
        (policy_sha256, "Approved policy SHA-256"),
    ):
        _require_sha256(value, label)

    registry = load_registry(repository / "configs/datasets/registry.json")
    groundnut = next(item for item in registry if item["crop_id"] == "groundnut")
    if archive_sha256 != groundnut["archive_sha256"] or sha256_file(archive) != archive_sha256:
        raise ValueError("Groundnut archive checksum does not match the verified registry")

    pairs, _ = verify_inputs(repository)
    review = validate_review_export(review_export, pairs)

    proposal = json_from(bundle / PROPOSAL)
    manifest_path = bundle / MANIFEST
    policy_path = bundle / POLICY
    if (
        proposal.get("scenario") != "B"
        or proposal.get("scenario_manifest_sha256") != manifest_sha256
        or sha256_file(manifest_path) != manifest_sha256
        or sha256_file(policy_path) != policy_sha256
        or proposal.get("class_to_index") != CLASS_TO_INDEX
        or proposal.get("partitions", {}).get("train", {}).get("classes") != PARTITION_COUNTS["train"]
        or proposal.get("partitions", {}).get("val", {}).get("classes") != PARTITION_COUNTS["val"]
        or proposal.get("partitions", {}).get("test", {}).get("classes") != PARTITION_COUNTS["test"]
    ):
        raise ValueError("Approved Scenario B manifest, policy, classes or counts do not match")

    held = require_approval(
        bundle, approval, materialization_authorized, approval_sha256
    )
    train_val_root = Path(dataset_root)
    independent_test_root = Path(test_root)
    _reject_links(train_val_root)
    _reject_links(independent_test_root)
    train_val_root = train_val_root.resolve(strict=True)
    independent_test_root = independent_test_root.resolve(strict=True)
    if (train_val_root == independent_test_root
            or train_val_root in independent_test_root.parents
            or independent_test_root in train_val_root.parents):
        raise ValueError("Test data must be staged outside the train/validation root")
    rows = read_csv(manifest_path)
    materialization_plan(rows, held, PARTITION_COUNTS)
    expected_training_directories = {"train", "val"} | {
        f"{split}/{label}" for split in ("train", "val")
        for label in CLASS_TO_INDEX
    }
    actual_training_directories = {
        path.relative_to(train_val_root).as_posix()
        for path in train_val_root.rglob("*")
        if path.is_dir()
    }
    if actual_training_directories != expected_training_directories:
        raise ValueError("Train/validation folders must contain only the six approved classes")

    policy = json_from(policy_path)
    projection = {
        "classes": CLASS_TO_INDEX,
        "exclusions": [
            {"source_file": item["source_file"], "reason": item["reason"]}
            for item in policy["records"]
        ],
        "files": [
            {
                "partition": row["partition"],
                "class_name": row["class_name"],
                "path": row["output_path"],
                "source_file": row["source_file"],
                "candidate_family_id": row["candidate_family_id"],
                "sha256": row["sha256"],
            }
            for row in rows if row["partition"] in {"train", "val"}
        ],
    }
    with tempfile.TemporaryDirectory() as temporary:
        projected_manifest = Path(temporary) / "train-val-manifest.json"
        projected_manifest.write_text(json.dumps(projection), encoding="utf-8")
        training_data = verify_dataset(
            train_val_root, Path(archive), archive_sha256,
            projected_manifest, sha256_file(projected_manifest),
        )
    test_rows = [row for row in rows if row["partition"] == "test"]
    _verify_test_partition(independent_test_root, test_rows)
    return {
        "scenario": "B",
        "review_validation": review,
        "review_export_sha256": sha256_file(review_export),
        "archive_sha256": archive_sha256,
        "manifest_sha256": manifest_sha256,
        "manifest_path": str(manifest_path.resolve(strict=True)),
        "policy_sha256": policy_sha256,
        "materialization_approval_sha256": approval_sha256,
        "classes": training_data["classes"],
        "counts": PARTITION_COUNTS,
        "train_val_root": str(train_val_root),
        "independent_test_root": str(independent_test_root),
        "train_val_output_sha256": _tree_sha256(train_val_root),
        "independent_test_output_sha256": _tree_sha256(independent_test_root),
        "test_partition_excluded": True,
    }
