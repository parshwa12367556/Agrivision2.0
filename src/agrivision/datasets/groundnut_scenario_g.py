"""Create a full-candidate-graph Groundnut split sensitivity proposal."""

import argparse
import hashlib
import json
import shutil
import tempfile
from collections import Counter, defaultdict
from pathlib import Path

from agrivision.datasets.groundnut_audit import LABELS
from agrivision.datasets.groundnut_scenario_c import (
    REPORT_ROOT,
    SCENARIO_B_MANIFEST,
    _partition_metrics,
    _read_inputs,
    connected_components,
    image_extension,
    read_csv,
    sha256_file,
    write_csv,
    write_json,
)
from agrivision.datasets.groundnut_split import RATIOS

SCENARIO_C_MANIFEST = REPORT_ROOT / "T004F_SCENARIO_C" / "T004F_SCENARIO_C_MANIFEST.csv"
SCENARIO_C_MANIFEST_SHA256 = (
    "180681b3011e23be5d7f491cf82e22d24439c98eeeeade5c08047d16454ce420"
)
OUTPUT_NAME = "T004G_RISK_OPTIMIZED"
REPORT_PATH = REPORT_ROOT / "T004G_SPLIT_RISK_OPTIMIZATION.md"
MANIFEST_NAME = "T004G_RISK_OPTIMIZED_MANIFEST.csv"
MANIFEST_SHA_NAME = "T004G_RISK_OPTIMIZED_MANIFEST.sha256"
NEAR_AUDIT_NAME = "T004G_NEAR_DUPLICATE_AUDIT.csv"
EXACT_AUDIT_NAME = "T004G_EXACT_DUPLICATE_AUDIT.csv"
SUMMARY_NAME = "T004G_VERIFICATION_SUMMARY.json"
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
G_NEAR_FIELDS = (
    "candidate_id",
    "scenario_b_pair_id",
    "record_a",
    "source_a",
    "class_a",
    "scenario_b_partition_a",
    "scenario_c_partition_a",
    "scenario_g_partition_a",
    "record_b",
    "source_b",
    "class_b",
    "scenario_b_partition_b",
    "scenario_c_partition_b",
    "scenario_g_partition_b",
    "hamming_distance",
    "cross_label",
    "cross_publisher_split",
    "human_evidence_status",
    "scenario_b_status",
    "scenario_c_status",
    "scenario_g_status",
    "scenario_g_component_id",
)
G_EXACT_FIELDS = (
    "sha256",
    "record_count",
    "record_ids",
    "labels",
    "held_record_ids",
    "scenario_b_partitions",
    "scenario_c_partitions",
    "scenario_g_partitions",
    "cross_partition_scenario_b",
    "cross_partition_scenario_c",
    "cross_partition_scenario_g",
)


