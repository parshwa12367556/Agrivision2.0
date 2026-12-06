"""Create a conservative, unapproved Scenario C Groundnut split proposal."""

import argparse
import csv
import hashlib
import json
import shutil
import tempfile
from collections import Counter, defaultdict
from pathlib import Path

from agrivision.datasets.groundnut_audit import LABELS
from agrivision.datasets.groundnut_review import record_id
from agrivision.datasets.groundnut_split import RATIOS
from agrivision.utils.artifacts import safe_path, sha256_file

REPORT_ROOT = Path("reports/groundnut")
OUTPUT_NAME = "T004F_SCENARIO_C"
SCENARIO_B_MANIFEST = REPORT_ROOT / "T004B_SCENARIO_B_MANIFEST.csv"
PAIR_DECISIONS = REPORT_ROOT / "T004D_PAIR_DECISIONS.csv"
APPROVED_HOLDS = REPORT_ROOT / "T004D_APPROVED_HOLDS.json"
AUDIT_ROOT = Path("data/manifests/groundnut_v3")
IMAGE_INVENTORY = AUDIT_ROOT / "images.jsonl"
EXACT_DUPLICATES = AUDIT_ROOT / "exact_duplicates.jsonl"
NEAR_CANDIDATES = AUDIT_ROOT / "near_duplicate_candidates.csv"
SOURCE_PROVENANCE = AUDIT_ROOT / "source_provenance.json"
SOURCE_ROOT = Path("data/raw/groundnut_v3")
MANIFEST_FIELDS = (
    "record_id", "source_file", "class_name", "publisher_split", "sha256",
    "scenario_b_candidate_family_id", "scenario_b_partition", "scenario_c_group_id",
    "partition", "scenario_status", "output_path",
)
NEAR_FIELDS = (
    "candidate_id", "scenario_b_pair_id", "record_a", "source_a", "class_a",
    "scenario_b_partition_a", "scenario_c_partition_a", "record_b", "source_b", "class_b",
    "scenario_b_partition_b", "scenario_c_partition_b", "hamming_distance",
    "cross_label", "cross_publisher_split", "scenario_b_status", "scenario_c_status",
    "constraint_handling",
)
EXACT_FIELDS = (
    "sha256", "record_count", "record_ids", "labels", "held_record_ids",
    "scenario_b_partitions", "scenario_c_partitions",
    "cross_partition_scenario_b", "cross_partition_scenario_c",
)
def read_csv(path):
    with path.open(encoding="utf-8-sig", newline="") as stream:
        return list(csv.DictReader(stream))


def read_jsonl(path):
    with path.open(encoding="utf-8") as stream:
        return [json.loads(line) for line in stream if line.strip()]


def write_csv(path, fields, rows):
    with path.open("x", encoding="utf-8", newline="") as stream:
        writer = csv.DictWriter(stream, fieldnames=fields, lineterminator="\n")
        writer.writeheader()
        writer.writerows(rows)


def write_json(path, value):
    with path.open("x", encoding="utf-8", newline="\n") as stream:
        json.dump(value, stream, indent=2, sort_keys=True)
        stream.write("\n")


def image_extension(source_file):
    extension = source_file.rsplit(".", 1)[-1].lower()
    if not extension or extension == source_file.lower():
        raise ValueError(f"Image source path has no extension: {source_file}")
    return "." + extension


def connected_components(image_hashes, pair_edges):
    """Return deterministic components from exact-byte and precautionary pair edges."""
    parent = {identifier: identifier for identifier in image_hashes}

    def find(identifier):
        while identifier != parent[identifier]:
            parent[identifier] = parent[parent[identifier]]
            identifier = parent[identifier]
        return identifier

    def union(left, right):
        if left not in parent or right not in parent:
            raise ValueError("A grouping relationship references an unknown record ID")
        root_left, root_right = sorted((find(left), find(right)))
        parent[root_right] = root_left

    digest_members = defaultdict(list)
    for identifier, digest in image_hashes.items():
        digest_members[digest].append(identifier)
    for members in digest_members.values():
        for identifier in members[1:]:
            union(members[0], identifier)
    for edge in pair_edges:
        if edge["record_a"] == edge["record_b"]:
            raise ValueError("A candidate relationship cannot link a record to itself")
        union(edge["record_a"], edge["record_b"])
    return {identifier: find(identifier) for identifier in sorted(parent)}


