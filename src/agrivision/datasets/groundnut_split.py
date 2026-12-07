"""Build a provisional Groundnut split and materialize only an approved proposal."""

import argparse
import csv
import hashlib
import json
import os
import random
import shutil
from collections import Counter, defaultdict
from pathlib import Path
from tempfile import NamedTemporaryFile, TemporaryDirectory

from agrivision.datasets.groundnut_audit import LABELS, write_json
from agrivision.datasets.groundnut_review import AUDIT, BASE_FILES, SOURCE, execute, read_jsonl, record_id
from agrivision.datasets.quality import SourceImage
from agrivision.utils.artifacts import safe_path, sha256_file

SEED = 42
RATIOS = {"train": 0.70, "val": 0.15, "test": 0.15}
PREFIX = "t004_"
PROPOSAL = PREFIX + "partition_proposal.json"
MANIFEST = PREFIX + "partition_manifest.csv"
POLICY = PREFIX + "exclusion_policy.json"
INTEGRITY = PREFIX + "split_integrity.json"
RISKS = PREFIX + "unresolved_candidates.csv"
FILES = (PROPOSAL, MANIFEST, POLICY, INTEGRITY, RISKS)
STATES = ("PENDING_REVIEW", "APPROVED_EXCLUSION", "APPROVED_RETENTION", "UNRESOLVED_CONFLICT")
FIELDS = (
    "record_id", "source_file", "class_name", "publisher_split", "sha256",
    "candidate_family_id", "partition", "scenario_status", "output_path",
)


def read_csv(path):
    with path.open(encoding="utf-8", newline="") as stream:
        return list(csv.DictReader(stream))


def write_csv(path, fields, rows):
    with path.open("x", encoding="utf-8", newline="") as stream:
        writer = csv.DictWriter(stream, fieldnames=fields, lineterminator="\n")
        writer.writeheader()
        writer.writerows(rows)


def json_from(path):
    return json.loads(path.read_text(encoding="utf-8"))


def grouped(images, reviewed_links):
    parents = {identifier: identifier for identifier in images}

    def find(identifier):
        while identifier != parents[identifier]:
            parents[identifier] = parents[parents[identifier]]
            identifier = parents[identifier]
        return identifier

    def join(a, b):
        a, b = sorted((find(a), find(b)))
        parents[b] = a

    digests = {}
    for identifier, image in images.items():
        join(identifier, digests.setdefault(image.sha256, identifier))
    for link in reviewed_links:
        if (link["kind"] not in {"VERIFIED_EQUIVALENT", "REVIEWED_TRANSFORMATION", "VERIFIED_SOURCE_PROVENANCE"}
                or not link["reviewer"].strip() or not link["evidence"].strip()
                or link["record_a"] == link["record_b"]):
            raise ValueError("Grouping relationships require a reviewer and traceable evidence")
        join(link["record_a"], link["record_b"])
    return {identifier: find(identifier) for identifier in images}


def allocate(images, families, held):
    members = defaultdict(list)
    for identifier in sorted(images.keys() - held):
        members[families[identifier]].append(identifier)
    labels = {family: Counter(images[identifier].class_name for identifier in group)
              for family, group in members.items()}
    totals = Counter(images[identifier].class_name for group in members.values() for identifier in group)
    if not totals:
        raise ValueError("No eligible records")
    order = sorted(members)
    random.Random(SEED).shuffle(order)
    order.sort(key=lambda family: (-len(members[family]), min(totals[label] for label in labels[family])))
    counts = {split: Counter() for split in RATIOS}
    assigned = {}
    size = sum(totals.values())

    def cost(split, group):
        ratio = RATIOS[split]
        part = counts[split]
        group_size = sum(group.values())
        global_delta = group_size * (2 * (part.total() - size * ratio) + group_size) / (size * ratio)
        class_delta = sum(
            count * (2 * (part[label] - totals[label] * ratio) + count) / (totals[label] * ratio)
            for label, count in group.items()
        )
        return global_delta + class_delta

    for family in order:
        group = labels[family]
        partition = min(RATIOS, key=lambda split: cost(split, group))
        counts[partition].update(group)
        assigned.update((identifier, partition) for identifier in members[family])
    return assigned, counts