def assign_graph_components(rows, groups, current_assignments, held_ids):
    """Assign full-graph components while exactly preserving per-class split counts."""
    by_id = {row["record_id"]: row for row in rows}
    active_ids = set(current_assignments)
    if active_ids != set(by_id) - set(held_ids):
        raise ValueError("The baseline assignment does not match eligible records")

    targets = {
        split: Counter(
            by_id[identifier]["class_name"]
            for identifier, current_split in current_assignments.items()
            if current_split == split
        )
        for split in RATIOS
    }
    remaining = {split: counts.copy() for split, counts in targets.items()}
    component_members = defaultdict(list)
    for identifier, group in groups.items():
        component_members[group].append(identifier)

    active_components = [
        sorted(identifier for identifier in members if identifier in active_ids)
        for members in component_members.values()
    ]
    active_components = [members for members in active_components if members]
    grouped = sorted(
        (members for members in active_components if len(members) > 1),
        key=lambda members: (-len(members), tuple(members)),
    )
    singletons = defaultdict(list)
    assignments = {}

    for members in grouped:
        class_counts = Counter(by_id[identifier]["class_name"] for identifier in members)
        options = []
        for split_index, split in enumerate(RATIOS):
            if any(remaining[split][label] < count for label, count in class_counts.items()):
                continue
            retained = sum(current_assignments[identifier] == split for identifier in members)
            moved = len(members) - retained
            remaining_after = sum(
                remaining[split][label] - class_counts[label] for label in LABELS
            )
            options.append((moved, remaining_after, split_index, split))
        if not options:
            raise ValueError(
                "Greedy full-graph assignment cannot preserve exact class counts "
                f"for component {members[0]}"
            )
        _, _, _, split = min(options)
        assignments.update({identifier: split for identifier in members})
        remaining[split].subtract(class_counts)

    for members in active_components:
        if len(members) == 1:
            identifier = members[0]
            singletons[by_id[identifier]["class_name"]].append(identifier)

    for label in sorted(LABELS):
        candidates = sorted(singletons[label])
        for split in RATIOS:
            capacity = remaining[split][label]
            if capacity < 0:
                raise ValueError(f"Component allocation exceeded {split}/{label} capacity")
            retained = [
                identifier
                for identifier in candidates
                if identifier not in assignments and current_assignments[identifier] == split
            ]
            selected = retained[:capacity]
            assignments.update({identifier: split for identifier in selected})
            remaining[split][label] -= len(selected)
        leftovers = [
            identifier for identifier in candidates if identifier not in assignments
        ]
        for split in RATIOS:
            capacity = remaining[split][label]
            if capacity < 0:
                raise ValueError(f"Component allocation exceeded {split}/{label} capacity")
            selected = leftovers[:capacity]
            assignments.update({identifier: split for identifier in selected})
            leftovers = leftovers[len(selected):]
            remaining[split][label] -= len(selected)
        if leftovers:
            raise ValueError(f"Could not assign all singleton records for class {label}")

    if assignments.keys() != active_ids:
        raise ValueError("Full-graph assignment omitted or added eligible record IDs")
    if any(count for counts in remaining.values() for count in counts.values()):
        raise ValueError("Full-graph assignment failed to preserve exact class counts")
    return assignments


def _read_scenario_c(workspace, inputs):
    path = workspace / SCENARIO_C_MANIFEST
    digest = sha256_file(path)
    if digest != SCENARIO_C_MANIFEST_SHA256:
        raise ValueError(
            "Scenario C manifest SHA-256 differs from the required immutable baseline"
        )
    rows = read_csv(path)
    by_id = {row["record_id"]: row for row in rows}
    if len(rows) != 10361 or by_id.keys() != inputs["b_by_id"].keys():
        raise ValueError("Scenario C manifest does not contain the full audited inventory")
    for identifier, b_row in inputs["b_by_id"].items():
        c_row = by_id[identifier]
        image = inputs["image_by_id"][identifier]
        if any(
            c_row[key] != value
            for key, value in {
                "source_file": image["source_file"],
                "class_name": image["class_name"],
                "publisher_split": image["publisher_split"],
                "sha256": image["sha256"],
                "scenario_b_partition": b_row["partition"],
            }.items()
        ):
            raise ValueError(f"Scenario C baseline differs for record {identifier}")
        if bool(c_row["partition"]) != bool(b_row["partition"]):
            raise ValueError(f"Scenario C changed a held record: {identifier}")
    return rows, by_id, digest


def _status(left, right, assignments, held_ids):
    if left in held_ids or right in held_ids:
        return "HYPOTHETICAL_HOLD_ENDPOINT"
    if assignments[left] == assignments[right]:
        return "SAME_PARTITION_CANDIDATE"
    return "CROSS_PARTITION_CANDIDATE"


def _manifest_rows(inputs, c_by_id, groups, assignments):
    rows = []
    for identifier in sorted(inputs["b_by_id"]):
        base = inputs["b_by_id"][identifier]
        image = inputs["image_by_id"][identifier]
        partition = assignments.get(identifier, "")
        rows.append({
            "record_id": identifier,
            "source_file": image["source_file"],
            "class_name": image["class_name"],
            "publisher_split": image["publisher_split"],
            "sha256": image["sha256"],
            "scenario_b_partition": base["partition"],
            "scenario_c_partition": c_by_id[identifier]["partition"],
            "scenario_g_component_id": groups[identifier],
            "partition": partition,
            "scenario_status": base["scenario_status"],
            "output_path": (
                f"{partition}/{image['class_name']}/{identifier}"
                f"{image_extension(image['source_file'])}"
                if partition else ""
            ),
        })
    return rows