def _read_inputs(workspace):
    b_path = workspace / SCENARIO_B_MANIFEST
    pair_path = workspace / PAIR_DECISIONS
    holds_path = workspace / APPROVED_HOLDS
    inventory_path = workspace / IMAGE_INVENTORY
    duplicates_path = workspace / EXACT_DUPLICATES
    candidates_path = workspace / NEAR_CANDIDATES
    provenance_path = workspace / SOURCE_PROVENANCE
    source_root = workspace / SOURCE_ROOT

    b_rows = read_csv(b_path)
    if len(b_rows) != 10361:
        raise ValueError(f"Scenario B must contain 10,361 records, found {len(b_rows)}")
    b_by_id = {}
    source_paths = {}
    seen_source_paths = set()
    for row in b_rows:
        identifier = row["record_id"]
        if identifier in b_by_id or identifier != record_id(row["source_file"]):
            raise ValueError("Scenario B contains a duplicate or invalid record ID")
        if row["class_name"] not in LABELS or "\\" in row["source_file"]:
            raise ValueError(f"Invalid source path or class for {identifier}")
        if row["publisher_split"] not in {"train", "test"}:
            raise ValueError(f"Invalid publisher split for {identifier}")
        if row["partition"] and row["partition"] not in RATIOS:
            raise ValueError(f"Invalid Scenario B partition for {identifier}")
        expected_status = "ELIGIBLE" if row["partition"] else "HYPOTHETICAL_HOLD"
        if row["scenario_status"] != expected_status:
            raise ValueError(f"Unexpected Scenario B status for {identifier}")
        if row["source_file"] in seen_source_paths:
            raise ValueError("Scenario B contains duplicate source paths")
        b_by_id[identifier] = row
        source_paths[row["source_file"]] = identifier
        seen_source_paths.add(row["source_file"])

    b_digest = sha256_file(b_path)
    holds = json.loads(holds_path.read_text(encoding="utf-8"))
    if (
        holds.get("selected_scenario") != "B"
        or holds.get("scenario_manifest_sha256") != b_digest
        or holds.get("record_type") != "SCOPED_HUMAN_DECISION_RECORD"
    ):
        raise ValueError("Scenario B manifest does not match the scoped hold record")
    hold_rows = holds.get("approved_holds", [])
    hold_by_id = {row["record_id"]: row for row in hold_rows}
    held_ids = {identifier for identifier, row in b_by_id.items() if not row["partition"]}
    if len(hold_rows) != 18 or len(hold_by_id) != 18 or set(hold_by_id) != held_ids:
        raise ValueError("The 18 Scenario B holds do not match the scoped human record")
    if any(row.get("decision") != "APPROVED_REVERSIBLE_HOLD" for row in hold_rows):
        raise ValueError("A Scenario B hold is not marked as an approved reversible hold")

    image_rows = read_jsonl(inventory_path)
    image_by_id = {}
    for image in image_rows:
        identifier = record_id(image["source_file"])
        if identifier in image_by_id or identifier not in b_by_id:
            raise ValueError("Image inventory contains an unknown or duplicate source record")
        scenario_b = b_by_id[identifier]
        if any(
            scenario_b[key] != image[key]
            for key in ("source_file", "class_name", "publisher_split", "sha256")
        ):
            raise ValueError(f"Scenario B record differs from the verified image inventory: {identifier}")
        image_by_id[identifier] = image
    if image_by_id.keys() != b_by_id.keys():
        raise ValueError("Scenario B and source image inventory have different record IDs")

    digest_members = defaultdict(list)
    for identifier, image in image_by_id.items():
        digest_members[image["sha256"]].append(identifier)
    for digest, members in digest_members.items():
        expected_family = min(members)
        if any(b_by_id[identifier]["candidate_family_id"] != expected_family for identifier in members):
            raise ValueError(f"Scenario B exact-duplicate family differs for SHA-256 {digest}")
    expected_duplicates = {
        digest: {b_by_id[identifier]["source_file"] for identifier in members}
        for digest, members in digest_members.items() if len(members) > 1
    }
    recorded_duplicates = {
        group["sha256"]: set(group["source_files"])
        for group in read_jsonl(duplicates_path)
    }
    if recorded_duplicates != expected_duplicates:
        raise ValueError("Exact-duplicate report does not match the verified image inventory")

    for identifier, image in image_by_id.items():
        path = safe_path(source_root, image["source_file"])
        if not path.is_file() or sha256_file(path) != image["sha256"]:
            raise ValueError(f"Raw source image missing or changed: {image['source_file']}")
        hold = hold_by_id.get(identifier)
        if hold and (
            hold.get("source_image_path") != image["source_file"]
            or hold.get("evidence_references") != [
                f"exact_duplicates.jsonl#sha256={image['sha256']}"
            ]
        ):
            raise ValueError(f"Hold evidence differs from the exact-duplicate inventory: {identifier}")
    actual_paths = {
        path.relative_to(source_root).as_posix()
        for path in source_root.rglob("*")
        if path.is_file()
    }
    if actual_paths != set(source_paths):
        raise ValueError("Raw image paths differ from the audited source inventory")

    provenance = json.loads(provenance_path.read_text(encoding="utf-8"))
    archive = workspace / "data/archives" / provenance["archive"]["filename"]
    archive_digest = sha256_file(archive)
    if archive_digest != provenance["archive"]["sha256"] or archive_digest != holds["archive_sha256"]:
        raise ValueError("Source archive SHA-256 differs from verified provenance")

    pair_rows = read_csv(pair_path)
    if len(pair_rows) != 12 or len({row["pair_id"] for row in pair_rows}) != 12:
        raise ValueError("Expected the 12 stable Scenario B candidate-pair decisions")
    if any(row["decision"] != "UNRESOLVED" for row in pair_rows):
        raise ValueError("Scenario C requires the 12 existing unresolved decisions unchanged")
    pair_edges = []
    pair_keys = set()
    pair_id_by_edge = {}
    constrained_ids = set()
    for row in pair_rows:
        left, right = row["record_a"], row["record_b"]
        if left not in b_by_id or right not in b_by_id or left == right:
            raise ValueError(f"Invalid pair endpoints for {row['pair_id']}")
        edge_key = frozenset((left, right))
        if edge_key in pair_keys:
            raise ValueError("Scenario B contains duplicate uncertain pair relationships")
        pair_keys.add(edge_key)
        pair_id_by_edge[edge_key] = row["pair_id"]
        constrained_ids.update((left, right))
        pair_edges.append(row)

    candidates = read_csv(candidates_path)
    if len(candidates) != 1715:
        raise ValueError(f"Expected 1,715 near-duplicate candidates, found {len(candidates)}")
    digest_classes = defaultdict(set)
    digest_splits = defaultdict(set)
    for identifier, image in image_by_id.items():
        digest_classes[image["sha256"]].add(image["class_name"])
        digest_splits[image["sha256"]].add(image["publisher_split"])
    candidate_edges = []
    candidate_keys = set()
    for candidate in candidates:
        left_path, right_path = candidate["source_file_a"], candidate["source_file_b"]
        if left_path not in source_paths or right_path not in source_paths:
            raise ValueError("Near-duplicate candidate references an unknown source path")
        left, right = source_paths[left_path], source_paths[right_path]
        edge_key = frozenset((left, right))
        if left == right or edge_key in candidate_keys:
            raise ValueError("Near-duplicate candidate inventory contains duplicate records or pairs")
        candidate_keys.add(edge_key)
        left_image, right_image = image_by_id[left], image_by_id[right]
        distance = (
            int(left_image["dhash"], 16) ^ int(right_image["dhash"], 16)
        ).bit_count()
        expected_cross_label = len(
            digest_classes[left_image["sha256"]] | digest_classes[right_image["sha256"]]
        ) > 1
        expected_cross_publisher = len(
            digest_splits[left_image["sha256"]] | digest_splits[right_image["sha256"]]
        ) > 1
        if (
            left_image["sha256"] == right_image["sha256"]
            or distance != int(candidate["hamming_distance"])
            or candidate["sha256_a"] != left_image["sha256"]
            or candidate["sha256_b"] != right_image["sha256"]
            or candidate["cross_label"] != str(int(expected_cross_label))
            or candidate["cross_publisher_split"] != str(int(expected_cross_publisher))
        ):
            raise ValueError("Near-duplicate relationship differs from source image evidence")
        candidate_edges.append((left, right))
    if pair_keys - candidate_keys:
        raise ValueError("An unresolved Scenario B pair is missing from the 1,715-candidate audit")
    if any(
        not b_by_id[row["record_a"]]["partition"]
        or not b_by_id[row["record_b"]]["partition"]
        or b_by_id[row["record_a"]]["partition"] == b_by_id[row["record_b"]]["partition"]
        for row in pair_rows
    ):
        raise ValueError("An unresolved pair no longer crosses Scenario B partitions")
    baseline_crossings = {
        edge
        for edge in candidate_keys
        if all(b_by_id[identifier]["partition"] for identifier in edge)
        and len({b_by_id[identifier]["partition"] for identifier in edge}) > 1
    }
    if baseline_crossings != pair_keys:
        raise ValueError("The Scenario B cross-partition candidates differ from the 12 unresolved pairs")

    input_paths = (
        b_path, pair_path, holds_path, inventory_path, duplicates_path, candidates_path,
        provenance_path, archive,
    )
    input_hashes = {
        path.relative_to(workspace).as_posix(): sha256_file(path)
        for path in input_paths
    }
    return {
        "b_rows": b_rows,
        "b_by_id": b_by_id,
        "image_by_id": image_by_id,
        "digest_members": digest_members,
        "hold_by_id": hold_by_id,
        "pair_rows": pair_rows,
        "pair_edges": pair_edges,
        "constrained_ids": constrained_ids,
        "candidates": candidates,
        "candidate_edges": candidate_edges,
        "pair_id_by_edge": pair_id_by_edge,
        "input_hashes": input_hashes,
    }


