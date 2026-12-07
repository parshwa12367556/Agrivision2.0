"""Fail-closed Scenario G approval, materialization, and readiness gates."""

import argparse
import csv
import hashlib
import json
import os
import tempfile
from collections import Counter, defaultdict
from datetime import datetime, timedelta
from pathlib import Path

from agrivision.datasets.groundnut_review import record_id
from agrivision.datasets.registry import load_registry
from agrivision.datasets.verification import verify_dataset
from agrivision.utils.artifacts import safe_path, sha256_file

SCENARIO = "G"
SCHEMA_VERSION = 1
REVIEW_SCHEMA_VERSION = 2
BUNDLE_DESCRIPTOR = Path("reports/groundnut/T004I_SCENARIO_G_BUNDLE.json")
PINNED_MANIFEST_SHA256 = (
    "2dadc6830da158299ac06a5238a4f8e978f19b2a6be37b0ad59dd04ee94cf339"
)
PINNED_PROPOSAL_SHA256 = (
    "018a1a8d40706d73de88d37a878fc33128d06b5990292274b769e38cd6dc5e39"
)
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
SOURCE_RECORDS = 10361
ASSIGNED_RECORDS = 10343
HELD_RECORDS = 18
CANDIDATE_RELATIONSHIPS = 1715
G_MANIFEST_FIELDS = (
    "record_id",
    "source_file",
    "class_name",
    "publisher_split",
    "sha256",
    "scenario_b_partition",
    "scenario_c_partition",
    "scenario_g_component_id",
    "partition",
    "scenario_status",
    "output_path",
)
ARTIFACT_KEYS = (
    "manifest",
    "proposal",
    "policy",
    "holds",
    "verification_summary",
    "near_audit",
    "exact_audit",
    "image_inventory",
    "near_candidates",
    "exact_duplicates",
    "source_provenance",
    "archive",
    "scenario_b_manifest",
    "scenario_c_manifest",
    "risk_assessment",
    "pair_inventory",
    "pair_decisions",
    "history_0",
    "history_1",
    "history_2",
)
REVIEWER_ROLES = ("dataset_owner", "independent_reviewer")
REVIEW_DECISIONS = {
    "CONFIRMED_DISTINCT",
    "CONFIRMED_EQUIVALENT",
    "UNRESOLVED",
}


def _read_json(path):
    value = json.loads(path.read_text(encoding="utf-8"))
    if not isinstance(value, dict):
        raise ValueError(f"Expected a JSON object: {path}")
    return value


def _read_jsonl(path):
    rows = []
    with path.open(encoding="utf-8") as stream:
        for line_number, line in enumerate(stream, 1):
            try:
                row = json.loads(line)
            except json.JSONDecodeError as error:
                raise ValueError(f"Invalid JSONL at {path}:{line_number}") from error
            if not isinstance(row, dict):
                raise ValueError(f"Expected a JSON object at {path}:{line_number}")
            rows.append(row)
    return rows


def _read_csv(path):
    with path.open(encoding="utf-8", newline="") as stream:
        return list(csv.DictReader(stream))


def _valid_sha256(value):
    return (
        isinstance(value, str)
        and len(value) == 64
        and all(character in "0123456789abcdef" for character in value)
    )


def _utc_datetime(value, label):
    if not isinstance(value, str) or not value.endswith("Z"):
        raise ValueError(f"{label} must be a UTC timestamp ending in Z")
    try:
        parsed = datetime.fromisoformat(value[:-1] + "+00:00")
    except ValueError as error:
        raise ValueError(f"{label} must be an ISO-8601 UTC timestamp") from error
    if parsed.utcoffset() != timedelta(0):
        raise ValueError(f"{label} must be UTC")


def _signed_reviewers(reviewers):
    if not isinstance(reviewers, dict) or set(reviewers) != set(REVIEWER_ROLES):
        raise PermissionError("Both dataset-owner and independent-reviewer signatures are required")
    names = set()
    signatures = set()
    for role in REVIEWER_ROLES:
        reviewer = reviewers[role]
        if not isinstance(reviewer, dict):
            raise PermissionError(f"Missing {role} reviewer record")
        for field in ("name", "organization", "role", "signature"):
            value = reviewer.get(field)
            if not isinstance(value, str) or not value.strip():
                raise PermissionError(f"{role} reviewer requires {field}")
        if reviewer["role"] != role:
            raise PermissionError(f"{role} reviewer role does not match its signature slot")
        _utc_datetime(reviewer.get("decision_date_utc"), f"{role} decision date")
        names.add(reviewer["name"].strip().casefold())
        signatures.add(reviewer["signature"].strip())
    if len(names) != 2 or len(signatures) != 2:
        raise PermissionError("Owner and independent reviewer must be distinct signatories")


def _require_explicit_decision(record, expected, label):
    if not isinstance(record, dict) or record.get("decision") != expected:
        raise PermissionError(f"{label} must explicitly be {expected}")
    if not isinstance(record.get("rationale"), str) or not record["rationale"].strip():
        raise PermissionError(f"{label} requires a rationale")
    _utc_datetime(record.get("decision_date_utc"), f"{label} date")


