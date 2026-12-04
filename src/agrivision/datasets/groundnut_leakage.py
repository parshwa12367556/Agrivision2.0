"""Review Groundnut split risks and compare two unapproved partition scenarios."""

import argparse
import json
import random
from collections import Counter, defaultdict
from pathlib import Path
from tempfile import TemporaryDirectory

from PIL import Image, ImageDraw, ImageOps

from agrivision.datasets.groundnut_review import filename_hint, read_jsonl
from agrivision.datasets.groundnut_split import (
    AUDIT, FIELDS, INTEGRITY, LABELS, MANIFEST, POLICY, PROPOSAL, RATIOS, RISKS, SOURCE,
    grouped, json_from, read_csv, record_id, validate_rows, write_csv, write_json,
)
from agrivision.datasets.quality import SourceImage
from agrivision.utils.artifacts import safe_path, sha256_file

PINNED = {
    POLICY: "b8b52343828de82c4a6bfa1725bb673d9e44321ee489258bfc2c6c26d4154a42",
    MANIFEST: "962be86b69daa8e5f8357604a132c941f1a22e39df08be216a6360af8fc30a40",
    PROPOSAL: "80bc194b8e5628841c5401898e2870c1806151b7bed37c6a2e14a60e757f5162",
    INTEGRITY: "a3f3822b00a9f7d936f830965cc3760da7ead0d72463b4e80e8a9035d7fa23c5",
    RISKS: "dffdd867e2745efe39588c986ba3389bb37aed2e03e4c7d13344e621fd2e2ce7",
}
DECISIONS = ("CONFIRMED_EQUIVALENT", "CONFIRMED_DISTINCT", "UNRESOLVED")
REVIEW_FIELDS = {
    "human_decision": "", "evidence_notes": "", "reviewer": "", "review_date": "",
}
SEED = 42


def validate_decision(value):
    if value and value not in DECISIONS:
        raise ValueError(f"Invalid review decision: {value}")


def verify_hashes(root, digests):
    for name, expected in digests.items():
        if sha256_file(safe_path(root, name)) != expected:
            raise ValueError(f"Input SHA-256 mismatch: {name}")


def risk_status(a, b):
    if not a or not b:
        return "HYPOTHETICAL_HOLD_ENDPOINT"
    return "CROSS_SPLIT" if a != b else "SAME_SPLIT"


def characterize(candidate, a, b):
    distance = (int(a.dhash, 16) ^ int(b.dhash, 16)).bit_count()
    if distance != int(candidate["hamming_distance"]) or a.sha256 == b.sha256 or not 0 <= distance <= 5:
        raise ValueError("Inconsistent near-duplicate evidence")
    name_a, name_b = (item.source_file.rsplit("/", 1)[-1] for item in (a, b))
    prefix_a, prefix_b = filename_hint(a.source_file), filename_hint(b.source_file)
    shared_prefix = bool(prefix_a and prefix_a == prefix_b)
    if name_a.casefold() == name_b.casefold():
        relationship = "SAME_FILENAME"
    else:
        relationship = "SHARED_PATTERN_PREFIX" if shared_prefix else "NO_SHARED_PATTERN"
    screen = distance <= 2 and shared_prefix and (a.width, a.height) == (b.width, b.height)
    conflict = candidate["cross_label"] == "1"
    priority = 1 if conflict else 2 if screen else 3
    return priority, distance, relationship, screen