def _candidate_delta(changes, assignments, candidate_edges, adjacency, held_ids):
    affected = set()
    for identifier in changes:
        affected.update(adjacency[identifier])
    delta = 0
    for edge_index in affected:
        left, right = candidate_edges[edge_index]
        if left in held_ids or right in held_ids:
            continue
        before = assignments[left] != assignments[right]
        after = changes.get(left, assignments[left]) != changes.get(right, assignments[right])
        delta += int(after) - int(before)
    return delta


def repair_pair_assignments(b_rows, groups, pair_rows, candidate_edges):
    """Join each unresolved pair and balance it with same-class singleton components."""
    by_id = {row["record_id"]: row for row in b_rows}
    held_ids = {identifier for identifier, row in by_id.items() if not row["partition"]}
    assignments = {
        identifier: row["partition"] for identifier, row in by_id.items() if row["partition"]
    }
    baseline = assignments.copy()
    component_members = defaultdict(list)
    for identifier, component in groups.items():
        component_members[component].append(identifier)
    component_for = groups

    constrained_ids = {
        identifier for row in pair_rows for identifier in (row["record_a"], row["record_b"])
    }
    pair_components = []
    seen_pair_components = set()
    for row in pair_rows:
        component = component_for[row["record_a"]]
        if component != component_for[row["record_b"]] or component in seen_pair_components:
            raise ValueError("Unresolved pairs must form separate connected components")
        members = sorted(component_members[component])
        if len(members) != 2 or set(members) != {row["record_a"], row["record_b"]}:
            raise ValueError("Each Scenario C precautionary pair must connect exactly two records")
        left, right = row["record_a"], row["record_b"]
        if (
            assignments[left] == assignments[right]
            or by_id[left]["class_name"] != by_id[right]["class_name"]
            or left in held_ids or right in held_ids
        ):
            raise ValueError("Scenario C pair constraints require distinct active same-class records")
        seen_pair_components.add(component)
        pair_components.append((row["pair_id"], component, left, right))

    if len(pair_components) != len(pair_rows) or len(constrained_ids) != 2 * len(pair_rows):
        raise ValueError("Precautionary pair components must have unique endpoints")
    neutral_components = {
        members[0]: members[0]
        for members in component_members.values()
        if len(members) == 1 and members[0] not in held_ids
        and members[0] not in constrained_ids
    }
    adjacency = defaultdict(set)
    for index, (left, right) in enumerate(candidate_edges):
        adjacency[left].add(index)
        adjacency[right].add(index)
    used_neutrals = set()
    transactions = {}

    def crossing_count():
        return sum(
            assignments[left] != assignments[right]
            for left, right in candidate_edges
            if left not in held_ids and right not in held_ids
        )

    def options(pair, current_crossings, unavailable):
        pair_id, _, left, right = pair
        left_split, right_split = baseline[left], baseline[right]
        label = by_id[left]["class_name"]
        results = []
        for target in sorted({left_split, right_split}):
            source = right_split if target == left_split else left_split
            moved = right if target == left_split else left
            for neutral in sorted(neutral_components.keys() - unavailable):
                if (
                    by_id[neutral]["class_name"] != label
                    or assignments[neutral] != target
                ):
                    continue
                changes = {moved: target, neutral: source}
                score = current_crossings + _candidate_delta(
                    changes, assignments, candidate_edges, adjacency, held_ids
                )
                results.append((score, target, neutral, moved, source, pair_id))
        return sorted(results)

    ordered_pairs = sorted(
        pair_components,
        key=lambda pair: (
            -(len(adjacency[pair[2]]) + len(adjacency[pair[3]])),
            pair[0],
        ),
    )
    current_crossings = crossing_count()
    for pair in ordered_pairs:
        choices = options(pair, current_crossings, used_neutrals)
        if not choices:
            raise ValueError(f"No balancing singleton is available for pair {pair[0]}")
        score, target, neutral, moved, source, pair_id = choices[0]
        assignments[moved] = target
        assignments[neutral] = source
        used_neutrals.add(neutral)
        transactions[pair_id] = (target, neutral, moved, source)
        current_crossings = score

    for _ in range(100):
        changed = False
        for pair in ordered_pairs:
            pair_id, _, left, right = pair
            target, neutral, moved, source = transactions[pair_id]
            old_crossings = current_crossings
            assignments[moved] = baseline[moved]
            assignments[neutral] = baseline[neutral]
            used_neutrals.remove(neutral)
            restored_crossings = crossing_count()
            choices = options(pair, restored_crossings, used_neutrals)
            if not choices:
                raise ValueError(f"No balancing singleton remains for pair {pair_id}")
            score, next_target, next_neutral, next_moved, next_source, _ = choices[0]
            if (score, next_target, next_neutral) < (old_crossings, target, neutral):
                assignments[next_moved] = next_target
                assignments[next_neutral] = next_source
                used_neutrals.add(next_neutral)
                transactions[pair_id] = (
                    next_target, next_neutral, next_moved, next_source
                )
                current_crossings = score
                changed = True
            else:
                assignments[moved] = target
                assignments[neutral] = source
                used_neutrals.add(neutral)
                current_crossings = old_crossings
        if not changed:
            break
    else:
        raise ValueError("Scenario C candidate-risk optimization did not converge")

    if current_crossings != crossing_count():
        raise ValueError("Scenario C candidate-risk count changed unexpectedly")
    if any(assignments[left] != assignments[right] for _, left, right in (
        (row["pair_id"], row["record_a"], row["record_b"]) for row in pair_rows
    )):
        raise ValueError("A precautionary pair still crosses Scenario C partitions")

    def class_counts(values):
        return {
            split: Counter(
                by_id[identifier]["class_name"]
                for identifier, partition in values.items() if partition == split
            )
            for split in RATIOS
        }

    if class_counts(assignments) != class_counts(baseline):
        raise ValueError("Scenario C balancing changed Scenario B class counts")
    return assignments, {
        "scenario_b_candidate_crossings": crossing_count_for(
            candidate_edges, baseline, held_ids
        ),
        "scenario_c_candidate_crossings": current_crossings,
        "transactions": transactions,
    }