def partition_rows(images, families, assignments):
    for identifier, row in sorted(images.items()):
        partition = assignments.get(identifier, "")
        extension = "." + row.source_file.rsplit(".", 1)[1].lower()
        yield {
            "record_id": identifier, "source_file": row.source_file,
            "class_name": row.class_name, "publisher_split": row.publisher_split,
            "sha256": row.sha256, "candidate_family_id": families[identifier],
            "partition": partition, "scenario_status": "ELIGIBLE" if partition else "HYPOTHETICAL_HOLD",
            "output_path": f"{partition}/{row.class_name}/{identifier}{extension}" if partition else "",
        }


def unresolved_rows(candidates, images, families, assignments):
    by_path = {row.source_file: identifier for identifier, row in images.items()}
    reviews = []
    for pair in candidates:
        a, b = (by_path[pair[f"source_file_{side}"]] for side in ("a", "b"))
        if families[a] == families[b]:
            continue
        split_a, split_b = assignments.get(a, ""), assignments.get(b, "")
        if not split_a or not split_b:
            status = "HYPOTHETICAL_HOLD_ENDPOINT"
        else:
            status = "CROSS_SPLIT" if split_a != split_b else "SAME_SPLIT"
        reviews.append({
            "record_a": a, "record_b": b, "source_a": images[a].source_file,
            "source_b": images[b].source_file, "partition_a": split_a, "partition_b": split_b,
            "hamming_distance": pair["hamming_distance"],
            "cross_label": pair["cross_label"], "status": status,
        })
    return reviews


def validate_rows(rows):
    ids = set()
    paths = set()
    groups = {}
    exact = {}
    counts = {split: Counter() for split in RATIOS}
    for row in rows:
        identifier, partition = row["record_id"], row["partition"]
        source, label, digest = row["source_file"], row["class_name"], row["sha256"]
        if (identifier in ids or identifier != record_id(source) or label not in LABELS
                or source.split("/")[2:3] != [label]
                or len(digest) != 64 or any(char not in "0123456789abcdef" for char in digest)):
            raise ValueError("Invalid or overlapping record ID, label or checksum")
        ids.add(identifier)
        if not partition:
            if row["scenario_status"] != "HYPOTHETICAL_HOLD" or row["output_path"]:
                raise ValueError("Invalid held record")
            continue
        if partition not in RATIOS or row["scenario_status"] != "ELIGIBLE":
            raise ValueError("Invalid eligible record")
        extension = "." + source.rsplit(".", 1)[1].lower()
        target = f"{partition}/{label}/{identifier}{extension}"
        if target != row["output_path"] or target.casefold() in paths:
            raise ValueError("Output filename collision or invalid output path")
        paths.add(target.casefold())
        if (groups.setdefault(row["candidate_family_id"], partition) != partition
                or exact.setdefault(digest, partition) != partition):
            raise ValueError("A verified family or exact duplicate crosses partitions")
        counts[partition][label] += 1
    return counts, groups