def load_inputs(workspace):
    audit = workspace / AUDIT
    verify_hashes(audit, PINNED)
    proposal = json_from(audit / PROPOSAL)
    if (proposal["status"] != "PROVISIONAL_UNAPPROVED"
            or proposal["artifact_sha256"] != {name: digest for name, digest in PINNED.items() if name != PROPOSAL}):
        raise ValueError("T004 proposal artifact hashes or approval state differ")
    verify_hashes(workspace, proposal["input_sha256"])
    rows = read_csv(audit / MANIFEST)
    counts, _ = validate_rows(rows)
    raw = read_jsonl(audit / "images.jsonl")
    images = {record_id(row["source_file"]): SourceImage(**row) for row in raw}
    links = json_from(audit / INTEGRITY)["reviewed_relationships"]
    families = grouped(images, links)
    by_id = {row["record_id"]: row for row in rows}
    if (len(raw) != len(images) or images.keys() != by_id.keys()
            or set(image.class_name for image in images.values()) != set(LABELS)):
        raise ValueError("Source manifest disagrees with the partition inventory")
    for identifier, image in images.items():
        row = by_id[identifier]
        if ((row["source_file"], row["class_name"], row["publisher_split"], row["sha256"])
                != (image.source_file, image.class_name, image.publisher_split, image.sha256)
                or row["candidate_family_id"] != families[identifier]):
            raise ValueError(f"Partition record differs from verified source: {identifier}")
    if any(dict(counts[split]) != proposal["partitions"][split]["classes"] for split in RATIOS):
        raise ValueError("Partition class distribution differs from the proposal")

    holds = read_jsonl(audit / "proposed_exclusions.jsonl")
    policy = json_from(audit / POLICY)
    policy_by_id = {row["record_id"]: row for row in policy["records"]}
    if (policy["approved"] or len(policy_by_id) != len(holds) or len(policy_by_id) != len(policy["records"])
            or policy_by_id.keys() != {row["record_id"] for row in rows if not row["partition"]}):
        raise ValueError("T003 holds and T004 policy differ")
    for row in holds:
        applied = policy_by_id[row["record_id"]]
        if (row["decision_status"] != "PROPOSED" or applied["human_decision"] is not None
                or any(applied.get(key) != value for key, value in row.items())):
            raise ValueError("Unexpected automatic approval or edited T003 evidence")

    original_pairs = read_csv(audit / "near_duplicate_candidates.csv")
    pair_keys = {(record_id(x["source_file_a"]), record_id(x["source_file_b"])): x for x in original_pairs}
    digest_classes = defaultdict(set)
    for image in images.values():
        digest_classes[image.sha256].add(image.class_name)
    pairs = read_csv(audit / RISKS)
    verified = {}
    for pair in pairs:
        a_id, b_id = pair["record_a"], pair["record_b"]
        a, b = images[a_id], images[b_id]
        a_split, b_split = by_id[a_id]["partition"], by_id[b_id]["partition"]
        original = pair_keys[a_id, b_id]
        conflict = str(int(len(digest_classes[a.sha256] | digest_classes[b.sha256]) > 1))
        if ((a_id, b_id) in verified or families[a_id] == families[b_id]
                or (a.source_file, b.source_file, a_split, b_split, risk_status(a_split, b_split), conflict)
                != (pair["source_a"], pair["source_b"], pair["partition_a"], pair["partition_b"],
                    pair["status"], pair["cross_label"])
                or (a.sha256, b.sha256, pair["hamming_distance"], pair["cross_label"])
                != (original["sha256_a"], original["sha256_b"], original["hamming_distance"], original["cross_label"])):
            raise ValueError("T004 candidate does not match the source evidence and original assignments")
        verified[a_id, b_id] = characterize(pair, a, b)
    expected = {key for key in pair_keys if families[key[0]] != families[key[1]]}
    if len(pair_keys) != len(original_pairs) or verified.keys() != expected:
        raise ValueError("Unresolved candidate coverage differs from T002")
    if dict(Counter(pair["status"] for pair in pairs)) != json_from(audit / INTEGRITY)["unresolved_candidate_counts"]:
        raise ValueError("Candidate counts differ from the integrity report")
    return rows, images, holds, pairs, verified


def revise(rows, pairs, evidence):
    """Use deterministic same-label-signature group swaps, preserving class counts."""
    membership = defaultdict(list)
    family_for = {}
    positions = {}
    for row in rows:
        if not row["partition"]:
            continue
        family = row["candidate_family_id"]
        membership[family].append(row["class_name"])
        family_for[row["record_id"]] = family
        positions[family] = row["partition"]

    edges = defaultdict(dict)
    for pair in pairs:
        a_id, b_id = pair["record_a"], pair["record_b"]
        if a_id not in family_for or b_id not in family_for:
            continue
        a, b = family_for[a_id], family_for[b_id]
        weight = {1: 8, 2: 4, 3: 1}[evidence[a_id, b_id][0]]
        old_weight, old_count = edges[a].get(b, (0, 0))
        edges[a][b] = edges[b][a] = (old_weight + weight, old_count + 1)

    signature = {family: tuple(sorted(labels)) for family, labels in membership.items()}
    neighbors_by_signature = defaultdict(list)
    neutral_by_signature = defaultdict(list)
    for family in sorted(membership):
        pool = neighbors_by_signature if family in edges else neutral_by_signature
        pool[signature[family]].append(family)

    def delta(a, b):
        current_a, current_b = positions[a], positions[b]
        cost, count = 0, 0
        for root, other, old_split, new_split in ((a, b, current_a, current_b),
                                                  (b, a, current_b, current_a)):
            for adjacent, (weight, quantity) in edges.get(root, {}).items():
                if adjacent == other:
                    continue
                change = int(positions[adjacent] != new_split) - int(positions[adjacent] != old_split)
                cost += change * weight
                count += change * quantity
        return cost, count

    order = sorted(edges)
    random.Random(SEED).shuffle(order)
    swaps = 0
    for _ in range(8):
        previous = swaps
        # Neutral families with matching label multiplicities are interchangeable for the objective.
        neutral = defaultdict(list)
        for sig, members in neutral_by_signature.items():
            for member in members:
                bucket = neutral[sig, positions[member]]
                if len(bucket) < 2:
                    bucket.append(member)
        for a in order:
            sig = signature[a]
            candidates = neighbors_by_signature[sig] + [
                family for split in RATIOS for family in neutral[sig, split]
                if positions[family] == split
            ]
            best = None
            for b in candidates:
                if positions[a] == positions[b]:
                    continue
                cost, count = delta(a, b)
                if cost < 0 and count <= 0 and (best is None or (cost, count, b) < best):
                    best = (cost, count, b)
            if best is not None:
                b = best[2]
                positions[a], positions[b] = positions[b], positions[a]
                swaps += 1
        if previous == swaps:
            break
    replaced = []
    for row in rows:
        split = positions.get(row["candidate_family_id"], "") if row["partition"] else ""
        output_path = row["output_path"].partition("/")[2]
        replaced.append({**row, "partition": split, "output_path": f"{split}/{output_path}" if split else ""})
    if validate_rows(rows)[0] != validate_rows(replaced)[0]:
        raise ValueError("Risk reduction changed class distribution")
    return replaced, swaps