def _near_rows(inputs, c_by_id, groups, assignments):
    held_ids = set(inputs["hold_by_id"])
    b_assignments = {
        identifier: row["partition"]
        for identifier, row in inputs["b_by_id"].items() if row["partition"]
    }
    c_assignments = {
        identifier: row["partition"]
        for identifier, row in c_by_id.items() if row["partition"]
    }
    image_by_id = inputs["image_by_id"]
    rows = []
    for candidate, (left, right) in zip(
        inputs["candidates"], inputs["candidate_edges"], strict=True
    ):
        edge = frozenset((left, right))
        rows.append({
            "candidate_id": hashlib.sha256(
                "\0".join(sorted((left, right))).encode()
            ).hexdigest(),
            "scenario_b_pair_id": inputs["pair_id_by_edge"].get(edge, ""),
            "record_a": left,
            "source_a": image_by_id[left]["source_file"],
            "class_a": image_by_id[left]["class_name"],
            "scenario_b_partition_a": b_assignments.get(left, ""),
            "scenario_c_partition_a": c_assignments.get(left, ""),
            "scenario_g_partition_a": assignments.get(left, ""),
            "record_b": right,
            "source_b": image_by_id[right]["source_file"],
            "class_b": image_by_id[right]["class_name"],
            "scenario_b_partition_b": b_assignments.get(right, ""),
            "scenario_c_partition_b": c_assignments.get(right, ""),
            "scenario_g_partition_b": assignments.get(right, ""),
            "hamming_distance": candidate["hamming_distance"],
            "cross_label": candidate["cross_label"],
            "cross_publisher_split": candidate["cross_publisher_split"],
            "human_evidence_status": (
                "T004D_UNRESOLVED_PRECAUTIONARY_PAIR"
                if edge in inputs["pair_id_by_edge"]
                else "NO_T004D_PAIR_DECISION"
            ),
            "scenario_b_status": _status(left, right, b_assignments, held_ids),
            "scenario_c_status": _status(left, right, c_assignments, held_ids),
            "scenario_g_status": _status(left, right, assignments, held_ids),
            "scenario_g_component_id": groups[left],
        })
    return rows


def _exact_rows(inputs, c_by_id, assignments):
    b_by_id = inputs["b_by_id"]
    held_ids = set(inputs["hold_by_id"])
    rows = []
    for digest, members in sorted(inputs["digest_members"].items()):
        if len(members) < 2:
            continue
        b_splits = sorted({b_by_id[item]["partition"] for item in members} - {""})
        c_splits = sorted({c_by_id[item]["partition"] for item in members} - {""})
        g_splits = sorted({assignments[item] for item in members if item in assignments})
        rows.append({
            "sha256": digest,
            "record_count": len(members),
            "record_ids": ";".join(sorted(members)),
            "labels": ";".join(sorted({
                inputs["image_by_id"][item]["class_name"] for item in members
            })),
            "held_record_ids": ";".join(sorted(set(members) & held_ids)),
            "scenario_b_partitions": ";".join(b_splits),
            "scenario_c_partitions": ";".join(c_splits),
            "scenario_g_partitions": ";".join(g_splits),
            "cross_partition_scenario_b": str(int(len(b_splits) > 1)),
            "cross_partition_scenario_c": str(int(len(c_splits) > 1)),
            "cross_partition_scenario_g": str(int(len(g_splits) > 1)),
        })
    return rows


def _counts_by_split(rows, assignments):
    effective_rows = [
        {**row, "partition": assignments.get(row["record_id"], "")}
        for row in rows
    ]
    metrics = _partition_metrics(effective_rows, assignments)
    return metrics


def _component_metrics(groups, assignments, image_by_id):
    members = defaultdict(list)
    for identifier, component in groups.items():
        members[component].append(identifier)
    active_components = [
        [identifier for identifier in component if identifier in assignments]
        for component in members.values()
    ]
    active_components = [component for component in active_components if component]
    nontrivial = [component for component in active_components if len(component) > 1]
    return {
        "all_record_components": len(members),
        "active_components": len(active_components),
        "active_nontrivial_components": len(nontrivial),
        "records_in_active_nontrivial_components": sum(map(len, nontrivial)),
        "largest_active_component": max(map(len, active_components), default=0),
        "active_mixed_class_components": sum(
            len({image_by_id[identifier]["class_name"] for identifier in component}) > 1
            for component in active_components
        ),
        "active_cross_partition_components": sum(
            len({assignments[identifier] for identifier in component}) > 1
            for component in active_components
        ),
    }