def _artifact_path(workspace, artifact):
    if not isinstance(artifact, dict) or set(artifact) != {"path", "sha256"}:
        raise ValueError("Bundle artifacts require exactly path and sha256")
    relative = artifact["path"]
    digest = artifact["sha256"]
    if not isinstance(relative, str) or not _valid_sha256(digest):
        raise ValueError("Bundle artifact path or SHA-256 is invalid")
    path = _workspace_path(workspace, relative)
    if not path.is_file() or path.is_symlink():
        raise FileNotFoundError(f"Required G bundle artifact is missing or linked: {relative}")
    if sha256_file(path) != digest:
        raise ValueError(f"G bundle artifact checksum mismatch: {relative}")
    return path


def _workspace_path(workspace, relative):
    if not isinstance(relative, str):
        raise ValueError("Workspace paths must be strings")
    path = safe_path(workspace, relative)
    current = Path(workspace)
    is_junction = getattr(Path, "is_junction", lambda item: False)
    for part in relative.replace("\\", "/").split("/"):
        current = current / part
        if current.is_symlink() or is_junction(current):
            raise ValueError(f"Workspace paths cannot contain links: {relative}")
    return path


def load_g_bundle(workspace, descriptor_path=BUNDLE_DESCRIPTOR):
    workspace = Path(workspace).resolve(strict=True)
    descriptor_path = Path(descriptor_path)
    if not descriptor_path.is_absolute():
        descriptor_path = _workspace_path(workspace, descriptor_path.as_posix())
    elif not descriptor_path.resolve(strict=False).is_relative_to(workspace):
        raise ValueError("Scenario G bundle descriptor must be inside the workspace")
    if descriptor_path.is_symlink() or not descriptor_path.is_file():
        raise FileNotFoundError("Scenario G bundle descriptor is missing or linked")
    descriptor_sha256 = sha256_file(descriptor_path)
    descriptor = _read_json(descriptor_path)
    if (
        descriptor.get("schema_version") != SCHEMA_VERSION
        or descriptor.get("document_type") != "AGRIVISION_SCENARIO_BUNDLE"
        or descriptor.get("scenario") != SCENARIO
        or descriptor.get("status") != "PROPOSAL_ONLY"
    ):
        raise ValueError("Unsupported or unauthorized Scenario G bundle descriptor")
    artifacts = descriptor.get("artifacts")
    if not isinstance(artifacts, dict) or set(artifacts) != set(ARTIFACT_KEYS):
        raise ValueError("Scenario G bundle artifact set is incomplete or unexpected")
    paths = {key: _artifact_path(workspace, artifacts[key]) for key in ARTIFACT_KEYS}
    if (
        artifacts["manifest"]["sha256"] != PINNED_MANIFEST_SHA256
        or artifacts["proposal"]["sha256"] != PINNED_PROPOSAL_SHA256
    ):
        raise ValueError("Scenario G manifest or proposal is not the reviewed pinned version")
    review_record_path = _workspace_path(
        workspace, descriptor.get("pair_review_record_path", "")
    )
    output_root = _workspace_path(workspace, descriptor.get("output_root", ""))
    source_root = _workspace_path(workspace, descriptor.get("source_root", ""))
    if (
        source_root == output_root
        or source_root in output_root.parents
        or output_root in source_root.parents
    ):
        raise ValueError("Scenario G output cannot be placed under the raw source tree")
    return {
        "workspace": workspace,
        "descriptor": descriptor,
        "descriptor_path": descriptor_path,
        "descriptor_sha256": descriptor_sha256,
        "paths": paths,
        "artifact_sha256": {
            key: artifacts[key]["sha256"] for key in ARTIFACT_KEYS
        },
        "review_record_path": review_record_path,
        "output_root": output_root,
        "source_root": source_root,
    }


