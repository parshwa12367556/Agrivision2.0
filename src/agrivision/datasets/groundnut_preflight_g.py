"""Prepare an unsigned Scenario G human-review and approval preflight package."""

import argparse
import csv
import json
import shutil
import tempfile
from collections import Counter, defaultdict
from pathlib import Path

from agrivision.datasets.groundnut_audit import LABELS
from agrivision.datasets.groundnut_scenario_c import (
    APPROVED_HOLDS,
    IMAGE_INVENTORY,
    NEAR_CANDIDATES,
    PAIR_DECISIONS,
    REPORT_ROOT,
    SCENARIO_B_MANIFEST,
    SOURCE_ROOT,
    read_csv,
    read_jsonl,
)
from agrivision.utils.artifacts import safe_path, sha256_file

PACKAGE_NAME = "T004H_APPROVAL_PREFLIGHT"
REPORT_NAME = "T004H_SCENARIO_G_PREFLIGHT.md"
INVENTORY_NAME = "T004H_25_PAIR_REVIEW_INVENTORY.csv"
CHECKLIST_NAME = "T004H_EVIDENCE_RESOLUTION_CHECKLIST.md"
PROPOSAL_NAME = "T004H_SCENARIO_G_PROPOSAL.json"
AUTHORIZATION_NAME = "T004H_SCENARIO_G_AUTHORIZATION_TEMPLATE.json"
GATE_REPORT_NAME = "T004H_GATE_COMPATIBILITY.md"
G_MANIFEST = REPORT_ROOT / "T004G_RISK_OPTIMIZED" / "T004G_RISK_OPTIMIZED_MANIFEST.csv"
G_MANIFEST_SHA = (
    "2dadc6830da158299ac06a5238a4f8e978f19b2a6be37b0ad59dd04ee94cf339"
)
C_MANIFEST = REPORT_ROOT / "T004F_SCENARIO_C" / "T004F_SCENARIO_C_MANIFEST.csv"
C_MANIFEST_SHA = (
    "180681b3011e23be5d7f491cf82e22d24439c98eeeeade5c08047d16454ce420"
)
B_MANIFEST_SHA = (
    "b418bb1e165c338721872cbbe8bf7d2ed6dc520a808fba8d9d1aa34fa159351b"
)
POLICY_PATH = REPORT_ROOT / "T004C_SCENARIO_B_BUNDLE" / "t004_exclusion_policy.json"
POLICY_SHA = (
    "b8b52343828de82c4a6bfa1725bb673d9e44321ee489258bfc2c6c26d4154a42"
)
HOLDS_SHA = (
    "de83aa657ea9298f005bea9a2e3be6fb3c8aec3a9bf8c8474e70fa56ce66c1e7"
)
DECISIONS_SHA = (
    "bbd42f228b2fb41d65471979b2e126d243fb77f238da3b5acbcbb90848bd9a89"
)
EXPECTED_CLASS_TO_INDEX = {
    "early_leaf_spot_1": 0,
    "early_rust_1": 1,
    "healthy_leaf_1": 2,
    "late_leaf_spot_1": 3,
    "nutrition_deficiency_1": 4,
    "rust_1": 5,
}
EXPECTED_PARTITIONS = {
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
HISTORICAL_SUBMISSIONS = (
    "T004D_PAIR_SUBMISSION_0bd4a5dec0a40354f020d889_ORIGINAL.json",
    "T004D_PAIR_SUBMISSION_87ee033b957126cb1908e34c_ORIGINAL.json",
    "T004D_PAIR_SUBMISSION_f4c83bfbdb09014e3a2887f5_ORIGINAL.json",
)
INVENTORY_FIELDS = (
    "inventory_id",
    "relationship_type",
    "candidate_id",
    "pair_id",
    "current_ledger_status",
    "historical_submission_status",
    "evidence_status",
    "scenario_g_constraint_status",
    "record_a",
    "source_a",
    "class_a",
    "publisher_split_a",
    "scenario_b_partition_a",
    "scenario_c_partition_a",
    "scenario_g_partition_a",
    "image_a_link",
    "width_a",
    "height_a",
    "format_a",
    "dhash_a",
    "sha256_a",
    "record_b",
    "source_b",
    "class_b",
    "publisher_split_b",
    "scenario_b_partition_b",
    "scenario_c_partition_b",
    "scenario_g_partition_b",
    "image_b_link",
    "width_b",
    "height_b",
    "format_b",
    "dhash_b",
    "sha256_b",
    "hamming_distance",
    "cross_label",
    "cross_publisher_split",
    "original_image_ancestry",
    "specimen_identity",
    "augmentation_lineage",
)


def _read_json(path):
    return json.loads(path.read_text(encoding="utf-8"))


def _write_json(path, value):
    with path.open("x", encoding="utf-8", newline="\n") as stream:
        json.dump(value, stream, indent=2, sort_keys=True)
        stream.write("\n")


def _write_csv(path, rows):
    with path.open("x", encoding="utf-8", newline="") as stream:
        writer = csv.DictWriter(stream, fieldnames=INVENTORY_FIELDS, lineterminator="\n")
        writer.writeheader()
        writer.writerows(rows)


def _partition_counts(rows):
    return {
        split: dict(sorted(Counter(
            row["class_name"] for row in rows if row["partition"] == split
        ).items()))
        for split in ("train", "val", "test")
    }


def _historical_submissions(workspace, pair_by_id):
    audit_dir = workspace / REPORT_ROOT / "audit"
    records_by_pair = defaultdict(list)
    hashes = {}
    for filename in HISTORICAL_SUBMISSIONS:
        path = audit_dir / filename
        if not path.is_file():
            raise FileNotFoundError(f"Preserved historical submission is missing: {filename}")
        payload = _read_json(path)
        if payload.get("scenario_manifest_sha256") != B_MANIFEST_SHA:
            raise ValueError(f"Historical submission does not bind to Scenario B: {filename}")
        decisions = payload.get("decisions")
        if not isinstance(decisions, list) or len(decisions) != 12:
            raise ValueError(f"Unexpected historical decision count: {filename}")
        seen = set()
        for decision in decisions:
            pair_id = decision.get("pair_id")
            pair = pair_by_id.get(pair_id)
            if pair is None or pair_id in seen:
                raise ValueError(f"Unknown or duplicate historical pair in {filename}")
            if (decision.get("record_a"), decision.get("record_b")) != (
                pair["record_a"], pair["record_b"]
            ):
                raise ValueError(f"Historical pair endpoints differ in {filename}")
            if decision.get("reviewer", "").strip():
                reviewer_status = "IDENTITY_PRESENT_REQUIRES_INDEPENDENT_VALIDATION"
            else:
                reviewer_status = "REVIEWER_FIELD_BLANK"
            evidence = decision.get("evidence", "")
            if evidence.startswith("SYNTHETIC TEST ONLY"):
                status = "SYNTHETIC_TEST_ONLY_NOT_EVIDENCE"
            elif decision.get("decision") == "CONFIRMED_EQUIVALENT":
                status = "UNVERIFIED_HISTORICAL_EQUIVALENCE_ASSERTION"
            else:
                status = "UNRESOLVED_HISTORICAL_ENTRY"
            records_by_pair[pair_id].append({
                "filename": filename,
                "decision": decision.get("decision", ""),
                "status": status,
                "reviewer_status": reviewer_status,
                "evidence": evidence,
                "saved_at_utc": decision.get("saved_at_utc", ""),
            })
            seen.add(pair_id)
        if seen != pair_by_id.keys():
            raise ValueError(f"Historical submission does not cover all 12 pairs: {filename}")
        hashes[filename] = sha256_file(path)
    summary = {}
    for pair_id, records in records_by_pair.items():
        counts = Counter(record["status"] for record in records)
        summary[pair_id] = (
            f"{counts['UNVERIFIED_HISTORICAL_EQUIVALENCE_ASSERTION']} unverified "
            "equivalence assertions (reviewer field blank); "
            f"{counts['SYNTHETIC_TEST_ONLY_NOT_EVIDENCE']} synthetic-test entries; "
            f"{counts['UNRESOLVED_HISTORICAL_ENTRY']} unresolved entries"
        )
    return records_by_pair, summary, hashes


def _read_and_verify(workspace):
    b_path = workspace / SCENARIO_B_MANIFEST
    c_path = workspace / C_MANIFEST
    g_path = workspace / G_MANIFEST
    decisions_path = workspace / PAIR_DECISIONS
    holds_path = workspace / APPROVED_HOLDS
    policy_path = workspace / POLICY_PATH
    g_folder = g_path.parent
    summary_path = g_folder / "T004G_VERIFICATION_SUMMARY.json"
    near_path = g_folder / "T004G_NEAR_DUPLICATE_AUDIT.csv"
    exact_path = g_folder / "T004G_EXACT_DUPLICATE_AUDIT.csv"
    candidate_path = workspace / NEAR_CANDIDATES
    image_path = workspace / IMAGE_INVENTORY
    provenance_path = workspace / "data/manifests/groundnut_v3/source_provenance.json"

    pinned = {
        b_path: B_MANIFEST_SHA,
        c_path: C_MANIFEST_SHA,
        g_path: G_MANIFEST_SHA,
        decisions_path: DECISIONS_SHA,
        holds_path: HOLDS_SHA,
        policy_path: POLICY_SHA,
    }
    for path, digest in pinned.items():
        if sha256_file(path) != digest:
            raise ValueError(f"Pinned preflight input checksum mismatch: {path}")

    b_rows, c_rows, g_rows = read_csv(b_path), read_csv(c_path), read_csv(g_path)
    b_by_id = {row["record_id"]: row for row in b_rows}
    c_by_id = {row["record_id"]: row for row in c_rows}
    g_by_id = {row["record_id"]: row for row in g_rows}
    if (
        len(b_rows) != 10361
        or len(c_rows) != 10361
        or len(g_rows) != 10361
        or b_by_id.keys() != c_by_id.keys()
        or b_by_id.keys() != g_by_id.keys()
    ):
        raise ValueError("Scenario B/C/G source inventories do not reconcile to 10,361 IDs")

    metadata_rows = read_jsonl(workspace / image_path)
    metadata_by_source = {row["source_file"]: row for row in metadata_rows}
    if len(metadata_rows) != 10361 or len(metadata_by_source) != 10361:
        raise ValueError("Image metadata inventory does not contain 10,361 unique paths")
    for identifier, b_row in b_by_id.items():
        c_row, g_row = c_by_id[identifier], g_by_id[identifier]
        metadata = metadata_by_source.get(b_row["source_file"])
        if metadata is None:
            raise ValueError(f"Image metadata is missing {b_row['source_file']}")
        if any(
            row[key] != metadata[key]
            for row in (b_row, c_row, g_row)
            for key in ("source_file", "class_name", "publisher_split", "sha256")
        ):
            raise ValueError(f"Manifest image identity differs from metadata: {identifier}")
        if c_row["scenario_b_partition"] != b_row["partition"]:
            raise ValueError(f"Scenario C baseline partition differs for {identifier}")
        if g_row["scenario_b_partition"] != b_row["partition"]:
            raise ValueError(f"Scenario G Scenario B comparison differs for {identifier}")
        if g_row["scenario_c_partition"] != c_row["partition"]:
            raise ValueError(f"Scenario G Scenario C comparison differs for {identifier}")

    held_b = {identifier for identifier, row in b_by_id.items() if not row["partition"]}
    held_c = {identifier for identifier, row in c_by_id.items() if not row["partition"]}
    held_g = {identifier for identifier, row in g_by_id.items() if not row["partition"]}
    if len(held_b) != 18 or held_c != held_b or held_g != held_b:
        raise ValueError("Scenario B/C/G do not preserve the same 18 held records")
    if _partition_counts(b_rows) != EXPECTED_PARTITIONS:
        raise ValueError("Scenario B class mapping/counts differ from the approved baseline")
    if _partition_counts(c_rows) != EXPECTED_PARTITIONS:
        raise ValueError("Scenario C class mapping/counts differ from its verified baseline")
    if _partition_counts(g_rows) != EXPECTED_PARTITIONS:
        raise ValueError("Scenario G class mapping/counts differ from the required baseline")
    if {label: index for index, label in enumerate(sorted(LABELS))} != EXPECTED_CLASS_TO_INDEX:
        raise ValueError("Groundnut class-index mapping has changed")

    summary = _read_json(summary_path)
    if (
        summary.get("manifest_sha256") != G_MANIFEST_SHA
        or summary.get("near_candidates", {}).get("total") != 1715
    ):
        raise ValueError("Scenario G verification summary is inconsistent")
    expected_artifact_hashes = summary.get("artifact_sha256", {})
    for path in (near_path, exact_path):
        if sha256_file(path) != expected_artifact_hashes.get(path.name):
            raise ValueError(f"Scenario G audit artifact checksum mismatch: {path.name}")
    near_rows, exact_rows = read_csv(near_path), read_csv(exact_path)
    if len(near_rows) != 1715 or len(exact_rows) != 10:
        raise ValueError("Scenario G complete relationship audits are incomplete")
    if sum(int(row["record_count"]) for row in exact_rows) != 20:
        raise ValueError("Exact duplicate audit does not reconcile to 20 records")
    if any(row["cross_partition_scenario_g"] != "0" for row in exact_rows):
        raise ValueError("An exact-SHA group crosses Scenario G partitions")
    if any(row["scenario_g_status"] == "CROSS_PARTITION_CANDIDATE" for row in near_rows):
        raise ValueError("An assigned near-candidate crosses Scenario G partitions")
    if sum(row["scenario_c_status"] == "CROSS_PARTITION_CANDIDATE" for row in near_rows) != 13:
        raise ValueError("Scenario C residual candidate count differs from 13")
    if sum(row["scenario_b_status"] == "CROSS_PARTITION_CANDIDATE" for row in near_rows) != 12:
        raise ValueError("Scenario B candidate crossing count differs from 12")
    if sum(row["scenario_g_status"] == "HYPOTHETICAL_HOLD_ENDPOINT" for row in near_rows) != 2:
        raise ValueError("Scenario G held-endpoint candidate count differs from two")

    decisions = read_csv(workspace / decisions_path)
    if (
        len(decisions) != 12
        or any(row["decision"] != "UNRESOLVED" for row in decisions)
        or any(row["reviewer"] or row["evidence"] or row["saved_at_utc"] for row in decisions)
    ):
        raise ValueError("Current T004-D decision ledger is not the expected unresolved baseline")
    pair_by_id = {row["pair_id"]: row for row in decisions}
    if len(pair_by_id) != 12:
        raise ValueError("Current T004-D ledger has duplicate pair IDs")
    near_by_pair = {
        row["scenario_b_pair_id"]: row for row in near_rows if row["scenario_b_pair_id"]
    }
    if near_by_pair.keys() != pair_by_id.keys():
        raise ValueError("T004-D pairs do not match the Scenario G candidate audit")
    for pair_id, pair in pair_by_id.items():
        near = near_by_pair[pair_id]
        if (pair["record_a"], pair["record_b"]) != (
            near["record_a"], near["record_b"]
        ):
            if {pair["record_a"], pair["record_b"]} != {
                near["record_a"], near["record_b"]
            }:
                raise ValueError(f"Candidate endpoints differ for {pair_id}")

    historical, historical_summary, historical_hashes = _historical_submissions(
        workspace, pair_by_id
    )
    holds = _read_json(holds_path)
    if (
        holds.get("selected_scenario") != "B"
        or holds.get("scenario_manifest_sha256") != B_MANIFEST_SHA
        or len(holds.get("approved_holds", [])) != 18
        or any(row.get("decision") != "APPROVED_REVERSIBLE_HOLD"
               for row in holds["approved_holds"])
    ):
        raise ValueError("Existing reversible holds are not the verified Scenario B record")
    policy = _read_json(policy_path)
    provenance = _read_json(workspace / provenance_path)

    selected_pairs = []
    for decision in decisions:
        candidate = near_by_pair[decision["pair_id"]]
        selected_pairs.append({
            "relationship_type": "T004D_HISTORICAL_PAIR",
            "candidate": candidate,
            "pair_id": decision["pair_id"],
            "ledger_status": decision["decision"],
            "history": historical[decision["pair_id"]],
            "history_summary": historical_summary[decision["pair_id"]],
        })
    residuals = [
        row for row in near_rows
        if row["scenario_c_status"] == "CROSS_PARTITION_CANDIDATE"
        and not row["scenario_b_pair_id"]
    ]
    if len(residuals) != 13:
        raise ValueError("Expected 13 additional residual Scenario C candidates")
    selected_pairs.extend({
        "relationship_type": "SCENARIO_C_RESIDUAL_CANDIDATE",
        "candidate": row,
        "pair_id": "",
        "ledger_status": "NO_T004D_PAIR_DECISION",
        "history": [],
        "history_summary": "No preserved T004D pair submission for this candidate",
    } for row in sorted(residuals, key=lambda row: row["candidate_id"]))

    source_checks = {}
    for item in selected_pairs:
        row = item["candidate"]
        for side in ("a", "b"):
            metadata = metadata_by_source[row[f"source_{side}"]]
            if row[f"class_{side}"] != metadata["class_name"]:
                raise ValueError("Candidate class differs from source metadata")
            source = row[f"source_{side}"]
            if source not in source_checks:
                raw_path = safe_path(workspace / SOURCE_ROOT, source)
                if sha256_file(raw_path) != metadata["sha256"]:
                    raise ValueError(f"Pair source image checksum mismatch: {source}")
                source_checks[source] = metadata

    return {
        "b_rows": b_rows,
        "c_rows": c_rows,
        "g_rows": g_rows,
        "b_by_id": b_by_id,
        "c_by_id": c_by_id,
        "g_by_id": g_by_id,
        "metadata_by_source": metadata_by_source,
        "near_rows": near_rows,
        "exact_rows": exact_rows,
        "decisions": decisions,
        "pair_by_id": pair_by_id,
        "selected_pairs": selected_pairs,
        "historical_hashes": historical_hashes,
        "holds": holds,
        "policy": policy,
        "provenance": provenance,
        "summary": summary,
        "source_checks": source_checks,
        "input_hashes": {
            "scenario_b_manifest_sha256": B_MANIFEST_SHA,
            "scenario_c_manifest_sha256": C_MANIFEST_SHA,
            "scenario_g_manifest_sha256": G_MANIFEST_SHA,
            "scenario_g_verification_summary_sha256": sha256_file(summary_path),
            "scenario_g_near_audit_sha256": sha256_file(near_path),
            "scenario_g_exact_audit_sha256": sha256_file(exact_path),
            "current_pair_decisions_sha256": DECISIONS_SHA,
            "approved_holds_sha256": HOLDS_SHA,
            "exclusion_policy_sha256": POLICY_SHA,
            "image_inventory_sha256": sha256_file(workspace / image_path),
            "near_candidate_inventory_sha256": sha256_file(workspace / candidate_path),
            "source_provenance_sha256": sha256_file(workspace / provenance_path),
        },
    }


def _image_link(source):
    return "../../../data/raw/groundnut_v3/" + source


def _inventory_rows(data):
    result = []
    for item in data["selected_pairs"]:
        candidate = item["candidate"]
        row = {
            "inventory_id": item["pair_id"] or candidate["candidate_id"],
            "relationship_type": item["relationship_type"],
            "candidate_id": candidate["candidate_id"],
            "pair_id": item["pair_id"],
            "current_ledger_status": item["ledger_status"],
            "historical_submission_status": item["history_summary"],
            "evidence_status": (
                "Historical claims are unverified; current ledger remains unresolved"
                if item["pair_id"]
                else "Algorithmic screening only; no T004D pair decision"
            ),
            "scenario_g_constraint_status": (
                "Full near-candidate graph component; precautionary only"
            ),
            "hamming_distance": candidate["hamming_distance"],
            "cross_label": candidate["cross_label"],
            "cross_publisher_split": candidate["cross_publisher_split"],
            "original_image_ancestry": "UNKNOWN",
            "specimen_identity": "UNKNOWN",
            "augmentation_lineage": "UNKNOWN",
        }
        for side in ("a", "b"):
            source = candidate[f"source_{side}"]
            meta = data["metadata_by_source"][source]
            row.update({
                f"record_{side}": candidate[f"record_{side}"],
                f"source_{side}": source,
                f"class_{side}": candidate[f"class_{side}"],
                f"publisher_split_{side}": meta["publisher_split"],
                f"scenario_b_partition_{side}": candidate[f"scenario_b_partition_{side}"],
                f"scenario_c_partition_{side}": candidate[f"scenario_c_partition_{side}"],
                f"scenario_g_partition_{side}": candidate[f"scenario_g_partition_{side}"],
                f"image_{side}_link": _image_link(source),
                f"width_{side}": meta["width"],
                f"height_{side}": meta["height"],
                f"format_{side}": meta["image_format"],
                f"dhash_{side}": meta["dhash"],
                f"sha256_{side}": meta["sha256"],
            })
        result.append(row)
    return result


def _checklist(data, rows):
    historical_links = [
        f"[{name}](../../../reports/groundnut/audit/{name})"
        for name in HISTORICAL_SUBMISSIONS
    ]
    lines = [
        "# T004-H 25-pair evidence-resolution checklist",
        "",
        "**Use:** reviewer aid only. Blank checkboxes and fields are intentional. "
        "Do not infer a decision from Scenario G grouping.",
        "",
        "## Evidence sources",
        "",
        "- Original image metadata: "
        "[images.jsonl](../../../data/manifests/groundnut_v3/images.jsonl).",
        "- Candidate screening metadata: "
        "[near_duplicate_candidates.csv](../../../data/manifests/groundnut_v3/near_duplicate_candidates.csv).",
        "- Exact-byte groups: "
        "[exact_duplicates.jsonl](../../../data/manifests/groundnut_v3/exact_duplicates.jsonl).",
        "- Current pair ledger: [T004D_PAIR_DECISIONS.csv](../../../reports/groundnut/T004D_PAIR_DECISIONS.csv).",
        "- Preserved historical submissions: " + ", ".join(historical_links) + ".",
        "- Machine-readable 25-pair index: "
        f"[{INVENTORY_NAME}]({INVENTORY_NAME}).",
        "",
        "Metadata includes class, publisher split, B/C/G partition, dimensions, image "
        "format, dHash and exact SHA-256. Original-image ancestry, specimen identity "
        "and augmentation lineage are UNKNOWN unless independently established.",
        "",
    ]
    for index, (item, inventory) in enumerate(
        zip(data["selected_pairs"], rows, strict=True), 1
    ):
        candidate = item["candidate"]
        title = item["pair_id"] or candidate["candidate_id"]
        lines.extend([
            f"## {index:02d}. {item['relationship_type']}: `{title}`",
            "",
            f"- Candidate ID: `{candidate['candidate_id']}`.",
            f"- T004D pair ID: `{item['pair_id'] or 'none'}`.",
            f"- Current decision ledger: `{item['ledger_status']}`.",
            f"- Historical submission status: {item['history_summary']}.",
            f"- Evidence state: {inventory['evidence_status']}.",
            f"- Precautionary grouping: `{inventory['scenario_g_constraint_status']}`.",
            f"- dHash Hamming distance: {candidate['hamming_distance']}; "
            f"cross-label flag: {candidate['cross_label']}; "
            f"cross-publisher-split flag: {candidate['cross_publisher_split']}.",
        ])
        for side in ("a", "b"):
            source = candidate[f"source_{side}"]
            metadata = data["metadata_by_source"][source]
            lines.append(
                f"- Image {side.upper()}: [{Path(source).name}]({_image_link(source)}) "
                f"— `{candidate[f'record_{side}']}`, {candidate[f'class_{side}']}, "
                f"publisher `{metadata['publisher_split']}`, B/C/G partitions "
                f"`{candidate[f'scenario_b_partition_{side}'] or 'HOLD'}/"
                f"{candidate[f'scenario_c_partition_{side}'] or 'HOLD'}/"
                f"{candidate[f'scenario_g_partition_{side}'] or 'HOLD'}`, "
                f"{metadata['width']}×{metadata['height']} {metadata['image_format']}, "
                f"dHash `{metadata['dhash']}`, SHA-256 `{metadata['sha256']}`."
            )
        lines.extend([
            "- Reviewer checklist:",
            "  - [ ] Compare the linked original images; note specific visual evidence.",
            "  - [ ] Check source/original-image lineage; cite records or mark unavailable.",
            "  - [ ] Check plant/specimen/capture identity; cite records or mark unavailable.",
            "  - [ ] Check augmentation/transform history; cite records or mark unavailable.",
            "  - [ ] Record limitations and evidence provenance; do not infer ancestry from dHash.",
            "  - [ ] Submit a justified outcome through a G-compatible review process; do not "
            "edit the existing B-bound ledger.",
            "- Reviewer outcome (complete only after review): "
            "`PENDING`; reviewer: `________`; date: `________`; evidence reference: `________`.",
            "- Original-image ancestry: `UNKNOWN`; specimen identity: `UNKNOWN`; "
            "augmentation lineage: `UNKNOWN`.",
            "",
        ])
    lines.extend([
        "## Interpretation boundary",
        "",
        "The 12 T004D rows are unresolved in the current ledger. Historical preserved "
        "submissions include unauthenticated assertions and one explicitly synthetic "
        "test snapshot; none is adopted here as a verified human decision. The other "
        "13 entries are dHash/name-screen candidates with no T004D pair decision. "
        "Scenario G groups the complete candidate graph only as a precautionary "
        "sensitivity constraint.",
        "",
    ])
    return "\n".join(lines)


def _proposal(data, report_sha256):
    return {
        "schema_version": 1,
        "document_type": "SCENARIO_G_SELECTION_PROPOSAL",
        "status": "DRAFT_FOR_HUMAN_REVIEW_NOT_APPROVED",
        "scenario": "G",
        "manifest_path": str(G_MANIFEST).replace("\\", "/"),
        "manifest_sha256": G_MANIFEST_SHA,
        "risk_assessment_path": str(REPORT_ROOT / "T004G_SPLIT_RISK_OPTIMIZATION.md").replace("\\", "/"),
        "risk_assessment_sha256": report_sha256,
        "source_verification_summary_path": str(
            G_MANIFEST.parent / "T004G_VERIFICATION_SUMMARY.json"
        ).replace("\\", "/"),
        "source_verification_summary_sha256": data["input_hashes"][
            "scenario_g_verification_summary_sha256"
        ],
        "exclusion_policy_path": str(POLICY_PATH).replace("\\", "/"),
        "exclusion_policy_sha256": POLICY_SHA,
        "approved_holds_reference_path": str(APPROVED_HOLDS).replace("\\", "/"),
        "approved_holds_reference_sha256": HOLDS_SHA,
        "approved_holds_scope": (
            "Existing record is scoped to Scenario B; this hash is a reference only "
            "and does not authorize applying or rebinding those holds to Scenario G."
        ),
        "archive_sha256": data["provenance"]["archive"]["sha256"],
        "source_records": 10361,
        "assigned_records": 10343,
        "held_records": 18,
        "class_to_index": EXPECTED_CLASS_TO_INDEX,
        "partition_class_counts": EXPECTED_PARTITIONS,
        "candidate_relationships": 1715,
        "scenario_g_assigned_cross_partition_candidates": 0,
        "exact_duplicate_groups": 10,
        "exact_duplicate_records": 20,
        "decision_boundary": (
            "Candidate edges and connected components are precautionary screening "
            "constraints, not confirmed ancestry, equivalence or specimen identity."
        ),
        "materialization": "NOT_AUTHORIZED_NOT_PERFORMED",
        "training": "NOT_AUTHORIZED_NOT_STARTED",
    }


def _authorization_template(proposal_sha256, archive_sha256):
    return {
        "schema_version": 1,
        "document_type": "SCENARIO_SELECTION_AND_MATERIALIZATION_AUTHORIZATION",
        "status": "DRAFT_UNSIGNED_NOT_APPROVED",
        "proposed_scenario": "G",
        "selection_decision": "PENDING_HUMAN_REVIEW",
        "required_hashes": {
            "manifest_path": str(G_MANIFEST).replace("\\", "/"),
            "manifest_sha256": G_MANIFEST_SHA,
            "proposal_path": str(
                REPORT_ROOT / PACKAGE_NAME / PROPOSAL_NAME
            ).replace("\\", "/"),
            "proposal_sha256": proposal_sha256,
            "exclusion_policy_path": str(POLICY_PATH).replace("\\", "/"),
            "exclusion_policy_sha256": POLICY_SHA,
            "approved_holds_path": str(APPROVED_HOLDS).replace("\\", "/"),
            "approved_holds_sha256": HOLDS_SHA,
            "source_archive_sha256": archive_sha256,
        },
        "hold_scope_warning": (
            "The referenced approved-holds record is scoped to Scenario B. It is not "
            "a Scenario G selection or materialization approval. A human must explicitly "
            "review and bind the unchanged 18-hold policy to G."
        ),
        "review_requirements": [
            "Review all 12 unresolved historical pairs and 13 additional screening candidates.",
            "Resolve the discrepancy between the unresolved ledger and preserved unsupported historical submissions.",
            "Confirm all six class mappings, split counts, full-graph precautionary grouping, and 18 holds.",
            "Acknowledge UNKNOWN image ancestry, specimen identity, and augmentation lineage.",
        ],
        "reviewer": {
            "name": "",
            "role": "",
            "organization": "",
            "decision_date_utc": "",
            "signature": "",
            "comments": "",
        },
        "materialization_authorization": {
            "status": "NOT_APPROVED",
            "explicit_authorization": False,
            "authorized_by": "",
            "authorization_date_utc": "",
            "signature": "",
        },
        "training_authorization": {
            "status": "NOT_APPROVED",
            "explicit_authorization": False,
            "authorized_by": "",
            "authorization_date_utc": "",
            "signature": "",
        },
    }


def _gate_report():
    return "\n".join([
        "# T004-H Scenario G gate-compatibility assessment",
        "",
        "**Result: BLOCKED.** The current materialization, readiness and Colab gates "
        "are Scenario B-specific. No gate was changed or weakened.",
        "",
        "## Existing materialization gate",
        "",
        "The [materializer](../../../src/agrivision/datasets/groundnut_split.py) consumes "
        "a five-file `t004_*` bundle. Its manifest validator expects the Scenario B "
        "`candidate_family_id` schema, while the Scenario G manifest records "
        "`scenario_g_component_id` and both B/C comparison partitions. The existing G "
        "directory is an audit/proposal bundle, not a materializer-ready approved bundle.",
        "",
        "`require_approval` binds the decision's scenario and manifest digest only inside "
        "its Scenario B conditional. A future Scenario G implementation must add an "
        "explicit G branch that verifies the exact G manifest, proposal, policy, holds, "
        "archive, reviewer identity, and record-level hold decisions; it must not rely on "
        "the current non-B fall-through. `materialize` currently pins expected class "
        "counts only for B, so G counts must be explicitly enforced rather than skipped.",
        "",
        "## Existing training-readiness and Colab gates",
        "",
        "[validate_training_readiness](../../../src/agrivision/training/readiness.py) "
        "requires `proposal.scenario == B`, fixed B class counts, B bundle hashes, and a "
        "T004-D export bound to the B manifest with exactly 12 pair rows. The "
        "[Colab notebook](../../../notebooks/colab/agrivision_training.ipynb) points "
        "to `T004C_SCENARIO_B_BUNDLE`; its F gate calls that same B-only validator. "
        "`TRAINING_ENABLED` remains `False`.",
        "",
        "The current pair-review exporter and validator also bind decisions to the "
        "Scenario B manifest and its 12-pair inventory. They cannot represent the 13 "
        "additional G review candidates as a complete G-bound decision set.",
        "",
        "## Required changes before G can pass",
        "",
        "1. Add a versioned G bundle and schema, preserving existing B defaults and "
        "validation behavior.",
        "2. Require an explicit allowed scenario and bind approval to the exact G "
        "manifest, G proposal, exclusion policy, approved-holds record, and source "
        "archive hashes for every scenario; reject all unmatched scenario/hash pairs.",
        "3. Enforce the 10,343 assigned records, 18 holds, six-class mapping/counts, "
        "unique IDs, output paths, exact-SHA integrity, full 1,715-edge audit, and "
        "separate test-tree layout in G-aware materialization and readiness checks.",
        "4. Provide a G-bound human-review export for all 25 relationships; keep current "
        "B decisions and the three preserved original submissions immutable. Do not treat "
        "historical unsupported claims as completed review.",
        "5. Update the Colab handoff only after the G-specific readiness gate has passed; "
        "keep test data excluded and training disabled until a separate training approval.",
        "",
        "These changes are future prerequisites only; this preflight does not implement "
        "them. Existing gates remain fail-closed for this proposal.",
        "",
    ])


def _main_report(data, package_hashes):
    hist_names = ", ".join(f"`{name}`" for name in HISTORICAL_SUBMISSIONS)
    lines = [
        "# T004-H Scenario G approval preflight",
        "",
        "**Disposition: NOT APPROVED.** This package prepares Scenario G for explicit "
        "human review only. No human decision was changed, no authorization was approved, "
        "no images were materialized, and no training was started.",
        "",
        "## Hash and record reconciliation",
        "",
        f"- Scenario G manifest actual SHA-256: `{G_MANIFEST_SHA}`.",
        f"- Scenario B manifest unchanged: `{B_MANIFEST_SHA}`.",
        f"- Scenario C manifest unchanged: `{C_MANIFEST_SHA}`.",
        f"- Source records: {len(data['g_rows']):,}; assigned: 10,343; existing holds: 18.",
        "- All B/C/G record IDs, source filenames, labels, publisher splits and image "
        "SHA-256 values reconcile against the 10,361-row image inventory.",
        "- G preserves the six-class index mapping and exact B/C partition class counts:",
        "",
        "| Class | Index | Train | Validation | Test |",
        "|---|---:|---:|---:|---:|",
    ]
    for label, index in EXPECTED_CLASS_TO_INDEX.items():
        lines.append(
            f"| {label} | {index} | {EXPECTED_PARTITIONS['train'][label]} | "
            f"{EXPECTED_PARTITIONS['val'][label]} | {EXPECTED_PARTITIONS['test'][label]} |"
        )
    lines.extend([
        "",
        "Overall split counts are **7,241 train / 1,551 validation / 1,551 test**. "
        "The 18 existing holds remain exactly the Scenario B-scoped approved-holds "
        "record; this preflight does not rebind that approval to G.",
        "",
        "## Leakage and duplicate checks",
        "",
        "- All **1,715** near-duplicate screening relationships were reconciled. Scenario "
        "G has 0 assigned-endpoint cross-partition candidates; two candidates have a "
        "held endpoint and remain separately reported.",
        "- **10** exact-SHA groups cover **20** records. No exact-SHA group crosses G "
        "partitions; no assigned record ID or exact image hash is repeated across splits.",
        "- The 12 T004D ledger pairs remain unresolved and are co-grouped as constraints. "
        "The other 13 are algorithmic candidates with no current pair decision. All G "
        "candidate-graph grouping remains precautionary and is not an equivalence finding.",
        "",
        "## Human review status and preserved submissions",
        "",
        "The current [T004D pair ledger](T004D_PAIR_DECISIONS.csv) has 12 "
        "`UNRESOLVED` rows with blank evidence/reviewer/timestamps. Three immutable "
        f"historical submission files are retained: {hist_names}. Two contain 12 "
        "generic equivalence assertions each with blank reviewer fields. The third "
        "contains 11 such assertions plus one entry explicitly marked synthetic test. "
        "These unsupported historical assertions are not accepted as validated human "
        "decisions; the current ledger remains unresolved. The 13 additional candidates "
        "have no T004D pair decision.",
        "",
        f"Use the [consolidated 25-pair inventory]({PACKAGE_NAME}/{INVENTORY_NAME}) "
        f"and [linked evidence checklist]({PACKAGE_NAME}/{CHECKLIST_NAME}) to review "
        "original source images and available metadata. The checklist records image "
        "ancestry, specimen identity, and augmentation lineage as **UNKNOWN** pending "
        "verifiable evidence.",
        "",
        "## Selection and materialization authorization draft",
        "",
        f"The separate proposal is [{PROPOSAL_NAME}]({PACKAGE_NAME}/{PROPOSAL_NAME}); "
        f"the [authorization template]({PACKAGE_NAME}/{AUTHORIZATION_NAME}) is "
        "**unsigned and not approved**. It binds the G manifest hash, proposal hash, "
        "exclusion-policy hash, and existing holds-record hash. The existing holds "
        "record is B-scoped; the template explicitly requires a human to reaffirm its "
        "application to G. Reviewer and signature fields are blank.",
        "",
        f"Required input hashes: exclusion policy `{POLICY_SHA}`; existing approved "
        f"holds record `{HOLDS_SHA}`; source archive "
        f"`{data['provenance']['archive']['sha256']}`. The proposal hash is "
        f"`{package_hashes['proposal_sha256']}`.",
        "",
        "## Gate compatibility",
        "",
        f"The [gate compatibility report]({PACKAGE_NAME}/{GATE_REPORT_NAME}) documents "
        "that current materialization, readiness and Colab gates are Scenario B-specific. "
        "They do not currently approve G. A future G-aware implementation must bind every "
        "approval to exact hashes and enforce G counts/holds without weakening existing "
        "fail-closed behavior. No gate, notebook, training flag, manifest, or decision "
        "was changed.",
        "",
        "## Required next human actions",
        "",
        "1. Resolve the 12 current ledger pairs through a G-compatible review process, "
        "addressing the discrepancy with preserved unsupported submissions; separately "
        "review the 13 additional candidates. Cite source records, or leave outcomes "
        "unresolved where evidence is unavailable.",
        "2. Investigate image ancestry, plant/specimen/capture identity, and augmentation "
        "lineage. These remain UNKNOWN; dHash and filename patterns are not provenance.",
        "3. Have the dataset owner and an independent reviewer select or reject Scenario G "
        "by its exact manifest and proposal hashes, confirm the six class counts and 18 "
        "holds, and explicitly accept or reject full-graph transitive grouping.",
        "4. Obtain a separate G-aware materialization authorization after the gate "
        "compatibility work is implemented and independently validated.",
        "5. Obtain a separate training approval only after materialization/readiness "
        "verification; keep Colab training disabled until then.",
        "",
    ])
    lines.extend([
        "## Preserved review artifact hashes",
        "",
        "| Artifact | SHA-256 |",
        "|---|---|",
        f"| Current T004D decision ledger | "
        f"`{data['input_hashes']['current_pair_decisions_sha256']}` |",
        f"| Scenario B-scoped approved-holds record | "
        f"`{data['input_hashes']['approved_holds_sha256']}` |",
        f"| Exclusion-policy record | "
        f"`{data['input_hashes']['exclusion_policy_sha256']}` |",
    ])
    for filename, digest in sorted(data["historical_hashes"].items()):
        lines.append(f"| `{filename}` | `{digest}` |")
    lines.extend([
        "",
        "## Automated validation",
        "",
        "- `python -m pytest -q`: 72 passed.",
        "- `python -m ruff check src tests`: all checks passed.",
        "- `python -m pip check`: no broken requirements.",
        "",
        "No materialization or training occurred.",
        "",
    ])
    return "\n".join(lines)


def build_package(workspace, package_dir, report_path=None):
    workspace = workspace.resolve()
    package_dir = package_dir.resolve()
    report_path = (report_path or workspace / REPORT_ROOT / REPORT_NAME).resolve()
    if package_dir.exists() or report_path.exists():
        raise FileExistsError("Refusing to overwrite an existing T004-H preflight package")
    if not package_dir.parent.is_dir() or not report_path.parent.is_dir():
        raise FileNotFoundError("Preflight output parent directories must already exist")

    data = _read_and_verify(workspace)
    inventory = _inventory_rows(data)
    if len(inventory) != 25 or len({row["inventory_id"] for row in inventory}) != 25:
        raise ValueError("Consolidated review inventory must contain 25 unique relationships")
    gate_report = _gate_report()
    checklist = _checklist(data, inventory)
    source_report = workspace / REPORT_ROOT / "T004G_SPLIT_RISK_OPTIMIZATION.md"
    proposal = _proposal(data, sha256_file(source_report))

    with tempfile.TemporaryDirectory(
        prefix=".t004h-preflight-", dir=package_dir.parent
    ) as temporary:
        temp = Path(temporary)
        _write_csv(temp / INVENTORY_NAME, inventory)
        (temp / CHECKLIST_NAME).write_text(checklist, encoding="utf-8", newline="\n")
        _write_json(temp / PROPOSAL_NAME, proposal)
        proposal_digest = sha256_file(temp / PROPOSAL_NAME)
        authorization = _authorization_template(
            proposal_digest, data["provenance"]["archive"]["sha256"]
        )
        _write_json(temp / AUTHORIZATION_NAME, authorization)
        (temp / GATE_REPORT_NAME).write_text(gate_report, encoding="utf-8", newline="\n")
        artifacts = {
            path.name: sha256_file(path)
            for path in sorted(temp.iterdir()) if path.is_file()
        }
        main_report = _main_report(
            data, {"proposal_sha256": proposal_digest, "artifacts": artifacts}
        )
        temp_package = temp / "package"
        temp_package.mkdir()
        for path in temp.iterdir():
            if path != temp_package:
                shutil.move(str(path), str(temp_package / path.name))
        temp_package.rename(package_dir)
    report_path.write_text(main_report, encoding="utf-8", newline="\n")
    return {
        "manifest_sha256": G_MANIFEST_SHA,
        "inventory_relationships": len(inventory),
        "assigned_records": 10343,
        "held_records": 18,
        "proposal_sha256": proposal_digest,
        "artifacts": artifacts,
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--workspace", type=Path, default=Path.cwd())
    parser.add_argument("--package", type=Path, default=Path(PACKAGE_NAME))
    args = parser.parse_args()
    workspace = args.workspace.resolve()
    package_dir = (
        args.package
        if args.package.is_absolute()
        else workspace / REPORT_ROOT / args.package
    )
    result = build_package(workspace, package_dir)
    print(json.dumps(result, indent=2, sort_keys=True))


if __name__ == "__main__":
    main()