def crossing_count_for(candidate_edges, assignments, held_ids):
    return sum(
        assignments[left] != assignments[right]
        for left, right in candidate_edges
        if left not in held_ids and right not in held_ids
    )


def _status(left, right, assignments, held_ids):
    if left in held_ids or right in held_ids:
        return "HYPOTHETICAL_HOLD_ENDPOINT"
    if assignments[left] == assignments[right]:
        return "SAME_PARTITION_CANDIDATE"
    return "CROSS_PARTITION_CANDIDATE"


def _build_manifest(inputs, groups, assignments):
    b_by_id = inputs["b_by_id"]
    image_by_id = inputs["image_by_id"]
    held_ids = set(inputs["hold_by_id"])
    rows = []
    for identifier in sorted(b_by_id):
        baseline = b_by_id[identifier]
        image = image_by_id[identifier]
        partition = assignments.get(identifier, "")
        if (identifier in held_ids) != (not partition):
            raise ValueError("Scenario C did not preserve the 18 held records")
        extension = image_extension(image["source_file"])
        target = (
            f"{partition}/{image['class_name']}/{identifier}{extension}"
            if partition else ""
        )
        rows.append({
            "record_id": identifier,
            "source_file": image["source_file"],
            "class_name": image["class_name"],
            "publisher_split": image["publisher_split"],
            "sha256": image["sha256"],
            "scenario_b_candidate_family_id": baseline["candidate_family_id"],
            "scenario_b_partition": baseline["partition"],
            "scenario_c_group_id": groups[identifier],
            "partition": partition,
            "scenario_status": baseline["scenario_status"],
            "output_path": target,
        })
    if len({row["record_id"] for row in rows}) != len(rows):
        raise ValueError("Scenario C contains duplicate image record IDs")
    return rows