def _validate_review_record(context):
    path = context["review_record_path"]
    if path.is_symlink() or not path.is_file():
        raise FileNotFoundError("Provide the signed G-bound 25-pair review record")
    review = _read_json(path)
    if (
        review.get("schema_version") != REVIEW_SCHEMA_VERSION
        or review.get("document_type") != "SCENARIO_G_25_PAIR_REVIEW"
        or review.get("status") != "REVIEWED"
        or review.get("scenario") != SCENARIO
        or review.get("manifest_sha256") != context["artifact_sha256"]["manifest"]
        or review.get("pair_inventory_sha256")
        != context["artifact_sha256"]["pair_inventory"]
    ):
        raise ValueError("G pair-review record schema or bound hashes do not match")
    _utc_datetime(review.get("exported_at_utc"), "G review export date")
    _signed_reviewers(review.get("reviewers"))
    unresolved = review.get("unresolved_risk_disposition")
    if (
        not isinstance(unresolved, dict)
        or unresolved.get("decision") not in {"ACCEPTED", "REMEDIATION_COMPLETE"}
        or not isinstance(unresolved.get("rationale"), str)
        or not unresolved["rationale"].strip()
        or not isinstance(unresolved.get("evidence_references"), list)
        or not unresolved["evidence_references"]
        or any(
            not isinstance(reference, str) or not reference.strip()
            for reference in unresolved["evidence_references"]
        )
    ):
        raise PermissionError("The unresolved-risk disposition must be explicit and reasoned")
    pairs = review.get("pairs")
    inventory = _read_csv(context["paths"]["pair_inventory"])
    if not isinstance(pairs, list) or len(pairs) != 25 or len(inventory) != 25:
        raise ValueError("The G review must contain exactly the 25 inventoried relationships")
    expected = {row["inventory_id"]: row for row in inventory}
    if len(expected) != 25:
        raise ValueError("The consolidated G review inventory contains duplicate IDs")
    actual_ids = [row.get("inventory_id") for row in pairs if isinstance(row, dict)]
    if len(actual_ids) != 25 or set(actual_ids) != set(expected):
        raise ValueError("G pair-review IDs do not exactly match the consolidated inventory")
    reviewer_names = {
        review["reviewers"][role]["name"].strip().casefold()
        for role in REVIEWER_ROLES
    }
    pair_fields = {
        "inventory_id",
        "candidate_id",
        "record_a",
        "record_b",
        "decision",
        "observations",
        "evidence",
        "evidence_references",
        "reviewer",
        "saved_at_utc",
        "unknown_provenance_acknowledged",
    }
    provenance_fields = {
        "source_image_ancestry",
        "capture_identity",
        "specimen_identity",
        "augmentation_lineage",
    }
    for row in pairs:
        if not isinstance(row, dict) or set(row) != pair_fields:
            raise ValueError("G review pair record fields do not match schema version 2")
        source = expected[row["inventory_id"]]
        if any(row.get(key) != source.get(key) for key in (
            "candidate_id", "record_a", "record_b",
        )):
            raise ValueError(f"Reviewed endpoints differ for {row['inventory_id']}")
        decision = row.get("decision")
        if decision not in REVIEW_DECISIONS:
            raise ValueError(f"Invalid human pair decision for {row['inventory_id']}")
        for field in ("observations", "evidence"):
            value = row.get(field)
            if not isinstance(value, str) or not value.strip():
                raise ValueError(f"Reviewed pair {row['inventory_id']} requires {field}")
        references = row.get("evidence_references")
        if (
            not isinstance(references, list)
            or not references
            or any(not isinstance(reference, str) or not reference.strip()
                   for reference in references)
            or len(set(references)) != len(references)
            or not {source["source_a"], source["source_b"]}.intersection(references)
        ):
            raise ValueError(
                f"Reviewed pair {row['inventory_id']} must cite an actual source image"
            )
        if (
            not isinstance(row.get("reviewer"), str)
            or row["reviewer"].strip().casefold() not in reviewer_names
        ):
            raise ValueError(f"Reviewed pair {row['inventory_id']} has an unknown reviewer")
        _utc_datetime(row.get("saved_at_utc"), f"{row['inventory_id']} save date")
        acknowledgements = row.get("unknown_provenance_acknowledged")
        if (
            not isinstance(acknowledgements, dict)
            or set(acknowledgements) != provenance_fields
            or any(value is not True for value in acknowledgements.values())
        ):
            raise PermissionError(
                f"Reviewed pair {row['inventory_id']} requires explicit UNKNOWN provenance acknowledgements"
            )
    return {
        "document": review,
        "path": path,
        "sha256": sha256_file(path),
    }


def _validate_g_approval(context, approval_path, approval_sha256, explicit):
    if explicit is not True or approval_path is None:
        raise PermissionError("Scenario G needs explicit authorization and a separate approval file")
    if not _valid_sha256(approval_sha256):
        raise PermissionError("A valid external approval-file SHA-256 is required for Scenario G")
    approval_path = Path(approval_path)
    if approval_path.is_symlink() or not approval_path.is_file():
        raise FileNotFoundError("Scenario G approval file is missing or linked")
    if sha256_file(approval_path) != approval_sha256:
        raise PermissionError("Scenario G approval document SHA-256 does not match")
    approval = _read_json(approval_path)
    if (
        approval.get("schema_version") != SCHEMA_VERSION
        or approval.get("document_type") != "SCENARIO_G_MATERIALIZATION_APPROVAL"
        or approval.get("status") != "APPROVED_FOR_MATERIALIZATION"
        or approval.get("scenario") != SCENARIO
        or approval.get("manifest_sha256") != context["artifact_sha256"]["manifest"]
    ):
        raise PermissionError("Scenario G approval schema, status, or manifest binding is invalid")
    _signed_reviewers(approval.get("reviewers"))
    _require_explicit_decision(
        approval.get("selection_decision"), "APPROVED", "Scenario G selection"
    )
    _require_explicit_decision(
        approval.get("materialization_decision"), "APPROVED", "Scenario G materialization"
    )
    training = approval.get("training_decision")
    if not isinstance(training, dict) or training.get("decision") != "NOT_AUTHORIZED":
        raise PermissionError("Training authorization must remain separate from materialization")
    _require_explicit_decision(
        approval.get("unresolved_risk_disposition"),
        "ACCEPTED",
        "Scenario G unresolved-risk disposition",
    )
    holds = _read_json(context["paths"]["holds"])
    expected_holds = sorted(row["record_id"] for row in holds["approved_holds"])
    hold_disposition = approval.get("hold_disposition")
    if (
        not isinstance(hold_disposition, dict)
        or hold_disposition.get("decision") != "REAFFIRMED_FOR_G"
        or hold_disposition.get("record_ids") != expected_holds
    ):
        raise PermissionError("All 18 B-scoped holds require an explicit G disposition")
    _require_explicit_decision(
        hold_disposition, "REAFFIRMED_FOR_G", "Scenario G hold disposition"
    )
    expected_hashes = {
        **context["artifact_sha256"],
        "bundle_descriptor": context["descriptor_sha256"],
        "pair_review_record": context["pair_review_sha256"],
    }
    if approval.get("artifact_sha256") != expected_hashes:
        raise PermissionError("Scenario G approval must bind every exact bundle and review hash")
    return {
        "document": approval,
        "path": approval_path,
        "sha256": approval_sha256,
    }


