"""Read-only verification and unsigned Scenario B preparation."""

import shutil
from collections import Counter

from PIL import Image, ImageDraw, ImageOps

from agrivision.datasets.groundnut_leakage import load_inputs, review_rows, verify_hashes
from agrivision.datasets.groundnut_split import (
    AUDIT, FILES, INTEGRITY, MANIFEST, POLICY, PROPOSAL, RISKS, SOURCE,
    json_from, materialization_plan, read_csv, write_csv, write_json,
)
from agrivision.utils.artifacts import safe_path, sha256_file

REVIEW = "T004C_REMAINING_12_PAIRS"
BUNDLE = "T004C_SCENARIO_B_BUNDLE"
HANDOFF = "T004C_COLAB_HANDOFF.json"
SCENARIO_B = "T004B_SCENARIO_B_MANIFEST.csv"
PINNED_B = {
    SCENARIO_B: "b418bb1e165c338721872cbbe8bf7d2ed6dc520a808fba8d9d1aa34fa159351b",
    "T004B_ALL_CANDIDATE_COMPARISON.csv": "df49b0ce5ce6b4162467794aa855a2ca11efe70ef3ffd3fc4ebad606a47de9ad",
    "T004B_EXCLUSION_DECISIONS.csv": "a0221a4aed0e73fd6ffab41f466b49a7fa5f0df2e8cb927e7a2fe32b396d9f76",
    "T004B_SCENARIO_EVIDENCE.json": "c6084e81c14adbb6902cba4d841f960d1192bfba57d0170e2e1608675154d285",
}
EXPECTED_COUNTS = {"train": 7241, "val": 1551, "test": 1551}


def compare_manifests(original, revised):
    index = {row["record_id"]: row for row in original}
    if len(index) != len(original) or len(revised) != len(original):
        raise ValueError("Scenario inventories differ")
    seen = set()
    for row in revised:
        identifier = row["record_id"]
        if identifier in seen or identifier not in index:
            raise ValueError("Duplicate or unexpected Scenario B record ID")
        seen.add(identifier)
        before = index[identifier]
        stable_keys = row.keys() - {"partition", "output_path"}
        if any(row[key] != before[key] for key in stable_keys):
            raise ValueError("Scenario B changed source, family or hold identity")
    if seen != index.keys():
        raise ValueError("Scenario B omits original records")


def remaining_review(candidates, images, evidence, assignments):
    rows = review_rows(candidates, images, evidence, assignments)
    result = []
    for row in rows:
        if row["status_b_revised"] != "CROSS_SPLIT":
            continue
        result.append({
            **row, "relationship_status": "UNRESOLVED",
            **{f"{field}_{side}": getattr(images[row[f"record_{side}"]], field)
               for side in ("a", "b") for field in ("width", "height", "image_format", "dhash", "sha256")},
        })
    return result, Counter(row["status_b_revised"] for row in rows)


def render_sheet(workspace, rows, images, target):
    width, height = 1100, 264
    canvas = Image.new("RGB", (width, height * len(rows)), "white")
    draw = ImageDraw.Draw(canvas)
    for index, row in enumerate(rows):
        y = height * index
        draw.rectangle((0, y, width, y + 24), fill="#e5edf3")
        draw.text((12, y + 5), f"{index + 1:02d} | dHash distance {row['hamming_distance']} | UNRESOLVED | {row['filename_relationship']}", fill="#172b39")
        for column, side in enumerate(("a", "b")):
            x = 12 + column * 550
            identifier = row[f"record_{side}"]
            source = images[identifier]
            path = safe_path(workspace / SOURCE, source.source_file)
            if sha256_file(path) != source.sha256:
                raise ValueError(f"Source bytes changed: {source.source_file}")
            with Image.open(path) as image:
                canvas.paste(ImageOps.contain(image.convert("RGB"), (176, 176)), (x, y + 28))
            draw.text((x, y + 207), f"{source.class_name} | proposed {row[f'revised_partition_{side}']} | publisher {source.publisher_split}", fill="black")
            draw.text((x, y + 222), f"{path.name} | {source.width} x {source.height} | {source.image_format}", fill="black")
            draw.text((x, y + 237), identifier, fill="black")
    canvas.save(target)
    canvas.close()