def _validate_assignments(inputs, groups, assignments, manifest_rows):
    b_by_id = inputs["b_by_id"]
    held_ids = set(inputs["hold_by_id"])
    if set(assignments) != set(b_by_id) - held_ids:
        raise ValueError("Scenario C assigned missing, held or unknown record IDs")
    for edge in inputs["pair_edges"]:
        if assignments[edge["record_a"]] != assignments[edge["record_b"]]:
            raise ValueError(f"Precautionary group crosses partitions: {edge['pair_id']}")
    family_partitions = defaultdict(set)
    digest_partitions = defaultdict(set)
    component_partitions = defaultdict(set)
    row_ids = set()
    partition_counts = {split: Counter() for split in RATIOS}
    for row in manifest_rows:
        identifier = row["record_id"]
        if identifier in row_ids or identifier != record_id(row["source_file"]):
            raise ValueError("Scenario C manifest has duplicate or invalid record IDs")
        row_ids.add(identifier)
        if not row["partition"]:
            if identifier not in held_ids or row["output_path"]:
                raise ValueError("An unapproved record was assigned or given an output path")
            continue
        if row["partition"] not in RATIOS:
            raise ValueError(f"Invalid Scenario C partition for {identifier}")
        expected = (
            f"{row['partition']}/{row['class_name']}/{identifier}"
            f"{image_extension(row['source_file'])}"
        )
        if row["output_path"] != expected:
            raise ValueError(f"Invalid Scenario C output path for {identifier}")
        family_partitions[row["scenario_b_candidate_family_id"]].add(row["partition"])
        digest_partitions[row["sha256"]].add(row["partition"])
        component_partitions[row["scenario_c_group_id"]].add(row["partition"])
        partition_counts[row["partition"]][row["class_name"]] += 1
    if row_ids != set(b_by_id):
        raise ValueError("Scenario C does not preserve every Scenario B source record")
    if any(len(partitions) > 1 for partitions in family_partitions.values()):
        raise ValueError("An exact-duplicate family crosses Scenario C partitions")
    if any(len(partitions) > 1 for partitions in digest_partitions.values()):
        raise ValueError("An exact image hash crosses Scenario C partitions")
    if any(len(partitions) > 1 for partitions in component_partitions.values()):
        raise ValueError("A precautionary connected component crosses Scenario C partitions")
    for split, counts in partition_counts.items():
        if set(counts) != set(LABELS):
            raise ValueError(f"Scenario C {split} does not contain all six labels")
    return partition_counts


def _near_rows(inputs, assignments):
    b_by_id = inputs["b_by_id"]
    image_by_id = inputs["image_by_id"]
    held_ids = set(inputs["hold_by_id"])
    pair_id_by_edge = inputs["pair_id_by_edge"]
    b_assignments = {
        identifier: row["partition"]
        for identifier, row in b_by_id.items() if row["partition"]
    }
    rows = []
    for candidate, (left, right) in zip(
        inputs["candidates"], inputs["candidate_edges"], strict=True
    ):
        edge_key = frozenset((left, right))
        c_status = _status(left, right, assignments, held_ids)
        b_status = _status(left, right, b_assignments, held_ids)
        rows.append({
            "candidate_id": hashlib.sha256("\0".join(sorted((left, right))).encode()).hexdigest(),
            "scenario_b_pair_id": pair_id_by_edge.get(edge_key, ""),
            "record_a": left,
            "source_a": image_by_id[left]["source_file"],
            "class_a": image_by_id[left]["class_name"],
            "scenario_b_partition_a": b_by_id[left]["partition"],
            "scenario_c_partition_a": assignments.get(left, ""),
            "record_b": right,
            "source_b": image_by_id[right]["source_file"],
            "class_b": image_by_id[right]["class_name"],
            "scenario_b_partition_b": b_by_id[right]["partition"],
            "scenario_c_partition_b": assignments.get(right, ""),
            "hamming_distance": candidate["hamming_distance"],
            "cross_label": candidate["cross_label"],
            "cross_publisher_split": candidate["cross_publisher_split"],
            "scenario_b_status": b_status,
            "scenario_c_status": c_status,
            "constraint_handling": (
                "UNRESOLVED_PRECAUTIONARY_GROUPING"
                if edge_key in pair_id_by_edge else "NOT_A_SELECTED_GROUPING_CONSTRAINT"
            ),
        })
    return rows


def _exact_rows(inputs, assignments):
    b_by_id = inputs["b_by_id"]
    images = inputs["image_by_id"]
    held_ids = set(inputs["hold_by_id"])
    rows = []
    for digest, members in sorted(inputs["digest_members"].items()):
        if len(members) < 2:
            continue
        b_splits = sorted({b_by_id[identifier]["partition"] for identifier in members} - {""})
        c_splits = sorted({assignments[identifier] for identifier in members if identifier in assignments})
        rows.append({
            "sha256": digest,
            "record_count": len(members),
            "record_ids": ";".join(sorted(members)),
            "labels": ";".join(sorted({images[identifier]["class_name"] for identifier in members})),
            "held_record_ids": ";".join(sorted(set(members) & held_ids)),
            "scenario_b_partitions": ";".join(b_splits),
            "scenario_c_partitions": ";".join(c_splits),
            "cross_partition_scenario_b": str(int(len(b_splits) > 1)),
            "cross_partition_scenario_c": str(int(len(c_splits) > 1)),
        })
    return rows