def review_rows(pairs, images, evidence, revised):
    all_rows = []
    for candidate in pairs:
        a_id, b_id = candidate["record_a"], candidate["record_b"]
        a, b = images[a_id], images[b_id]
        priority, distance, filename_relation, screen = evidence[a_id, b_id]
        a_new, b_new = revised[a_id], revised[b_id]
        row = {
            "priority": priority,
            "evidence_class": "SUSPICIOUS_HEURISTIC" if priority <= 2 else "UNCERTAIN",
            "hamming_distance": distance, "filename_relationship": filename_relation,
            "augmentation_evidence": "UNVERIFIED_FILENAME_AND_DHASH_HINT" if screen else "NO_VERIFIED_ANCESTRY",
            "cross_label_evidence": candidate["cross_label"],
            "status_a_original": candidate["status"], "status_b_revised": risk_status(a_new, b_new),
            "record_a": a_id, "source_a": a.source_file, "class_a": a.class_name,
            "publisher_partition_a": a.publisher_split, "original_partition_a": candidate["partition_a"],
            "revised_partition_a": a_new,
            "record_b": b_id, "source_b": b.source_file, "class_b": b.class_name,
            "publisher_partition_b": b.publisher_split, "original_partition_b": candidate["partition_b"],
            "revised_partition_b": b_new,
            **REVIEW_FIELDS,
        }
        validate_decision(row["human_decision"])
        all_rows.append(row)
    return sorted(all_rows, key=lambda row: (row["priority"], row["hamming_distance"],
                                              row["record_a"], row["record_b"]))


def exclusion_rows(holds, images, rows):
    by_digest = defaultdict(list)
    by_id = {row["record_id"]: row for row in rows}
    for identifier, image in images.items():
        by_digest[image.sha256].append(identifier)
    for item in sorted(holds, key=lambda row: row["record_id"]):
        identifier = item["record_id"]
        image = images[identifier]
        members = sorted(by_digest[image.sha256])
        if len(members) < 2:
            raise ValueError("Proposed hold lacks an exact duplicate")
        conflict = len({images[key].class_name for key in members}) > 1
        retained = [] if conflict else [key for key in members if by_id[key]["partition"]]
        if (item["reason"] != ("cross_label_conflict" if conflict else "confirmed_byte_duplicate")
                or (not conflict and len(retained) != 1)):
            raise ValueError("T003 hold reason or retained-copy evidence differs")
        if conflict and any(by_id[key]["partition"] for key in members):
            raise ValueError("A conflicting exact group member is missing its hypothetical hold")
        yield {
            "record_id": identifier, "source_image_path": image.source_file,
            "publisher_class": image.class_name, "publisher_partition": image.publisher_split,
            "sha256": image.sha256, "evidence_references": ";".join(item["evidence_references"]),
            "exact_group_record_ids": ";".join(members),
            "exact_group_labels": ";".join(sorted({images[key].class_name for key in members})),
            "recommended_action": "QUARANTINE_ENTIRE_GROUP_PENDING_AUTHORITATIVE_CORRECTION" if conflict
                                  else "HOLD_REDUNDANT_COPY_PENDING_APPROVAL",
            "proposed_retained_id": retained[0] if retained else "",
            "proposed_retained_filename": images[retained[0]].source_file if retained else "",
            "status": "PENDING", "human_approval": "", "evidence_notes": "", "reviewer": "", "review_date": "",
        }