def validate_scenario_g_bundle(workspace, descriptor_path=BUNDLE_DESCRIPTOR):
    context = load_g_bundle(workspace, descriptor_path)
    descriptor = context["descriptor"]
    paths = context["paths"]
    summary = _read_json(paths["verification_summary"])
    proposal = _read_json(paths["proposal"])
    policy = _read_json(paths["policy"])
    holds = _read_json(paths["holds"])
    provenance = _read_json(paths["source_provenance"])
    if (
        proposal.get("status") != "DRAFT_FOR_HUMAN_REVIEW_NOT_APPROVED"
        or proposal.get("manifest_sha256") != context["artifact_sha256"]["manifest"]
        or proposal.get("source_records") != SOURCE_RECORDS
        or proposal.get("assigned_records") != ASSIGNED_RECORDS
        or proposal.get("held_records") != HELD_RECORDS
        or proposal.get("class_to_index") != CLASS_TO_INDEX
        or proposal.get("partition_class_counts") != PARTITION_COUNTS
    ):
        raise ValueError("Scenario G proposal does not match the pinned data contract")
    if (
        summary.get("manifest_sha256") != context["artifact_sha256"]["manifest"]
        or summary.get("near_candidates", {}).get("total") != CANDIDATE_RELATIONSHIPS
        or summary.get("artifact_sha256", {}).get(paths["near_audit"].name)
        != context["artifact_sha256"]["near_audit"]
        or summary.get("artifact_sha256", {}).get(paths["exact_audit"].name)
        != context["artifact_sha256"]["exact_audit"]
    ):
        raise ValueError("Scenario G verification summary does not match its audits")
    for key, summary_key in (
        ("image_inventory", "data/manifests/groundnut_v3/images.jsonl"),
        ("near_candidates", "data/manifests/groundnut_v3/near_duplicate_candidates.csv"),
        ("exact_duplicates", "data/manifests/groundnut_v3/exact_duplicates.jsonl"),
        ("source_provenance", "data/manifests/groundnut_v3/source_provenance.json"),
        ("archive", "data/archives/Groundnut_Leaf_dataset.zip"),
    ):
        if summary.get("input_sha256", {}).get(summary_key) != context["artifact_sha256"][key]:
            raise ValueError(f"Scenario G input checksum is not recorded for {key}")
    source_archive = provenance.get("archive", {})
    if source_archive.get("sha256") != context["artifact_sha256"]["archive"]:
        raise ValueError("Groundnut source provenance and archive digests differ")
    registry = load_registry(context["workspace"] / "configs/datasets/registry.json")
    groundnut = next(row for row in registry if row["crop_id"] == "groundnut")
    if groundnut["archive_sha256"] != context["artifact_sha256"]["archive"]:
        raise ValueError("Scenario G archive digest does not match the dataset registry")

    with paths["manifest"].open(encoding="utf-8", newline="") as stream:
        reader = csv.DictReader(stream)
        if tuple(reader.fieldnames or ()) != G_MANIFEST_FIELDS:
            raise ValueError("Unexpected Scenario G manifest schema")
        rows = list(reader)
    if len(rows) != SOURCE_RECORDS:
        raise ValueError("Scenario G must contain all 10,361 source records")
    by_id = {}
    by_source = {}
    counts = {split: Counter() for split in PARTITION_COUNTS}
    held_ids = set()
    source_inventory = _read_jsonl(paths["image_inventory"])
    metadata = {row["source_file"]: row for row in source_inventory}
    if len(source_inventory) != SOURCE_RECORDS or len(metadata) != SOURCE_RECORDS:
        raise ValueError("Source image inventory is incomplete or has duplicate paths")
    for row in rows:
        identifier, source, label = row["record_id"], row["source_file"], row["class_name"]
        if identifier in by_id or source in by_source or label not in CLASS_TO_INDEX:
            raise ValueError("Duplicate record/source or unknown Scenario G class")
        _validate_source_record(context["source_root"], metadata, row)
        component = row["scenario_g_component_id"]
        if not component:
            raise ValueError(f"Missing Scenario G component ID for {identifier}")
        by_id[identifier] = row
        by_source[source] = row
        if row["partition"]:
            split = row["partition"]
            if split not in PARTITION_COUNTS or row["scenario_status"] != "ELIGIBLE":
                raise ValueError(f"Invalid assigned Scenario G partition for {identifier}")
            expected_path = (
                f"{split}/{label}/{identifier}."
                f"{source.rsplit('.', 1)[-1].lower()}"
            )
            safe_path(context["workspace"], f"data/processed/g-validation/{expected_path}")
            if row["output_path"] != expected_path:
                raise ValueError(f"Invalid or traversing output path for {identifier}")
            counts[split][label] += 1
        else:
            if row["scenario_status"] != "HYPOTHETICAL_HOLD" or row["output_path"]:
                raise ValueError(f"Invalid Scenario G hold row for {identifier}")
            held_ids.add(identifier)
    if len(by_id) != SOURCE_RECORDS or len(held_ids) != HELD_RECORDS:
        raise ValueError("Scenario G record or hold totals do not reconcile")
    validate_partition_counts(counts)
    validate_component_integrity(rows)
    if any(row["scenario_g_component_id"] not in by_id for row in rows):
        raise ValueError("Scenario G component IDs must resolve to source records")

    policy_ids = {row["record_id"] for row in policy.get("records", [])}
    hold_ids = {row["record_id"] for row in holds.get("approved_holds", [])}
    if (
        holds.get("selected_scenario") != "B"
        or holds.get("scenario_manifest_sha256")
        != context["artifact_sha256"]["scenario_b_manifest"]
        or len(hold_ids) != HELD_RECORDS
        or policy_ids != hold_ids
        or held_ids != hold_ids
        or any(
            row.get("decision") != "APPROVED_REVERSIBLE_HOLD"
            for row in holds["approved_holds"]
        )
    ):
        raise ValueError("G held records differ from the preserved 18-record B holds")

    _validate_candidate_audits(context, rows, by_id, by_source)
    review_record_path = context["review_record_path"]
    if descriptor.get("pair_review_record_path") != review_record_path.relative_to(
        context["workspace"]
    ).as_posix():
        raise ValueError("Pair-review path must be workspace-relative and canonical")
    return {
        **context,
        "rows": rows,
        "by_id": by_id,
        "held_ids": held_ids,
        "summary": summary,
        "class_counts": counts,
    }