def plan(audit, output, input_hashes, reviewed_links=()):
    records = (SourceImage(**row) for row in read_jsonl(audit / "images.jsonl"))
    images = {record_id(row.source_file): row for row in records}
    proposals = read_jsonl(audit / "proposed_exclusions.jsonl")
    held = {row["record_id"] for row in proposals}
    if (not held <= images.keys() or len(held) != len(proposals)
            or any(row["decision_status"] != "PROPOSED" for row in proposals)):
        raise ValueError("Unexpected T003 proposal state")
    families = grouped(images, reviewed_links)
    assignments, _ = allocate(images, families, held)
    rows = list(partition_rows(images, families, assignments))
    counts, groups = validate_rows(rows)
    if any(set(part) != set(LABELS) for part in counts.values()):
        raise ValueError("At least one source label is missing from a partition")
    candidates = read_csv(audit / "near_duplicate_candidates.csv")
    unresolved = unresolved_rows(candidates, images, families, assignments)
    output.mkdir()
    write_csv(output / MANIFEST, FIELDS, rows)
    write_csv(output / RISKS, (
        "record_a", "record_b", "source_a", "source_b", "partition_a", "partition_b",
        "hamming_distance", "cross_label", "status",
    ), unresolved)
    write_json(output / POLICY, {
        "schema_version": 1, "states": STATES,
        "scenario": "HYPOTHETICAL_HOLD_ALL_T003_PROPOSALS", "approved": False,
        "records": [{
            **proposal,
            "decision_state": "UNRESOLVED_CONFLICT" if proposal["reason"] == "cross_label_conflict" else "PENDING_REVIEW",
            "human_decision": None, "scenario_handling": "HOLD_IF_APPROVED",
        } for proposal in sorted(proposals, key=lambda row: row["record_id"])],
    })
    sizes = {partition: count.total() for partition, count in counts.items()}
    eligible = sum(sizes.values())
    integrity = {
        "cross_split_verified_groups": 0, "cross_split_exact_sha256_groups": 0,
        "overlapping_record_ids": 0, "verified_group_counts": dict(Counter(groups.values())),
        "reviewed_relationships": list(reviewed_links),
        "near_pairs_input": len(candidates), "near_pairs_resolved_by_verified_groups": len(candidates) - len(unresolved),
        "unresolved_candidate_counts": dict(Counter(row["status"] for row in unresolved)),
    }
    write_json(output / INTEGRITY, integrity)
    write_json(output / PROPOSAL, {
        "schema_version": 1, "status": "PROVISIONAL_UNAPPROVED", "seed": SEED,
        "algorithm": "seeded group ordering with greedy target-normalized class and global squared-error allocation",
        "input_sha256": input_hashes, "artifact_sha256": {
            name: sha256_file(output / name) for name in FILES if name != PROPOSAL
        },
        "source_records": len(images), "hypothetical_held": len(held), "hypothetical_eligible": eligible,
        "ratios_target": RATIOS, "class_to_index": {label: index for index, label in enumerate(sorted(LABELS))},
        "partitions": {split: {
            "records": sizes[split], "ratio": sizes[split] / eligible,
            "percentage_point_deviation": 100 * (sizes[split] / eligible - RATIOS[split]),
            "classes": dict(sorted(counts[split].items())),
            "groups": integrity["verified_group_counts"][split],
        } for split in RATIOS},
        "publisher_split_source_counts": dict(Counter(row.publisher_split for row in images.values())),
        "internal_test": "Provisional holdout from the same publisher dataset",
    })


def verify_and_plan(workspace, output, reviewed_relationships=None):
    if output.exists():
        raise FileExistsError(output)
    audit = workspace / AUDIT
    with TemporaryDirectory(dir=output.parent) as temporary:
        temp = Path(temporary)
        reviewed = execute(workspace, temp / "t003")
        prior = {
            "proposed_exclusions.jsonl": audit / "proposed_exclusions.jsonl",
            "T003_LABEL_REVIEW.csv": workspace / "reports/groundnut/T003_LABEL_REVIEW.csv",
            "T003_DISPUTED_EXAMPLES.png": workspace / "reports/groundnut/T003_DISPUTED_EXAMPLES.png",
        }
        if {name: sha256_file(path) for name, path in prior.items()} != reviewed["reproduced_sha256"]:
            raise ValueError("T003 review artifacts differ from verified evidence")
        hashes = {f"{AUDIT}/{name}": sha256_file(audit / name) for name in sorted(BASE_FILES)}
        hashes.update({path.relative_to(workspace).as_posix(): sha256_file(path) for path in prior.values()})
        provenance = json_from(audit / "source_provenance.json")["archive"]
        hashes[f"data/archives/{provenance['filename']}"] = provenance["sha256"]
        links = ()
        if reviewed_relationships is not None:
            relationship_data = reviewed_relationships.read_bytes()
            links = json.loads(relationship_data)
            hashes["reviewed_relationships.json"] = hashlib.sha256(relationship_data).hexdigest()
        first, second = temp / "first", temp / "repeat"
        plan(audit, first, hashes, links)
        plan(audit, second, hashes, links)
        artifact_hashes = {name: sha256_file(first / name) for name in FILES}
        if artifact_hashes != {name: sha256_file(second / name) for name in FILES}:
            raise ValueError("T004 repeat generation produced different output")
        if output.exists():
            raise FileExistsError(output)
        # Create the destination with normal parent permissions before copying.
        output.mkdir()
        for name in FILES:
            with (output / name).open("xb") as stream, (first / name).open("rb") as source:
                shutil.copyfileobj(source, stream)
        return artifact_hashes