def _partition_metrics(rows, assignments):
    classes = sorted(LABELS)
    rows_by_id = {row["record_id"]: row for row in rows}
    source_counts = Counter(row["class_name"] for row in rows)
    hold_counts = Counter(row["class_name"] for row in rows if not row["partition"])
    eligible = len(assignments)
    metrics = {}
    for split, ratio in RATIOS.items():
        counts = Counter(
            rows_by_id[identifier]["class_name"]
            for identifier, partition in assignments.items() if partition == split
        )
        size = counts.total()
        metrics[split] = {
            "records": size,
            "ratio": size / eligible,
            "target_ratio": ratio,
            "percentage_point_deviation": 100 * (size / eligible - ratio),
            "classes": {label: counts[label] for label in classes},
        }
    return {
        "source_records": len(rows),
        "eligible_records": eligible,
        "held_records": len(rows) - eligible,
        "source_class_counts": {label: source_counts[label] for label in classes},
        "held_class_counts": {label: hold_counts[label] for label in classes},
        "partitions": metrics,
    }


def _comparison_report(summary, moved_by_class, transitions):
    b_counts = summary["scenario_b"]["partitions"]
    c_counts = summary["scenario_c"]["partitions"]
    lines = [
        "# T004-F Scenario B vs Scenario C comparison",
        "",
        "**Scenario C status:** PROPOSAL ONLY; NOT APPROVED",
        "",
        "Scenario C treats the 12 existing `UNRESOLVED` candidate pairs as precautionary",
        "grouping constraints. This does not confirm equivalence, ancestry, or specimen identity.",
        "The original Scenario B manifest and human review records are unchanged.",
        "",
        f"- Scenario B manifest SHA-256: `{summary['inputs']['scenario_b_manifest_sha256']}`",
        f"- Scenario C manifest SHA-256: `{summary['manifest_sha256']}`",
        f"- Scenario C records moved from Scenario B: {summary['moved_records']:,}",
        f"- Scenario C eligible/held records: {summary['eligible_records']:,} / {summary['held_records']:,}",
        "",
        "## Partition size and ratio comparison",
        "",
        "| Partition | Scenario B | Scenario C | Scenario C ratio | Target | Deviation (pp) |",
        "|---|---:|---:|---:|---:|---:|",
    ]
    for split in RATIOS:
        b_size = b_counts[split]["records"]
        c = c_counts[split]
        lines.append(
            f"| {split} | {b_size:,} | {c['records']:,} | {c['ratio']:.3%} "
            f"| {c['target_ratio']:.0%} | {c['percentage_point_deviation']:+.3f} |"
        )
    lines.extend([
        "",
        "## Per-class counts and moved records",
        "",
        "| Class | Source | Held | B train | C train | B val | C val | B test | C test | Moved |",
        "|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|",
    ])
    for label in sorted(LABELS):
        lines.append(
            f"| {label} | {summary['source_class_counts'][label]:,} "
            f"| {summary['held_class_counts'][label]:,} "
            f"| {b_counts['train']['classes'][label]:,} | {c_counts['train']['classes'][label]:,} "
            f"| {b_counts['val']['classes'][label]:,} | {c_counts['val']['classes'][label]:,} "
            f"| {b_counts['test']['classes'][label]:,} | {c_counts['test']['classes'][label]:,} "
            f"| {moved_by_class[label]:,} |"
        )
    lines.extend([
        "",
        "## Record transitions",
        "",
        "| From Scenario B | To Scenario C | Moved records |",
        "|---|---|---:|",
    ])
    for (before, after), count in sorted(transitions.items()):
        lines.append(f"| {before} | {after} | {count:,} |")
    lines.extend([
        "",
        "Class counts and partition sizes are preserved from Scenario B. For each of the 12",
        "pair groups, the moved endpoint was balanced by a same-class singleton exchange.",
        "A deterministic local search minimized cross-partition counts over all 1,715 candidate",
        f"relationships; Scenario B had {summary['near_candidates']['scenario_b_cross_partition']:,}",
        f"and Scenario C has {summary['near_candidates']['scenario_c_cross_partition']:,}.",
        "The optimization is local, not globally optimal, and candidate crossings are not",
        "proof of leakage.",
        "",
        "Materialization and training remain unauthorized and were not performed.",
        "",
    ])
    return "\n".join(lines)