def _validate_source_record(source_root, metadata, row):
    source = row["source_file"]
    source_path = _workspace_path(source_root, source)
    image = metadata.get(source)
    if (
        row["record_id"] != record_id(source)
        or image is None
        or image.get("class_name") != row["class_name"]
        or image.get("publisher_split") != row["publisher_split"]
        or image.get("sha256") != row["sha256"]
        or not source_path.is_file()
        or sha256_file(source_path) != row["sha256"]
    ):
        raise ValueError(f"Scenario G raw source hash or metadata mismatch: {source}")
    return source_path


def validate_component_integrity(rows):
    component_partitions = defaultdict(set)
    exact_partitions = defaultdict(set)
    for row in rows:
        if row["partition"]:
            component_partitions[row["scenario_g_component_id"]].add(row["partition"])
            exact_partitions[row["sha256"]].add(row["partition"])
    if any(len(partitions) > 1 for partitions in component_partitions.values()):
        raise ValueError("A Scenario G connected component crosses partitions")
    if any(len(partitions) > 1 for partitions in exact_partitions.values()):
        raise ValueError("An exact SHA-256 image group crosses partitions")


def validate_partition_counts(counts):
    if sum(count.total() for count in counts.values()) != ASSIGNED_RECORDS:
        raise ValueError("Scenario G assigned record count is not 10,343")
    actual = {
        split: dict(sorted(values.items()))
        for split, values in counts.items()
    }
    if actual != PARTITION_COUNTS:
        raise ValueError("Scenario G partition class counts differ from the approved proposal")