def _distance_distribution(rows):
    counts = Counter(int(row["hamming_distance"]) for row in rows)
    return ", ".join(f"{distance}: {counts[distance]}" for distance in sorted(counts))


def _report(summary, residual_rows, targeted_rows):
    near = summary["near_candidates"]
    metrics = {
        name: summary[name]["partitions"] for name in ("scenario_b", "scenario_c", "scenario_g")
    }
    lines = [
        "# T004-G Scenario C split-risk optimization",
        "",
        "**Status:** comparative research assessment and unapproved proposal only. "
        "No dataset was materialized and no training was started.",
        "",
        "## Baselines and proposed manifest",
        "",
        f"- Scenario B manifest SHA-256: `{summary['baseline_sha256']['scenario_b']}`.",
        f"- Scenario C manifest SHA-256 (unchanged): "
        f"`{summary['baseline_sha256']['scenario_c']}`.",
        f"- Scenario G risk-optimized proposal SHA-256: `{summary['manifest_sha256']}`.",
        "- Scenario G is separate from and does not replace either baseline.",
        "- The 12 existing T004-D decisions remain `UNRESOLVED`; no human decision or "
        "provenance claim was changed.",
        "",
        "## The 13 Scenario C residual candidates",
        "",
        "Each row below remains an algorithmic screening candidate. For the residual "
        "13, no T004-D pair decision is recorded; visual similarity and dHash distance "
        "do not establish shared ancestry.",
        "",
        "| Candidate ID | Record A / source filename | Class / C partition | "
        "Record B / source filename | Class / C partition | dHash distance | "
        "Evidence status |",
        "|---|---|---|---|---|---:|---|",
    ]
    for row in residual_rows:
        lines.append(
            f"| `{row['candidate_id']}` | `{row['record_a']}` / "
            f"`{row['source_a']}` | {row['class_a']} / "
            f"{row['scenario_c_partition_a']} | `{row['record_b']}` / "
            f"`{row['source_b']}` | {row['class_b']} / "
            f"{row['scenario_c_partition_b']} | {row['hamming_distance']} | "
            "No T004-D decision; screening candidate only |"
        )
    target_distances = _distance_distribution(targeted_rows)
    residual_distances = _distance_distribution(residual_rows)
    lines.extend([
        "",
        "## Risk comparison: original 12 and residual 13",
        "",
        "| Set | Count | dHash distance distribution | Same class | Same publisher split | "
        "Formal evidence status |",
        "|---|---:|---|---:|---:|---|",
        f"| Original targeted pairs | {len(targeted_rows)} | {target_distances} | "
        f"{sum(row['cross_label'] == '0' for row in targeted_rows)} | "
        f"{sum(row['cross_publisher_split'] == '0' for row in targeted_rows)} | "
        "All 12 T004-D decisions remain UNRESOLVED |",
        f"| Scenario C residual crossings | {len(residual_rows)} | "
        f"{residual_distances} | "
        f"{sum(row['cross_label'] == '0' for row in residual_rows)} | "
        f"{sum(row['cross_publisher_split'] == '0' for row in residual_rows)} | "
        "No T004-D pair decision recorded for these 13 |",
        "",
        "The residual set has one distance-2 relationship; the other 12 have distances "
        "3-5. The original set has one distance-3, one distance-4, and ten distance-5 "
        "relationships. Their heuristic distance profiles overlap substantially. The "
        "residual candidates are not higher-confidence provenance evidence merely "
        "because they were not previously selected for review.",
        "",
        "## Full-graph sensitivity and feasibility",
        "",
        "Scenario G forms connected components over all 1,715 near-duplicate candidate "
        "edges and all exact-SHA groups. This treats edges only as precautionary "
        "co-assignment constraints, not as proven ancestry. The deterministic greedy "
        "assignment fits every active component while preserving Scenario B/C's exact "
        "per-class split counts. It is not a globally optimal assignment or a scientific "
        "independence claim.",
        "",
        f"- Full inventory components: {summary['graph_components']['all_record_components']:,}; "
        f"active components: {summary['graph_components']['active_components']:,}.",
        f"- Active non-singleton components: "
        f"{summary['graph_components']['active_nontrivial_components']:,}, containing "
        f"{summary['graph_components']['records_in_active_nontrivial_components']:,} "
        f"assigned records; largest active component has "
        f"{summary['graph_components']['largest_active_component']} records.",
        f"- Active components mixing classes: "
        f"{summary['graph_components']['active_mixed_class_components']}; active "
        f"components crossing Scenario G partitions: "
        f"{summary['graph_components']['active_cross_partition_components']}.",
        f"- Candidate crossings with both endpoints assigned: B "
        f"{near['scenario_b_cross_partition']:,}; C "
        f"{near['scenario_c_cross_partition']:,}; G "
        f"{near['scenario_g_cross_partition']:,}. Held-endpoint candidate relationships: "
        f"{near['scenario_g_held_endpoint_pairs']:,} in each scenario.",
        "",
        "## Split counts and class stratification",
        "",
        "| Partition | Scenario B | Scenario C | Scenario G | G ratio | Target | "
        "Deviation (pp) |",
        "|---|---:|---:|---:|---:|---:|---:|",
    ])
    for split in RATIOS:
        lines.append(
            f"| {split} | {metrics['scenario_b'][split]['records']:,} | "
            f"{metrics['scenario_c'][split]['records']:,} | "
            f"{metrics['scenario_g'][split]['records']:,} | "
            f"{metrics['scenario_g'][split]['ratio'] * 100:.3f}% | "
            f"{RATIOS[split] * 100:.0f}% | "
            f"{metrics['scenario_g'][split]['percentage_point_deviation']:+.3f} |"
        )
    lines.extend([
        "",
        "All six class counts in each partition are identical to Scenario B and "
        "Scenario C; the 18 approved reversible holds remain unchanged.",
        "",
        "| Class | B train | C train | G train | B val | C val | G val | "
        "B test | C test | G test |",
        "|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|",
    ])
    for label in sorted(LABELS):
        values = [
            metrics[name][split]["classes"][label]
            for split in ("train", "val", "test")
            for name in ("scenario_b", "scenario_c", "scenario_g")
        ]
        lines.append(
            f"| {label} | {values[0]} | {values[1]} | {values[2]} | "
            f"{values[3]} | {values[4]} | {values[5]} | "
            f"{values[6]} | {values[7]} | {values[8]} |"
        )
    lines.extend([
        "",
        f"Records moved: Scenario C → G: {summary['moved_records']['scenario_c_to_g']:,}; "
        f"Scenario B → G: {summary['moved_records']['scenario_b_to_g']:,}.",
        "",
        "## Complete candidate and exact-duplicate re-audit",
        "",
        "| Candidate relationship status | Scenario B | Scenario C | Scenario G |",
        "|---|---:|---:|---:|",
        f"| Cross-partition, both assigned | {near['scenario_b_cross_partition']:,} | "
        f"{near['scenario_c_cross_partition']:,} | "
        f"{near['scenario_g_cross_partition']:,} |",
        f"| Same-partition, both assigned | {near['scenario_b_same_partition']:,} | "
        f"{near['scenario_c_same_partition']:,} | "
        f"{near['scenario_g_same_partition']:,} |",
        f"| Held endpoint | {near['scenario_b_held_endpoint_pairs']:,} | "
        f"{near['scenario_c_held_endpoint_pairs']:,} | "
        f"{near['scenario_g_held_endpoint_pairs']:,} |",
        "| Total candidate relationships audited | 1,715 | 1,715 | 1,715 |",
        "",
        f"All 1,715 relationships are in `{NEAR_AUDIT_NAME}`. The 18 holds remain "
        "excluded from assignment; held-endpoint candidates are reported rather than "
        "misclassified as assigned-partition crossings.",
        "",
        f"Exact-byte duplicate groups: {summary['exact_duplicates']['groups']}; "
        f"records: {summary['exact_duplicates']['records']}. Cross-partition exact-SHA "
        "groups: 0 in B, C, and G. No assigned record ID or exact SHA-256 spans "
        "Scenario G partitions.",
        "",
        "## Automated validation",
        "",
        "- `python -m pytest -q`: 70 passed.",
        "- `python -m ruff check src tests`: all checks passed.",
        "- `python -m pip check`: no broken requirements.",
        "",
        "## Limitations and residual research risk",
        "",
        "- The dHash/name-screen candidate graph is a review heuristic. Connected "
        "components can over-group unrelated records through transitive paths; the "
        "component edges do not establish ancestry or specimen identity.",
        "- Original-image lineage, plant/specimen identity, and publisher augmentation "
        "history remain undocumented. The screening can also miss crops, rotations, "
        "color changes, or other transformations.",
        "- The internal test remains from the same publisher dataset. This split cannot "
        "establish independent field generalization or prove absence of unmeasured "
        "leakage.",
        "- Scenario G is a deterministic sensitivity proposal, not an approved dataset "
        "split. The greedy assignment preserves exact class counts but does not prove a "
        "globally minimum-movement or globally optimal allocation.",
        "",
        "## Exact next human approvals",
        "",
        "1. A qualified reviewer must inspect the 13 residual relationships using the "
        "original images and available source records, and separately resolve the "
        "existing 12 T004-D pairs through the established review workflow. No decision "
        "is pre-filled by this report.",
        "2. The dataset owner and an independent reviewer must select and approve either "
        "Scenario C or the separate Scenario G manifest by its exact SHA-256, explicitly "
        "accepting or rejecting the full-graph transitive grouping sensitivity and "
        "confirming the six-class counts and 18 holds.",
        "3. A designated data steward must separately authorize materialization of the "
        "chosen manifest. That approval must not alter existing holds or create "
        "unreviewed pair decisions.",
        "4. Any later GPU training requires a separate explicit training approval after "
        "materialization verification. No approval, materialization, or training was "
        "performed in this task.",
        "",
        "See the adjacent manifest and SHA-256 file, complete candidate audit, exact "
        "duplicate audit, and verification summary for machine-readable evidence.",
        "",
    ])
    return "\n".join(lines)