def _leakage_report(summary, exact_rows):
    candidates = summary["near_candidates"]
    lines = [
        "# T004-F Scenario C leakage-risk assessment",
        "",
        "**Assessment:** Scenario C is a conservative split proposal only. It is not approved,",
        "materialized, scientifically independent, or demonstrated leakage-free.",
        "",
        "## Inputs and precautionary grouping",
        "",
        f"- Audited image records: {summary['source_records']:,}; all raw image bytes matched",
        "  their SHA-256 values in the existing inventory.",
        f"- Scenario B manifest verified: `{summary['inputs']['scenario_b_manifest_sha256']}`.",
        f"- Approved reversible holds preserved unchanged: {summary['held_records']}.",
        "- The 12 T004-D decisions remain `UNRESOLVED`; Scenario C uses those 12 pair links",
        "  only as conservative grouping constraints. No reviewer decision or provenance claim",
        "  was created or changed.",
        "- Exact-byte SHA-256 groups were also kept within one assigned partition.",
        "",
        "## All near-duplicate candidates",
        "",
        "| Relationship status | Scenario B | Scenario C |",
        "|---|---:|---:|",
        f"| Cross-partition candidate | {candidates['scenario_b_cross_partition']:,} "
        f"| {candidates['scenario_c_cross_partition']:,} |",
        f"| Same-partition candidate | {candidates['scenario_b_same_partition']:,} "
        f"| {candidates['scenario_c_same_partition']:,} |",
        f"| Candidate with a held endpoint | {candidates['held_endpoint_pairs']:,} "
        f"| {candidates['held_endpoint_pairs']:,} |",
        f"| Total audited | {candidates['total']:,} | {candidates['total']:,} |",
        "",
        f"All {candidates['total']:,} records are listed in",
        "`T004F_SCENARIO_C_NEAR_DUPLICATE_AUDIT.csv`. The 12 constrained pairs were all",
        "cross-partition in Scenario B and are co-assigned in Scenario C. The remaining",
        f"{candidates['scenario_c_cross_partition']:,} cross-partition rows are unresolved",
        "screening candidates, not scientifically confirmed duplicates or evidence of leakage.",
        "",
        "## Exact duplicates and integrity",
        "",
        f"- Exact-byte duplicate groups: {summary['exact_duplicates']['groups']}.",
        f"- Records in exact-byte groups: {summary['exact_duplicates']['records']}.",
        f"- Cross-partition exact-SHA groups in Scenario B: "
        f"{summary['exact_duplicates']['scenario_b_cross_partition_groups']}.",
        f"- Cross-partition exact-SHA groups in Scenario C: "
        f"{summary['exact_duplicates']['scenario_c_cross_partition_groups']}.",
        f"- Scenario C record IDs appearing in multiple partitions: "
        f"{summary['integrity']['overlapping_record_ids']}.",
        f"- Scenario C exact SHA-256 values appearing in multiple partitions: "
        f"{summary['integrity']['cross_partition_exact_sha256_groups']}.",
        "",
        f"The {len(exact_rows)} duplicate groups and their held/partition assignments are",
        "listed in `T004F_SCENARIO_C_EXACT_DUPLICATE_AUDIT.csv`. Held records remain held;",
        "this proposal does not authorize applying exclusions or copying images.",
        "",
        "## Residual research risks",
        "",
        "- The dHash/name-screen candidate list is a review heuristic. Similarity does not prove",
        "  shared ancestry, and crops, rotations, color changes, or other transformations may",
        "  evade it.",
        "- Original-image lineage, plant/specimen identity, and publisher augmentation history",
        "  remain undocumented. Grouping the 12 uncertain pairs is precautionary, not a finding.",
        "- The internal test derives from the same publisher dataset and cannot establish",
        "  independent field generalization. No independent external field test set is documented.",
        "- Scenario C allocation and candidate-crossing minimization are deterministic and",
        "  class-stratified but heuristic; they do not prove group independence or global optimality.",
        "- Human approval of the Scenario C proposal, materialization authorization, and a separate",
        "  training go-ahead are absent. No materialization or training occurred.",
        "",
    ]
    return "\n".join(lines)