def _validate_candidate_audits(context, rows, by_id, by_source):
    paths = context["paths"]
    near_input = _read_csv(paths["near_candidates"])
    near_audit = _read_csv(paths["near_audit"])
    exact_input = _read_jsonl(paths["exact_duplicates"])
    exact_audit = _read_csv(paths["exact_audit"])
    if (
        len(near_input) != CANDIDATE_RELATIONSHIPS
        or len(near_audit) != CANDIDATE_RELATIONSHIPS
        or len(exact_audit) != 10
    ):
        raise ValueError("Scenario G must reconcile all 1,715 candidates and 10 exact groups")

    def endpoints(row, left, right):
        return tuple(sorted((row[left], row[right])))

    inputs = {endpoints(row, "source_file_a", "source_file_b"): row for row in near_input}
    audits = {endpoints(row, "source_a", "source_b"): row for row in near_audit}
    if len(inputs) != len(near_input) or len(audits) != len(near_audit) or inputs.keys() != audits.keys():
        raise ValueError("Scenario G candidate audit does not match its 1,715 source relationships")
    if len({row["candidate_id"] for row in near_audit}) != CANDIDATE_RELATIONSHIPS:
        raise ValueError("Scenario G near-candidate IDs are not unique")
    for key, audit in audits.items():
        source_edge = inputs[key]
        left, right = (by_source[source] for source in key)
        if (
            audit["hamming_distance"] != source_edge["hamming_distance"]
            or audit["cross_label"] != source_edge["cross_label"]
            or audit["cross_publisher_split"] != source_edge["cross_publisher_split"]
            or {audit["record_a"], audit["record_b"]} != {left["record_id"], right["record_id"]}
            or audit["scenario_g_component_id"]
            != left["scenario_g_component_id"]
            or audit["scenario_g_component_id"]
            != right["scenario_g_component_id"]
        ):
            raise ValueError("Scenario G candidate endpoints or component grouping mismatch")
        for side, source in (("a", audit["source_a"]), ("b", audit["source_b"])):
            if audit[f"class_{side}"] != by_source[source]["class_name"]:
                raise ValueError("Scenario G candidate class differs from the manifest")
        for side, source in (("a", source_edge["source_file_a"]), ("b", source_edge["source_file_b"])):
            if source_edge[f"sha256_{side}"] != by_source[source]["sha256"]:
                raise ValueError("Scenario G candidate source hash differs from the manifest")
        part_a, part_b = left["partition"], right["partition"]
        expected_status = (
            "HYPOTHETICAL_HOLD_ENDPOINT"
            if not part_a or not part_b
            else "CROSS_PARTITION_CANDIDATE"
            if part_a != part_b
            else "SAME_PARTITION_CANDIDATE"
        )
        if audit["scenario_g_status"] != expected_status:
            raise ValueError("Scenario G candidate partition status is inconsistent")
        if expected_status == "CROSS_PARTITION_CANDIDATE":
            raise ValueError("A Scenario G candidate crosses assigned partitions")
    if len(exact_input) != 10 or sum(len(row["source_files"]) for row in exact_input) != 20:
        raise ValueError("Scenario G exact-duplicate input does not cover 10 groups/20 records")
    exact_by_hash = {row["sha256"]: set(row["source_files"]) for row in exact_input}
    if len(exact_by_hash) != 10:
        raise ValueError("Scenario G exact-duplicate input contains duplicate groups")
    audit_by_hash = {row["sha256"]: row for row in exact_audit}
    if len(audit_by_hash) != 10 or audit_by_hash.keys() != exact_by_hash.keys():
        raise ValueError("Scenario G exact-duplicate audit differs from its source")
    for digest, sources in exact_by_hash.items():
        audit = audit_by_hash[digest]
        actual_sources = {
            source for source, row in by_source.items() if row["sha256"] == digest
        }
        ids = {by_source[source]["record_id"] for source in sources}
        if (
            actual_sources != sources
            or int(audit["record_count"]) != len(sources)
            or set(audit["record_ids"].split(";")) != ids
            or audit["cross_partition_scenario_g"] != "0"
            or len({by_source[source]["scenario_g_component_id"] for source in sources}) != 1
        ):
            raise ValueError("Scenario G exact-SHA group integrity mismatch")

    decisions = _read_csv(paths["pair_decisions"])
    if (
        len(decisions) != 12
        or any(row["decision"] != "UNRESOLVED" for row in decisions)
        or any(row["reviewer"] or row["evidence"] or row["saved_at_utc"] for row in decisions)
    ):
        raise ValueError("The preserved T004D ledger must remain unresolved and unchanged")
    pair_ids = {row["pair_id"] for row in decisions}
    targeted = {row["scenario_b_pair_id"] for row in near_audit if row["scenario_b_pair_id"]}
    residual_count = sum(
        row["scenario_c_status"] == "CROSS_PARTITION_CANDIDATE"
        and not row["scenario_b_pair_id"]
        for row in near_audit
    )
    if pair_ids != targeted or len(targeted) != 12 or residual_count != 13:
        raise ValueError("Scenario G audit must reconcile the 12+13 pair review inventory")


def validate_g_pair_review(context):
    return _validate_review_record(context)


def validate_g_approval(context, approval_path, approval_sha256, explicit=True):
    review = _validate_review_record(context)
    context["pair_review_sha256"] = review["sha256"]
    context["pair_review"] = review
    return _validate_g_approval(context, approval_path, approval_sha256, explicit)


def _tree_sha256(root):
    root = Path(root).resolve(strict=True)
    records = []
    for path in sorted(root.rglob("*")):
        if path.is_symlink():
            raise ValueError(f"Dataset output cannot contain symlinks: {path}")
        if path.is_file():
            records.append({
                "path": path.relative_to(root).as_posix(),
                "sha256": sha256_file(path),
            })
    payload = json.dumps(records, sort_keys=True, separators=(",", ":")).encode("utf-8")
    return hashlib.sha256(payload).hexdigest()


def _verify_test_tree(root, test_rows):
    root = Path(root).resolve(strict=True)
    expected = {}
    for row in test_rows:
        parts = row["output_path"].split("/")
        if len(parts) != 3 or parts[0] != "test":
            raise ValueError("Invalid Scenario G internal-test output path")
        relative = "/".join(parts[1:])
        if relative in expected:
            raise ValueError("Duplicate Scenario G internal-test output path")
        expected[relative] = row["sha256"]
    actual = {
        path.relative_to(root).as_posix()
        for path in root.rglob("*")
        if path.is_file()
    }
    if actual != set(expected):
        raise ValueError("Scenario G internal-test tree differs from the manifest")
    classes = {
        path.relative_to(root).as_posix()
        for path in root.rglob("*")
        if path.is_dir()
    }
    if classes != set(CLASS_TO_INDEX):
        raise ValueError("Scenario G test tree must contain only the six class folders")
    for relative, digest in expected.items():
        path = safe_path(root, relative)
        if path.is_symlink() or sha256_file(path) != digest:
            raise ValueError(f"Scenario G internal-test image hash mismatch: {relative}")


def _verify_train_val_directories(root):
    root = Path(root)
    expected = {"train", "val"} | {
        f"{split}/{label}"
        for split in ("train", "val")
        for label in CLASS_TO_INDEX
    }
    actual = {
        path.relative_to(root).as_posix()
        for path in root.rglob("*")
        if path.is_dir()
    }
    if actual != expected:
        raise ValueError("Scenario G train/validation tree has unexpected folders")