def require_approval(bundle, approval, explicit, approval_sha256=None):
    if not explicit or approval is None:
        raise PermissionError("Materialization needs --approve-materialization and a separate approval file")
    approval_bytes = approval.read_bytes()
    proposal_path, policy_path = bundle / PROPOSAL, bundle / POLICY
    proposal = json_from(proposal_path)
    scenario = proposal.get("scenario")
    if scenario != "B":
        raise PermissionError(
            "The Scenario B materializer accepts only Scenario B; use a scenario-specific gate"
        )
    if not approval_sha256:
        raise PermissionError("Scenario B requires a separately supplied approval document SHA-256")
    if hashlib.sha256(approval_bytes).hexdigest() != approval_sha256:
        raise PermissionError("Approval document SHA-256 does not match")
    decision = json.loads(approval_bytes)
    if not isinstance(decision, dict):
        raise PermissionError("Scenario B approval document must be a JSON object")
    if (
        decision.get("scenario") != "B"
        or decision.get("manifest_sha256") != proposal.get("scenario_manifest_sha256")
        or decision.get("manifest_sha256") != sha256_file(bundle / MANIFEST)
    ):
        raise PermissionError("Approval must select Scenario B and its exact manifest hash")
    if (not isinstance(decision.get("reviewer"), str)
            or not decision["reviewer"].strip()
            or decision.get("proposal_sha256") != sha256_file(proposal_path)
            or decision.get("policy_sha256") != sha256_file(policy_path)):
        raise PermissionError("Approval must name a reviewer and match the exact proposal and policy hashes")
    if proposal.get("status") != "PROVISIONAL_UNAPPROVED":
        raise ValueError("Unexpected proposal status")
    hashes = proposal["artifact_sha256"]
    if set(hashes) != set(FILES) - {PROPOSAL} or any(
        sha256_file(bundle / name) != digest for name, digest in hashes.items()
    ):
        raise ValueError("Partition bundle checksums do not match")
    policy = json_from(policy_path)
    expected = {item["record_id"]: "APPROVED_EXCLUSION" for item in policy["records"]}
    if decision.get("materialization") != "APPROVED" or decision.get("record_decisions") != expected:
        raise PermissionError("All scenario holds and the partition proposal require explicit approval")
    return set(expected)


def copy_verified(source, target, digest):
    if target.is_symlink() or target.is_junction():
        raise ValueError(f"Unexpected destination link: {target}")
    if target.exists():
        if not target.is_file() or sha256_file(target) != digest:
            raise FileExistsError(f"Filename collision or checksum mismatch: {target}")
        return
    target.parent.mkdir(parents=True, exist_ok=True)
    with NamedTemporaryFile(dir=target.parent, delete_on_close=False) as temporary:
        with source.open("rb") as stream:
            shutil.copyfileobj(stream, temporary, 128 * 1024)
        temporary.close()
        temporary_path = Path(temporary.name)
        if sha256_file(temporary_path) != digest:
            raise ValueError("Source changed during copy")
        os.link(temporary_path, target)