def create_proposal(workspace, output):
    workspace = workspace.resolve()
    output = output.resolve()
    if output.exists():
        raise FileExistsError(f"Refusing to overwrite an existing proposal bundle: {output}")
    if not output.parent.is_dir():
        raise FileNotFoundError(f"Proposal report directory does not exist: {output.parent}")
    inputs = _read_inputs(workspace)
    groups = connected_components(
        {identifier: image["sha256"] for identifier, image in inputs["image_by_id"].items()},
        inputs["pair_edges"],
    )
    assignments, optimization = repair_pair_assignments(
        inputs["b_rows"], groups, inputs["pair_rows"], inputs["candidate_edges"]
    )
    manifest_rows = _build_manifest(inputs, groups, assignments)
    partition_counts = _validate_assignments(inputs, groups, assignments, manifest_rows)
    near_rows = _near_rows(inputs, assignments)
    exact_rows = _exact_rows(inputs, assignments)
    held_ids = set(inputs["hold_by_id"])
    b_assignments = {
        identifier: row["partition"]
        for identifier, row in inputs["b_by_id"].items() if row["partition"]
    }
    b_partition_metrics = _partition_metrics(inputs["b_rows"], b_assignments)
    c_partition_metrics = _partition_metrics(inputs["b_rows"], assignments)
    moved = {
        identifier for identifier in assignments
        if assignments[identifier] != b_assignments[identifier]
    }
    moved_by_class = Counter(inputs["b_by_id"][identifier]["class_name"] for identifier in moved)
    transitions = Counter(
        (b_assignments[identifier], assignments[identifier]) for identifier in moved
    )
    b_status_counts = Counter(row["scenario_b_status"] for row in near_rows)
    c_status_counts = Counter(row["scenario_c_status"] for row in near_rows)
    exact_b_cross = sum(row["cross_partition_scenario_b"] == "1" for row in exact_rows)
    exact_c_cross = sum(row["cross_partition_scenario_c"] == "1" for row in exact_rows)
    if sum(counts.total() for counts in partition_counts.values()) != 10343:
        raise ValueError("Scenario C does not assign the expected 10,343 eligible images")
    if sum(moved_by_class.values()) != 24:
        raise ValueError("Expected 24 moved images from the 12 balanced pair-group repairs")
    if exact_b_cross != 0 or exact_c_cross != 0:
        raise ValueError("An exact-byte duplicate group crosses a proposed partition")

    manifest_sha_path_name = "T004F_SCENARIO_C_MANIFEST.csv"
    manifest_sha_name = "T004F_SCENARIO_C_MANIFEST.sha256"
    near_name = "T004F_SCENARIO_C_NEAR_DUPLICATE_AUDIT.csv"
    exact_name = "T004F_SCENARIO_C_EXACT_DUPLICATE_AUDIT.csv"
    comparison_name = "T004F_SCENARIO_C_COMPARISON.md"
    leakage_name = "T004F_SCENARIO_C_LEAKAGE_RISK_REPORT.md"
    summary_name = "T004F_SCENARIO_C_VERIFICATION_SUMMARY.json"

    with tempfile.TemporaryDirectory(prefix=".t004f-scenario-c-", dir=output.parent) as temp:
        temp_root = Path(temp)
        temp_manifest = temp_root / manifest_sha_path_name
        write_csv(temp_manifest, MANIFEST_FIELDS, manifest_rows)
        manifest_digest = sha256_file(temp_manifest)
        (temp_root / manifest_sha_name).write_text(
            f"{manifest_digest}  {manifest_sha_path_name}\n", encoding="ascii"
        )
        write_csv(temp_root / near_name, NEAR_FIELDS, near_rows)
        write_csv(temp_root / exact_name, EXACT_FIELDS, exact_rows)
        summary = {
            "scenario": "C",
            "status": "PROPOSAL_ONLY_NOT_APPROVED",
            "materialization": "NOT_AUTHORIZED_NOT_PERFORMED",
            "training": "NOT_AUTHORIZED_NOT_STARTED",
            "algorithm": (
                "Connected components over exact SHA-256 groups and the 12 unresolved "
                "precautionary pair links; deterministic same-class singleton balancing; "
                "local search minimizing crossings over all 1,715 candidates."
            ),
            "class_to_index": {label: index for index, label in enumerate(sorted(LABELS))},
            "inputs": {
                **inputs["input_hashes"],
                "scenario_b_manifest_sha256": inputs["input_hashes"][
                    SCENARIO_B_MANIFEST.as_posix()
                ],
            },
            "manifest_sha256": manifest_digest,
            "source_records": 10361,
            "eligible_records": 10343,
            "held_records": 18,
            "source_class_counts": c_partition_metrics["source_class_counts"],
            "held_class_counts": c_partition_metrics["held_class_counts"],
            "scenario_b": b_partition_metrics,
            "scenario_c": c_partition_metrics,
            "moved_records": len(moved),
            "moved_records_by_class": {label: moved_by_class[label] for label in sorted(LABELS)},
            "moved_record_transitions": {
                f"{before}->{after}": count
                for (before, after), count in sorted(transitions.items())
            },
            "precautionary_pairs": {
                "count": len(inputs["pair_rows"]),
                "decision": "UNRESOLVED",
                "scenario_b_cross_partition": sum(
                    bool(row["scenario_b_pair_id"])
                    and row["scenario_b_status"] == "CROSS_PARTITION_CANDIDATE"
                    for row in near_rows
                ),
                "scenario_c_cross_partition": sum(
                    bool(row["scenario_b_pair_id"])
                    and row["scenario_c_status"] == "CROSS_PARTITION_CANDIDATE"
                    for row in near_rows
                ),
                "scenario_c_same_partition": sum(
                    bool(row["scenario_b_pair_id"])
                    and row["scenario_c_status"] == "SAME_PARTITION_CANDIDATE"
                    for row in near_rows
                ),
            },
            "near_candidates": {
                "total": len(near_rows),
                "scenario_b_cross_partition": b_status_counts["CROSS_PARTITION_CANDIDATE"],
                "scenario_b_same_partition": b_status_counts["SAME_PARTITION_CANDIDATE"],
                "scenario_c_cross_partition": c_status_counts["CROSS_PARTITION_CANDIDATE"],
                "scenario_c_same_partition": c_status_counts["SAME_PARTITION_CANDIDATE"],
                "held_endpoint_pairs": c_status_counts["HYPOTHETICAL_HOLD_ENDPOINT"],
            },
            "exact_duplicates": {
                "groups": len(exact_rows),
                "records": sum(int(row["record_count"]) for row in exact_rows),
                "scenario_b_cross_partition_groups": exact_b_cross,
                "scenario_c_cross_partition_groups": exact_c_cross,
            },
            "integrity": {
                "overlapping_record_ids": 0,
                "cross_partition_exact_sha256_groups": exact_c_cross,
                "cross_partition_connected_components": 0,
                "all_10361_raw_image_checksums_verified": True,
                "all_1715_candidate_relationships_audited": len(near_rows) == 1715,
                "all_18_holds_preserved": len(held_ids) == 18,
            },
            "partition_assignment_counts": {
                split: dict(sorted(counts.items()))
                for split, counts in partition_counts.items()
            },
            "optimization": {
                "scenario_b_crossings": optimization["scenario_b_candidate_crossings"],
                "scenario_c_crossings": optimization["scenario_c_candidate_crossings"],
                "pair_groups_assigned_together": 12,
                "balancing_records_moved": 12,
            },
            "artifact_sha256": {
                manifest_sha_path_name: manifest_digest,
                near_name: sha256_file(temp_root / near_name),
                exact_name: sha256_file(temp_root / exact_name),
            },
        }
        write_json(temp_root / summary_name, summary)
        (temp_root / comparison_name).write_text(
            _comparison_report(summary, moved_by_class, transitions), encoding="utf-8"
        )
        (temp_root / leakage_name).write_text(
            _leakage_report(summary, exact_rows), encoding="utf-8"
        )
        temp_output = temp_root / "bundle"
        temp_output.mkdir()
        for path in temp_root.iterdir():
            if path != temp_output:
                shutil.move(str(path), str(temp_output / path.name))
        temp_output.rename(output)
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
    output = args.output if args.output.is_absolute() else workspace / REPORT_ROOT / args.output
    if args.output.is_absolute():
        output = args.output
    result = create_proposal(workspace, output)
    print(json.dumps(result, indent=2, sort_keys=True))


if __name__ == "__main__":
    main()