def _training_projection(context):
    rows = context["rows"]
    holds = _read_json(context["paths"]["holds"])["approved_holds"]
    return {
        "classes": CLASS_TO_INDEX,
        "exclusions": [
            {"source_file": item["source_file"], "reason": "Human-reaffirmed Scenario G hold"}
            for item in holds
        ],
        "files": [
            {
                "partition": row["partition"],
                "class_name": row["class_name"],
                "path": row["output_path"],
                "source_file": row["source_file"],
                "candidate_family_id": row["scenario_g_component_id"],
                "sha256": row["sha256"],
            }
            for row in rows if row["partition"] in {"train", "val"}
        ],
    }


def materialize_scenario_g(
    workspace,
    approval_path,
    approval_sha256,
    review_record_path=None,
    descriptor_path=BUNDLE_DESCRIPTOR,
    explicit=False,
):
    context = validate_scenario_g_bundle(workspace, descriptor_path)
    if review_record_path is not None:
        requested = Path(review_record_path)
        if requested.is_absolute():
            requested = requested.resolve(strict=False)
            if not requested.is_relative_to(context["workspace"]):
                raise ValueError("G review record must be inside the workspace")
            requested = requested.relative_to(context["workspace"])
        if safe_path(context["workspace"], requested.as_posix()) != context["review_record_path"]:
            raise ValueError("G review record differs from the bundle-bound path")
    authorization = validate_g_approval(
        context, approval_path, approval_sha256, explicit
    )
    output_root = context["output_root"]
    workspace = context["workspace"]
    if output_root.exists() or output_root.is_symlink():
        raise FileExistsError(f"Refusing to overwrite Scenario G output: {output_root}")
    parent = output_root.parent
    source_root = context["source_root"]
    if (
        parent == source_root
        or parent in source_root.parents
        or source_root in parent.parents
    ):
        raise ValueError("Scenario G output parent cannot be inside raw sources")

    train_val_root = output_root / "train_val"
    test_root = output_root / "test"
    if (
        train_val_root == test_root
        or train_val_root in test_root.parents
        or test_root in train_val_root.parents
    ):
        raise ValueError("Train/validation and test output roots must be disjoint")
    plan = []
    targets = set()
    for row in context["rows"]:
        if not row["partition"]:
            continue
        split, label, filename = row["output_path"].split("/")
        root = test_root if split == "test" else train_val_root
        relative = f"{split}/{label}/{filename}" if split != "test" else f"{label}/{filename}"
        target = safe_path(root, relative)
        if target in targets or target.exists():
            raise FileExistsError(f"Scenario G output collision: {target}")
        targets.add(target)
        plan.append((safe_path(source_root, row["source_file"]), target, row["sha256"]))

    # All approvals, source bytes, destinations, and collision checks precede any writes.
    parent.mkdir(parents=True, exist_ok=True)
    if output_root.exists():
        raise FileExistsError(f"Refusing to overwrite Scenario G output: {output_root}")
    with tempfile.TemporaryDirectory(
        prefix=".scenario-g-stage-", dir=parent
    ) as temporary:
        staged_root = Path(temporary) / "dataset"
        staged_train_val = staged_root / "train_val"
        staged_test = staged_root / "test"
        for source, target, digest in plan:
            relative = target.relative_to(output_root)
            staged_target = staged_root / relative
            staged_target.parent.mkdir(parents=True, exist_ok=True)
            with source.open("rb") as input_stream, staged_target.open("xb") as output_stream:
                while True:
                    chunk = input_stream.read(1024 * 1024)
                    if not chunk:
                        break
                    output_stream.write(chunk)
            if sha256_file(staged_target) != digest:
                raise ValueError(f"Copied Scenario G source changed: {source}")

        projection_path = staged_root / "projection.json"
        projection_path.write_text(
            json.dumps(_training_projection(context)), encoding="utf-8"
        )
        verify_dataset(
            staged_train_val,
            context["paths"]["archive"],
            context["artifact_sha256"]["archive"],
            projection_path,
            sha256_file(projection_path),
        )
        _verify_train_val_directories(staged_train_val)
        _verify_test_tree(
            staged_test,
            [row for row in context["rows"] if row["partition"] == "test"],
        )
        projection_path.unlink()
        receipt = {
            "schema_version": SCHEMA_VERSION,
            "scenario": SCENARIO,
            "manifest_sha256": context["artifact_sha256"]["manifest"],
            "materialization_approval_sha256": authorization["sha256"],
            "pair_review_sha256": context["pair_review_sha256"],
            "train_val_output_sha256": _tree_sha256(staged_train_val),
            "test_output_sha256": _tree_sha256(staged_test),
            "partition_class_counts": PARTITION_COUNTS,
            "source_records": SOURCE_RECORDS,
            "assigned_records": ASSIGNED_RECORDS,
            "held_records": HELD_RECORDS,
        }
        (staged_root / "scenario_g_materialization.json").write_text(
            json.dumps(receipt, sort_keys=True, indent=2) + "\n",
            encoding="utf-8",
        )
        os.rename(staged_root, output_root)
    return {
        **receipt,
        "train_val_root": str(train_val_root),
        "independent_test_root": str(test_root),
    }