def materialization_plan(rows, held, expected_counts=None):
    counts, _ = validate_rows(rows)
    if {row["record_id"] for row in rows if not row["partition"]} != held:
        raise ValueError("Manifest holds do not match the approved policy")
    if expected_counts is not None and counts != expected_counts:
        raise ValueError("Manifest count or class folder differs from the reviewed proposal")
    return counts, sorted(
        (row for row in rows if row["partition"]), key=lambda row: row["output_path"]
    )


def materialize(workspace, bundle, approval=None, explicit=False, approval_sha256=None):
    held = require_approval(bundle, approval, explicit, approval_sha256)
    proposal = json_from(bundle / PROPOSAL)
    expected_counts = None
    if proposal.get("scenario") == "B":
        expected_counts = {split: proposal["partitions"][split]["classes"] for split in RATIOS}
    _, rows = materialization_plan(read_csv(bundle / MANIFEST), held, expected_counts)
    source = workspace / SOURCE
    destination = workspace / "data/processed/classification/groundnut"
    if destination.is_symlink() or destination.is_junction():
        raise ValueError("Materialization root cannot be a link")
    files = []
    for row in rows:
        origin = safe_path(source, row["source_file"])
        if sha256_file(origin) != row["sha256"]:
            raise ValueError(f"Source checksum mismatch: {row['source_file']}")
        files.append((origin, safe_path(destination, row["output_path"]), row["sha256"]))
    expected = {target for _, target, _ in files}
    expected_folders = {parent for path in expected for parent in path.parents
                        if parent.is_relative_to(destination) and parent != destination}
    for path in destination.rglob("*"):
        if (path.is_symlink() or path.is_junction()
                or (path.is_dir() and path not in expected_folders)
                or (path.is_file() and path not in expected)):
            raise ValueError(f"Unexpected file, folder or link in materialization tree: {path}")
    for origin, target, digest in files:
        copy_verified(origin, target, digest)
    actual = {path for path in destination.rglob("*") if path.is_file()}
    actual_folders = {path for path in destination.rglob("*") if path.is_dir()}
    if actual != expected or actual_folders != expected_folders:
        raise ValueError("Materialized directory layout or file counts are incomplete")
    return len(files)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("mode", choices=("dry-run", "materialize"))
    parser.add_argument("--scenario", choices=("B", "G"), default="B")
    parser.add_argument("--workspace", type=Path, default=Path.cwd())
    parser.add_argument("--bundle", type=Path, required=True)
    parser.add_argument("--reviewed-relationships", type=Path)
    parser.add_argument("--pair-review", type=Path)
    parser.add_argument("--approval", type=Path)
    parser.add_argument("--approval-sha256")
    parser.add_argument("--approve-materialization", action="store_true")
    args = parser.parse_args()
    workspace = args.workspace.resolve()
    bundle = args.bundle.resolve()
    if args.scenario == "G":
        from agrivision.datasets.groundnut_scenario_g_gate import (
            materialize_scenario_g,
            validate_g_pair_review,
            validate_scenario_g_bundle,
        )

        if args.mode == "dry-run":
            context = validate_scenario_g_bundle(workspace, bundle)
            validate_g_pair_review(context)
            result = {
                "scenario": "G",
                "manifest_sha256": context["artifact_sha256"]["manifest"],
                "source_records": len(context["rows"]),
                "assigned_records": sum(bool(row["partition"]) for row in context["rows"]),
                "held_records": len(context["held_ids"]),
                "candidate_relationships": context["summary"]["near_candidates"]["total"],
                "status": "VALIDATION_ONLY_NO_MATERIALIZATION",
            }
        else:
            result = materialize_scenario_g(
                workspace,
                args.approval,
                args.approval_sha256,
                args.pair_review,
                bundle,
                args.approve_materialization,
            )
    elif args.mode == "dry-run":
        result = verify_and_plan(workspace, bundle, args.reviewed_relationships)
    else:
        result = {"images": materialize(workspace, bundle,
                                        args.approval, args.approve_materialization,
                                        args.approval_sha256)}
    print(json.dumps(result, indent=2, sort_keys=True))


if __name__ == "__main__":
    main()