def run(workspace, output):
    audit = workspace / AUDIT
    reports = workspace / "reports/groundnut"
    verify_hashes(reports, PINNED_B)
    original, images, holds, candidates, evidence = load_inputs(workspace)
    revised = read_csv(reports / SCENARIO_B)
    compare_manifests(original, revised)
    held = {row["record_id"] for row in holds}
    before_counts, _ = materialization_plan(original, held)
    counts, files = materialization_plan(revised, held, before_counts)
    sizes = {split: sum(counter.values()) for split, counter in counts.items()}
    if len(revised) != 10361 or sizes != EXPECTED_COUNTS or len(held) != 18 or len(files) != 10343:
        raise ValueError("Scenario B record or partition counts differ from the reviewed proposal")
    assignments = {row["record_id"]: row["partition"] for row in revised}
    review, statuses = remaining_review(candidates, images, evidence, assignments)
    computed = review_rows(candidates, images, evidence, assignments)
    existing = read_csv(reports / "T004B_ALL_CANDIDATE_COMPARISON.csv")
    if [{key: str(value) for key, value in row.items()} for row in computed] != existing:
        raise ValueError("Recomputed candidate comparisons differ from T004-B")
    if len(review) != 12 or dict(statuses) != json_from(reports / "T004B_SCENARIO_EVIDENCE.json")["after"]:
        raise ValueError("Scenario B remaining risk inventory differs")
    exclusion = read_csv(reports / "T004B_EXCLUSION_DECISIONS.csv")
    hold_source = {row["record_id"]: row for row in holds}
    reasons = Counter(hold_source[row["record_id"]]["reason"] for row in exclusion)
    if (len(exclusion) != 18 or {row["record_id"] for row in exclusion} != held
            or reasons != {"cross_label_conflict": 16, "confirmed_byte_duplicate": 2}
            or any(row["human_approval"] or row["status"] != "PENDING"
                   or row["sha256"] != images[row["record_id"]].sha256 for row in exclusion)):
        raise ValueError("Exclusion review unexpectedly changed or contains approvals")

    source = workspace / SOURCE
    total_source_bytes = 0
    eligible_bytes = Counter()
    for identifier, image in images.items():
        path = safe_path(source, image.source_file)
        if path.stat().st_size != image.size_bytes or sha256_file(path) != image.sha256:
            raise ValueError(f"Raw source failed verification: {image.source_file}")
        total_source_bytes += image.size_bytes
        if assignments[identifier]:
            eligible_bytes[assignments[identifier]] += image.size_bytes
    usage = shutil.disk_usage(workspace)
    output.mkdir()
    write_csv(output / f"{REVIEW}.csv", tuple(review[0]), review)
    render_sheet(workspace, review, images, output / f"{REVIEW}.png")
    bundle = output / BUNDLE
    bundle.mkdir()
    shutil.copyfile(reports / SCENARIO_B, bundle / MANIFEST)
    shutil.copyfile(audit / POLICY, bundle / POLICY)
    original_proposal = json_from(audit / PROPOSAL)
    class_mapping = original_proposal["class_to_index"]
    for part, count in counts.items():
        if set(count) != set(class_mapping) or dict(count) != original_proposal["partitions"][part]["classes"]:
            raise ValueError("Scenario B class mapping or distribution changed")
    write_json(bundle / INTEGRITY, {
        "scenario": "B", "verified_groups_crossing_partitions": 0,
        "overlapping_record_ids": 0, "unresolved_candidate_counts": dict(statuses),
        "comparison_sha256": PINNED_B["T004B_ALL_CANDIDATE_COMPARISON.csv"],
    })
    write_csv(bundle / RISKS, tuple(review[0]), review)
    proposal = {
        **original_proposal,
        "scenario": "B",
        "scenario_manifest_sha256": PINNED_B[SCENARIO_B],
        "scenario_selection": "PENDING",
        "algorithm": "Exact published T004-B Scenario B assignments, preserved byte-for-byte",
        "remaining_cross_split_pairs": len(review),
        "artifact_sha256": {name: sha256_file(bundle / name) for name in FILES if name != PROPOSAL},
    }
    write_json(bundle / PROPOSAL, proposal)
    archive = json_from(audit / "source_provenance.json")["archive"]
    handoff = {
        "status": "BLOCKED_PENDING_HUMAN_APPROVAL", "scenario": "B",
        "source_archive": archive, "archive_and_raw_storage": "Outside ordinary Git history",
        "proposal_sha256": sha256_file(bundle / PROPOSAL),
        "manifest_sha256": sha256_file(bundle / MANIFEST),
        "exclusion_policy_sha256": sha256_file(bundle / POLICY),
        "class_to_index": class_mapping, "expected_class_counts": {p: dict(c) for p, c in counts.items()},
        "partition_records": sizes, "partition_image_bytes": dict(eligible_bytes),
        "file_checksums": {"manifest": MANIFEST, "path_column": "output_path", "digest_column": "sha256"},
        "training_root": "train/ and val/ with the six alphabetical class folders",
        "internal_test": "Store and verify test/ separately; same publisher dataset",
        "persistent_checkpoint_path": "AgriVision-Backups/checkpoints/<run-id>/<snapshot-id>/",
        "remaining_candidate_pairs": len(review), "unknown_augmentation_ancestry": True,
    }
    write_json(output / HANDOFF, handoff)
    return {
        "handoff": handoff, "source_records": len(images), "source_bytes": total_source_bytes,
        "disk_free_bytes": usage.free, "disk_total_bytes": usage.total,
        "hypothetical_holds": dict(reasons),
        "remaining": len(review), "raw_crossings_a": sum(row["status_a_original"] == "CROSS_SPLIT" for row in computed),
    }