def validate_scenario_g_readiness(
    workspace,
    approval_path,
    approval_sha256,
    review_record_path=None,
    descriptor_path=BUNDLE_DESCRIPTOR,
    materialization_authorized=False,
    dataset_root=None,
    test_root=None,
):
    context = validate_scenario_g_bundle(workspace, descriptor_path)
    if review_record_path is not None and Path(review_record_path).resolve() != context["review_record_path"]:
        raise ValueError("G readiness review record differs from the bundle-bound path")
    authorization = validate_g_approval(
        context, approval_path, approval_sha256, materialization_authorized
    )
    expected_train = context["output_root"] / "train_val"
    expected_test = context["output_root"] / "test"
    if dataset_root is None or test_root is None:
        raise ValueError("Provide separate materialized train/validation and test roots")
    train_val_root = Path(dataset_root).resolve(strict=True)
    independent_test_root = Path(test_root).resolve(strict=True)
    if (
        train_val_root != expected_train.resolve(strict=True)
        or independent_test_root != expected_test.resolve(strict=True)
        or train_val_root == independent_test_root
        or train_val_root in independent_test_root.parents
        or independent_test_root in train_val_root.parents
    ):
        raise ValueError("Scenario G train/validation and test roots are invalid or nested")
    if _has_links(train_val_root) or _has_links(independent_test_root):
        raise ValueError("Scenario G materialization trees cannot contain links")
    receipt_path = context["output_root"] / "scenario_g_materialization.json"
    receipt = _read_json(receipt_path)
    if (
        receipt.get("schema_version") != SCHEMA_VERSION
        or receipt.get("scenario") != SCENARIO
        or receipt.get("manifest_sha256") != context["artifact_sha256"]["manifest"]
        or receipt.get("materialization_approval_sha256") != authorization["sha256"]
        or receipt.get("pair_review_sha256") != context["pair_review_sha256"]
        or receipt.get("partition_class_counts") != PARTITION_COUNTS
        or receipt.get("source_records") != SOURCE_RECORDS
        or receipt.get("assigned_records") != ASSIGNED_RECORDS
        or receipt.get("held_records") != HELD_RECORDS
    ):
        raise ValueError("Scenario G materialization receipt is invalid")
    train_hash = _tree_sha256(train_val_root)
    test_hash = _tree_sha256(independent_test_root)
    if (
        receipt.get("train_val_output_sha256") != train_hash
        or receipt.get("test_output_sha256") != test_hash
    ):
        raise ValueError("Scenario G materialized output hashes do not match")
    _verify_train_val_directories(train_val_root)
    with tempfile.TemporaryDirectory(prefix="scenario-g-readiness-") as temporary:
        projection_path = Path(temporary) / "projection.json"
        projection_path.write_text(json.dumps(_training_projection(context)), encoding="utf-8")
        verified = verify_dataset(
            train_val_root,
            context["paths"]["archive"],
            context["artifact_sha256"]["archive"],
            projection_path,
            sha256_file(projection_path),
        )
    _verify_test_tree(
        independent_test_root,
        [row for row in context["rows"] if row["partition"] == "test"],
    )
    if verified["counts"] != {
        split: PARTITION_COUNTS[split] for split in ("train", "val")
    }:
        raise ValueError("Scenario G materialized counts differ from the approved split")
    return {
        "scenario": SCENARIO,
        "manifest_sha256": context["artifact_sha256"]["manifest"],
        "manifest_path": str(context["paths"]["manifest"]),
        "policy_sha256": context["artifact_sha256"]["policy"],
        "archive_sha256": context["artifact_sha256"]["archive"],
        "materialization_approval_sha256": authorization["sha256"],
        "pair_review_sha256": context["pair_review_sha256"],
        "train_val_output_sha256": train_hash,
        "independent_test_output_sha256": test_hash,
        "class_to_index": CLASS_TO_INDEX,
        "counts": PARTITION_COUNTS,
        "train_val_root": str(train_val_root),
        "independent_test_root": str(independent_test_root),
        "test_partition_excluded": True,
    }


def _has_links(root):
    is_junction = getattr(Path, "is_junction", lambda path: False)
    return root.is_symlink() or is_junction(root) or any(
        path.is_symlink() or is_junction(path) for path in root.rglob("*")
    )


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("mode", choices=("verify", "materialize"))
    parser.add_argument("--workspace", type=Path, default=Path.cwd())
    parser.add_argument("--bundle", type=Path, default=BUNDLE_DESCRIPTOR)
    parser.add_argument("--approval", type=Path)
    parser.add_argument("--approval-sha256")
    parser.add_argument("--pair-review", type=Path)
    parser.add_argument("--authorize-materialization", action="store_true")
    args = parser.parse_args()
    if args.mode == "verify":
        context = validate_scenario_g_bundle(args.workspace, args.bundle)
        validate_g_pair_review(context)
        result = {
            "scenario": SCENARIO,
            "manifest_sha256": context["artifact_sha256"]["manifest"],
            "source_records": SOURCE_RECORDS,
            "assigned_records": ASSIGNED_RECORDS,
            "held_records": HELD_RECORDS,
            "candidate_relationships": CANDIDATE_RELATIONSHIPS,
            "status": "VALIDATION_ONLY_NO_MATERIALIZATION",
        }
    else:
        result = materialize_scenario_g(
            args.workspace,
            args.approval,
            args.approval_sha256,
            args.pair_review,
            args.bundle,
            args.authorize_materialization,
        )
    print(json.dumps(result, indent=2, sort_keys=True))


if __name__ == "__main__":
    main()