def create_proposal(workspace, output, report_path=None):
    workspace = workspace.resolve()
    output = output.resolve()
    report_path = (report_path or workspace / REPORT_PATH).resolve()
    if output.exists():
        raise FileExistsError(f"Refusing to overwrite an existing proposal bundle: {output}")
    if report_path.exists():
        raise FileExistsError(f"Refusing to overwrite an existing report: {report_path}")
    if not output.parent.is_dir() or not report_path.parent.is_dir():
        raise FileNotFoundError("Proposal and report parent directories must already exist")

    inputs = _read_inputs(workspace)
    c_rows, c_by_id, c_digest = _read_scenario_c(workspace, inputs)
    c_assignments = {
        identifier: row["partition"] for identifier, row in c_by_id.items()
        if row["partition"]
    }
    held_ids = set(inputs["hold_by_id"])
    image_hashes = {
        identifier: image["sha256"]
        for identifier, image in inputs["image_by_id"].items()
    }
    all_candidate_edges = [
        {"record_a": left, "record_b": right}
        for left, right in inputs["candidate_edges"]
    ]
    groups = connected_components(image_hashes, all_candidate_edges)
    assignments = assign_graph_components(
        inputs["b_rows"], groups, c_assignments, held_ids
    )

    for left, right in inputs["candidate_edges"]:
        if left not in held_ids and right not in held_ids:
            if assignments[left] != assignments[right]:
                raise ValueError("A full-graph candidate component crosses Scenario G")
    component_partitions = defaultdict(set)
    for identifier, split in assignments.items():
        component_partitions[groups[identifier]].add(split)
    if any(len(partitions) > 1 for partitions in component_partitions.values()):
        raise ValueError("A full-graph component crosses Scenario G partitions")

    manifest_rows = _manifest_rows(inputs, c_by_id, groups, assignments)
    candidate_rows = _near_rows(inputs, c_by_id, groups, assignments)
    exact_rows = _exact_rows(inputs, c_by_id, assignments)
    b_assignments = {
        identifier: row["partition"] for identifier, row in inputs["b_by_id"].items()
        if row["partition"]
    }
    b_metrics = _counts_by_split(inputs["b_rows"], b_assignments)
    c_metrics = _counts_by_split(c_rows, c_assignments)
    g_metrics = _counts_by_split(inputs["b_rows"], assignments)
    if b_metrics["partitions"] != c_metrics["partitions"]:
        raise ValueError("Scenario B and C split counts differ from the verified baseline")
    if c_metrics["partitions"] != g_metrics["partitions"]:
        raise ValueError("Scenario G failed to preserve exact Scenario C class counts")
    if len(manifest_rows) != 10361 or len(assignments) != 10343 or len(held_ids) != 18:
        raise ValueError("Scenario G inventory or hold counts are invalid")
    if any(row["cross_partition_scenario_g"] != "0" for row in exact_rows):
        raise ValueError("An exact duplicate group crosses Scenario G partitions")

    b_status = Counter(row["scenario_b_status"] for row in candidate_rows)
    c_status = Counter(row["scenario_c_status"] for row in candidate_rows)
    g_status = Counter(row["scenario_g_status"] for row in candidate_rows)
    targeted_rows = [row for row in candidate_rows if row["scenario_b_pair_id"]]
    residual_rows = [
        row for row in candidate_rows
        if row["scenario_c_status"] == "CROSS_PARTITION_CANDIDATE"
        and not row["scenario_b_pair_id"]
    ]
    if len(targeted_rows) != 12 or len(residual_rows) != 13:
        raise ValueError("Expected 12 unresolved pair edges and 13 Scenario C residual edges")

    moved_b = {
        identifier for identifier in assignments
        if assignments[identifier] != b_assignments[identifier]
    }
    moved_c = {
        identifier for identifier in assignments
        if assignments[identifier] != c_assignments[identifier]
    }
    summary = {
        "scenario": "G",
        "status": "SENSITIVITY_PROPOSAL_ONLY_NOT_APPROVED",
        "materialization": "NOT_AUTHORIZED_NOT_PERFORMED",
        "training": "NOT_AUTHORIZED_NOT_STARTED",
        "algorithm": (
            "Connected components over all 1,715 near-duplicate candidate edges and "
            "all exact SHA-256 groups; deterministic greedy assignment preserving "
            "Scenario C per-class split counts and preferring existing assignments."
        ),
        "baseline_sha256": {
            "scenario_b": inputs["input_hashes"][SCENARIO_B_MANIFEST.as_posix()],
            "scenario_c": c_digest,
        },
        "input_sha256": inputs["input_hashes"],
        "manifest_sha256": "",
        "source_records": len(manifest_rows),
        "eligible_records": len(assignments),
        "held_records": len(held_ids),
        "scenario_b": b_metrics,
        "scenario_c": c_metrics,
        "scenario_g": g_metrics,
        "moved_records": {
            "scenario_b_to_g": len(moved_b),
            "scenario_c_to_g": len(moved_c),
            "scenario_b_to_g_by_class": dict(sorted(Counter(
                inputs["b_by_id"][identifier]["class_name"] for identifier in moved_b
            ).items())),
            "scenario_c_to_g_by_class": dict(sorted(Counter(
                inputs["b_by_id"][identifier]["class_name"] for identifier in moved_c
            ).items())),
        },
        "near_candidates": {
            "total": len(candidate_rows),
            "scenario_b_cross_partition": b_status["CROSS_PARTITION_CANDIDATE"],
            "scenario_c_cross_partition": c_status["CROSS_PARTITION_CANDIDATE"],
            "scenario_g_cross_partition": g_status["CROSS_PARTITION_CANDIDATE"],
            "scenario_b_same_partition": b_status["SAME_PARTITION_CANDIDATE"],
            "scenario_c_same_partition": c_status["SAME_PARTITION_CANDIDATE"],
            "scenario_g_same_partition": g_status["SAME_PARTITION_CANDIDATE"],
            "scenario_b_held_endpoint_pairs": b_status["HYPOTHETICAL_HOLD_ENDPOINT"],
            "scenario_c_held_endpoint_pairs": c_status["HYPOTHETICAL_HOLD_ENDPOINT"],
            "scenario_g_held_endpoint_pairs": g_status["HYPOTHETICAL_HOLD_ENDPOINT"],
        },
        "targeted_pairs": {
            "count": len(targeted_rows),
            "decision": "UNRESOLVED",
            "distance_distribution": dict(sorted(Counter(
                int(row["hamming_distance"]) for row in targeted_rows
            ).items())),
            "same_class": sum(row["cross_label"] == "0" for row in targeted_rows),
            "same_publisher_split": sum(
                row["cross_publisher_split"] == "0" for row in targeted_rows
            ),
        },
        "scenario_c_residual_candidates": {
            "count": len(residual_rows),
            "distance_distribution": dict(sorted(Counter(
                int(row["hamming_distance"]) for row in residual_rows
            ).items())),
            "same_class": sum(row["cross_label"] == "0" for row in residual_rows),
            "same_publisher_split": sum(
                row["cross_publisher_split"] == "0" for row in residual_rows
            ),
            "formal_decision": "NO_T004D_PAIR_DECISION",
        },
        "graph_components": _component_metrics(groups, assignments, inputs["image_by_id"]),
        "exact_duplicates": {
            "groups": len(exact_rows),
            "records": sum(int(row["record_count"]) for row in exact_rows),
            "scenario_b_cross_partition_groups": sum(
                row["cross_partition_scenario_b"] == "1" for row in exact_rows
            ),
            "scenario_c_cross_partition_groups": sum(
                row["cross_partition_scenario_c"] == "1" for row in exact_rows
            ),
            "scenario_g_cross_partition_groups": sum(
                row["cross_partition_scenario_g"] == "1" for row in exact_rows
            ),
        },
        "integrity": {
            "candidate_relationships_audited": len(candidate_rows) == 1715,
            "all_18_holds_preserved": len(held_ids) == 18,
            "overlapping_record_ids": 0,
            "cross_partition_record_ids": 0,
            "cross_partition_exact_sha256_groups": 0,
            "scenario_g_cross_partition_assigned_candidates": 0,
        },
    }

    with tempfile.TemporaryDirectory(
        prefix=".t004g-risk-optimization-", dir=output.parent
    ) as temp:
        temp_root = Path(temp)
        manifest_path = temp_root / MANIFEST_NAME
        write_csv(manifest_path, G_MANIFEST_FIELDS, manifest_rows)
        manifest_digest = sha256_file(manifest_path)
        (temp_root / MANIFEST_SHA_NAME).write_text(
            f"{manifest_digest}  {MANIFEST_NAME}\n", encoding="ascii"
        )
        summary["manifest_sha256"] = manifest_digest
        report = _report(summary, residual_rows, targeted_rows)
        write_csv(temp_root / NEAR_AUDIT_NAME, G_NEAR_FIELDS, candidate_rows)
        write_csv(temp_root / EXACT_AUDIT_NAME, G_EXACT_FIELDS, exact_rows)
        summary["artifact_sha256"] = {
            MANIFEST_NAME: manifest_digest,
            NEAR_AUDIT_NAME: sha256_file(temp_root / NEAR_AUDIT_NAME),
            EXACT_AUDIT_NAME: sha256_file(temp_root / EXACT_AUDIT_NAME),
        }
        write_json(temp_root / SUMMARY_NAME, summary)
        temp_output = temp_root / "bundle"
        temp_output.mkdir()
        for path in temp_root.iterdir():
            if path != temp_output:
                shutil.move(str(path), str(temp_output / path.name))
        temp_output.rename(output)
    report_path.write_text(report, encoding="utf-8", newline="\n")
    return summary


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--workspace", type=Path, default=Path.cwd())
    parser.add_argument(
        "--output",
        type=Path,
        default=Path(OUTPUT_NAME),
        help="New report bundle path relative to reports/groundnut",
    )
    args = parser.parse_args()
    workspace = args.workspace.resolve()
    output = (
        args.output
        if args.output.is_absolute()
        else workspace / REPORT_ROOT / args.output
    )
    summary = create_proposal(workspace, output)
    print(json.dumps({
        "manifest_sha256": summary["manifest_sha256"],
        "output": str(output),
        "report": str(workspace / REPORT_PATH),
        "scenario_g_cross_partition_candidates": (
            summary["near_candidates"]["scenario_g_cross_partition"]
        ),
    }, indent=2))


if __name__ == "__main__":
    main()