def contact_sheets(workspace, output, pairs, images):
    # Keep the review package small and retain the full priority order in the CSV.
    selected = [row for row in pairs if row["priority"] <= 2][:24]
    sheets = []
    for offset in range(0, len(selected), 6):
        batch = selected[offset:offset + 6]
        canvas = Image.new("RGB", (760, 182 * len(batch)), "white")
        draw = ImageDraw.Draw(canvas)
        for index, row in enumerate(batch):
            y = 182 * index
            draw.text((8, y + 2), f"Rank {offset + index + 1} | priority {row['priority']} | dHash distance {row['hamming_distance']}", fill="black")
            for column, side in enumerate(("a", "b")):
                identifier = row[f"record_{side}"]
                original = images[identifier]
                path = safe_path(workspace / SOURCE, original.source_file)
                if sha256_file(path) != original.sha256:
                    raise ValueError(f"Contact sheet source checksum changed: {path}")
                x = 8 + 380 * column
                with Image.open(path) as image:
                    thumb = ImageOps.contain(image.convert("RGB"), (112, 112))
                    canvas.paste(thumb, (x, y + 18))
                draw.text((x, y + 132), f"{original.class_name} | {row[f'original_partition_{side}']} to {row[f'revised_partition_{side}']}", fill="black")
                draw.text((x, y + 146), path.name, fill="black")
                draw.text((x, y + 160), identifier[13:33], fill="black")
        name = f"T004B_CONTACT_{len(sheets) + 1:02d}.png"
        canvas.save(output / name)
        canvas.close()
        sheets.append(name)
    return sheets, len(selected)


def build(workspace, output, inputs):
    rows, images, holds, candidates, evidence = inputs
    revised, swaps = revise(rows, candidates, evidence)
    by_id = {row["record_id"]: row["partition"] for row in revised}
    comparisons = review_rows(candidates, images, evidence, by_id)
    baseline = [row for row in comparisons if row["status_a_original"] == "CROSS_SPLIT"]
    exclusions = list(exclusion_rows(holds, images, rows))
    output.mkdir()
    write_csv(output / "T004B_CROSS_SPLIT_REVIEW.csv", tuple(baseline[0]), baseline)
    write_csv(output / "T004B_EXCLUSION_DECISIONS.csv", tuple(exclusions[0]), exclusions)
    write_csv(output / "T004B_SCENARIO_B_MANIFEST.csv", FIELDS, revised)
    write_csv(output / "T004B_ALL_CANDIDATE_COMPARISON.csv", tuple(comparisons[0]), comparisons)
    sheets, sheet_pairs = contact_sheets(workspace, output, baseline, images)
    counts, groups = validate_rows(revised)
    metrics = {
        "seed": SEED, "swaps": swaps, "source_records": len(images),
        "classes_source": dict(Counter(row.class_name for row in images.values())),
        "partitions": {key: dict(count) for key, count in counts.items()},
        "excluded": dict(Counter(row["publisher_class"] for row in exclusions)),
        "holds": dict(Counter(row["recommended_action"] for row in exclusions)),
        "group_count": len(groups), "confirmed_new_relationships": 0,
        "before": dict(Counter(row["status_a_original"] for row in comparisons)),
        "after": dict(Counter(row["status_b_revised"] for row in comparisons)),
        "before_high_risk": sum(row["priority"] <= 2 for row in baseline),
        "after_high_risk": sum(row["priority"] <= 2 and row["status_b_revised"] == "CROSS_SPLIT" for row in comparisons),
        "before_priorities": dict(Counter(str(row["priority"]) for row in baseline)),
        "unresolved_pairs": len(comparisons), "sheets": sheets, "sheet_pairs": sheet_pairs,
        "input_sha256": PINNED, "human_review": "PENDING", "partition_approval": "PENDING",
    }
    write_json(output / "T004B_SCENARIO_EVIDENCE.json", metrics)
    return metrics


def run(workspace, output):
    if output.exists():
        raise FileExistsError(output)
    inputs = load_inputs(workspace)
    result = build(workspace, output, inputs)
    with TemporaryDirectory(dir=output.parent) as temp:
        repeat = Path(temp) / "repeat"
        second = build(workspace, repeat, inputs)
        first_hashes = {path.name: sha256_file(path) for path in sorted(output.iterdir())}
        if second != result or first_hashes != {
            path.name: sha256_file(path) for path in sorted(repeat.iterdir())
        }:
            raise ValueError("T004-B outputs changed on repeat")
    verify_hashes(workspace / AUDIT, PINNED)
    verify_hashes(workspace, json_from(workspace / AUDIT / PROPOSAL)["input_sha256"])
    return result, first_hashes


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--workspace", type=Path, default=Path.cwd())
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    result, digests = run(args.workspace.resolve(), args.output.resolve())
    print(json.dumps({"results": result, "artifact_sha256": digests}, indent=2, sort_keys=True))
