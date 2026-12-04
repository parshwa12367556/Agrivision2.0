"""Evidence-only review of a verified Groundnut v3 audit."""

import argparse
import csv
import hashlib
import json
import re
from collections import Counter
from pathlib import Path
from tempfile import TemporaryDirectory

from PIL import Image, ImageDraw, ImageOps

from agrivision.datasets.groundnut_audit import LABELS, group_flags, run
from agrivision.datasets.quality import SourceImage
from agrivision.utils.artifacts import safe_path, sha256_file

BASE_FILES = {
    "images.jsonl", "label_inventory.json", "exact_duplicates.jsonl",
    "near_duplicate_candidates.csv", "audit_summary.json", "source_provenance.json",
}
SOURCE = "data/raw/groundnut_v3"
AUDIT = "data/manifests/groundnut_v3"
FIELDS = (
    "priority", "record_id", "source_image_path", "publisher_class", "publisher_split",
    "matched_record_id", "matched_source_image_path", "matched_class", "matched_publisher_split",
    "match_type", "similarity_evidence", "proposed_action", "review_status",
    "reviewer_decision", "reviewer_notes",
)


def read_jsonl(path):
    with path.open(encoding="utf-8") as stream:
        return [json.loads(line) for line in stream]


def verify_input(workspace, audit, temporary):
    """Recompute the T002 artifacts from the pinned archive and existing raw tree."""
    if not safe_path(workspace, SOURCE).is_dir():
        raise FileNotFoundError("Existing raw source tree is required for T003")
    provenance = json.loads((audit / "source_provenance.json").read_text(encoding="utf-8"))
    checksums = provenance["artifact_sha256"]
    if checksums.keys() != BASE_FILES - {"source_provenance.json"}:
        raise ValueError("T002 provenance lists unexpected or missing artifacts")
    for filename, checksum in checksums.items():
        if sha256_file(audit / filename) != checksum:
            raise ValueError(f"T002 artifact checksum mismatch: {filename}")
    rebuilt = temporary / "verified_t002"
    summary = run(workspace, rebuilt)
    for filename in sorted(BASE_FILES):
        if sha256_file(audit / filename) != sha256_file(rebuilt / filename):
            raise ValueError(f"T002 evidence differs from recomputed source: {filename}")
    return summary


def record_id(source_file):
    return "groundnut-v3-" + hashlib.sha256(source_file.encode("utf-8")).hexdigest()


def classify_group(rows):
    if len(rows) < 2 or len({row.sha256 for row in rows}) != 1 or any(
        row.class_name not in LABELS or row.decode_error for row in rows
    ):
        return "unresolved"
    return "cross_label_conflict" if group_flags(rows)[0] else "same_label_duplicate"


def review_row(left, right, match_type, evidence, action, priority):
    return dict(zip(FIELDS, (
        priority, record_id(left.source_file), left.source_file, left.class_name, left.publisher_split,
        record_id(right.source_file), right.source_file, right.class_name, right.publisher_split,
        match_type, json.dumps(evidence, sort_keys=True), action, "PENDING_HUMAN_REVIEW", "", "",
    ), strict=True))


def exclusion(row, reason, evidence, handling):
    return {
        "record_id": record_id(row.source_file), "source_image_path": row.source_file,
        "reason": reason, "evidence_references": evidence, "decision_status": "PROPOSED",
        "review_requirement": "Document reviewer approval before applying any action",
        "proposed_handling": handling,
    }


def validate_exclusions(proposals, by_path):
    reasons = {
        "cross_label_conflict": "quarantine_pending_label_review",
        "confirmed_byte_duplicate": "hold_redundant_copy_pending_review",
        "unresolved_exact_group": "quarantine_pending_evidence_review",
    }
    seen = set()
    for item in proposals:
        row = by_path[item["source_image_path"]]
        identifier = item["record_id"]
        references = item["evidence_references"]
        if (identifier != record_id(row.source_file) or identifier in seen
                or item["decision_status"] != "PROPOSED" or not item["review_requirement"]
                or item["proposed_handling"] != reasons.get(item["reason"])
                or references != [f"exact_duplicates.jsonl#sha256={row.sha256}"]):
            raise ValueError("Invalid or duplicate exclusion proposal")
        seen.add(identifier)


def exact_review(audit, by_path):
    workbook, proposals = [], []
    classifications, counts = Counter(), Counter()
    visual = []
    for group in read_jsonl(audit / "exact_duplicates.jsonl"):
        rows = sorted((by_path[path] for path in group["source_files"]),
                      key=lambda row: row.source_file)
        classification = classify_group(rows)
        classifications[classification] += 1
        anchor, *others = rows
        reference = [f"exact_duplicates.jsonl#sha256={anchor.sha256}"]
        counts.update(groups=1, affected_records=len(rows), redundant_copies=len(rows) - 1)
        for left in rows:
            right = next((row for row in rows if row.class_name != left.class_name),
                         others[0] if left == anchor else anchor)
            if classification == "cross_label_conflict":
                handling, reason = "quarantine_pending_label_review", classification
            elif classification == "unresolved":
                handling, reason = "quarantine_pending_evidence_review", "unresolved_exact_group"
            else:
                handling = "retain_reference_pending_review" if left == anchor else "hold_redundant_copy_pending_review"
                reason = "confirmed_byte_duplicate"
            if handling != "retain_reference_pending_review":
                proposals.append(exclusion(left, reason, reference, handling))
            workbook.append(review_row(left, right, classification, {
                "sha256": anchor.sha256, "evidence": reference[0],
                "byte_identical": True, "source_group_size": len(rows),
            }, handling, 1 if classification != "same_label_duplicate" else 4))
        if classification == "cross_label_conflict":
            visual.append((anchor, next(row for row in rows if row.class_name != anchor.class_name),
                           "Exact conflict"))
    return workbook, proposals, classifications, counts, visual


def filename_hint(source_file):
    filename = source_file.rsplit("/", 1)[-1]
    match = re.match(r"([a-z]+)_\d+_\d+\.", filename.casefold())
    return match.group(1) if match else None


def near_review(audit, by_path):
    by_digest = {}
    for row in by_path.values():
        by_digest.setdefault(row.sha256, []).append(row)
    workbook, visual = [], []
    counts = Counter(pairs=0, cross_label=0, within_label=0, cross_split=0,
                     potential_transformed=0, uncertain=0)
    with (audit / "near_duplicate_candidates.csv").open(encoding="utf-8", newline="") as stream:
        for pair in csv.DictReader(stream):
            a, b = (by_path[pair[f"source_file_{key}"]] for key in ("a", "b"))
            groups = by_digest[a.sha256] + by_digest[b.sha256]
            cross_label, cross_split = group_flags(groups)
            distance = (int(a.dhash, 16) ^ int(b.dhash, 16)).bit_count()
            dims_a, dims_b = (a.width, a.height), (b.width, b.height)
            hints = [filename_hint(row.source_file) for row in (a, b)]
            potential = distance <= 2 and dims_a == dims_b and hints[0] is not None and hints[0] == hints[1]
            counts.update(pairs=1, cross_label=int(cross_label), within_label=int(not cross_label),
                          cross_split=int(cross_split), potential_transformed=int(potential),
                          uncertain=int(not potential))
            workbook.append(review_row(a, b, "near_cross_label" if cross_label else "near_within_label", {
                "sha256_a": a.sha256, "sha256_b": b.sha256,
                "dhash_a": a.dhash, "dhash_b": b.dhash, "hamming_distance": distance,
                "dimensions": [dims_a, dims_b], "filename_prefixes": hints,
                "cross_publisher_split": cross_split,
                "labels_a": sorted({row.class_name for row in by_digest[a.sha256]}),
                "labels_b": sorted({row.class_name for row in by_digest[b.sha256]}),
                "assessment": "potential_transformed_duplicate" if potential else "uncertain",
            }, "review_visual_similarity_and_provenance", 2 if cross_label or cross_split else 3 if potential else 5))
            if cross_label:
                visual_left, visual_right = next(
                    (left, right)
                    for left in by_digest[a.sha256] for right in by_digest[b.sha256]
                    if left.class_name != right.class_name
                )
                visual.append((visual_left, visual_right, f"Near cross-label, distance {distance}"))
    return workbook, counts, visual


def order_key(row):
    evidence = json.loads(row["similarity_evidence"])
    return (row["priority"], evidence.get("hamming_distance", -1),
            row["source_image_path"], row["matched_source_image_path"])


def contact_sheet(source, pairs, path):
    if not pairs:
        return
    pairs = pairs[:12]
    canvas = Image.new("RGB", (480, 160 * len(pairs)), "white")
    draw = ImageDraw.Draw(canvas)
    for index, (left, right, caption) in enumerate(pairs):
        y = 160 * index
        draw.text((8, y + 2), f"{index + 1}. {caption}", fill="black")
        for side, row in enumerate((left, right)):
            x = 8 + 240 * side
            with Image.open(safe_path(source, row.source_file)) as image:
                canvas.paste(ImageOps.contain(image.convert("RGB"), (108, 108)), (x, y + 18))
            draw.text((x, y + 128), row.class_name, fill="black")
            draw.text((x, y + 142), record_id(row.source_file)[13:29], fill="black")
    canvas.save(path)


def build_review(workspace, audit, output, summary):
    rows = [SourceImage(**row) for row in read_jsonl(audit / "images.jsonl")]
    by_path = {row.source_file: row for row in rows}
    if len(by_path) != len(rows) or {row.class_name for row in rows} != set(LABELS):
        raise ValueError("Invalid source path or label inventory")
    exact, proposals, classes, counts, visuals = exact_review(audit, by_path)
    near, near_counts, disputed = near_review(audit, by_path)
    validate_exclusions(proposals, by_path)
    with (output / "T003_LABEL_REVIEW.csv").open("w", encoding="utf-8", newline="") as stream:
        writer = csv.DictWriter(stream, fieldnames=FIELDS, lineterminator="\n")
        writer.writeheader()
        writer.writerows(sorted(exact + near, key=order_key))
    with (output / "proposed_exclusions.jsonl").open("w", encoding="utf-8", newline="\n") as stream:
        for entry in sorted(proposals, key=lambda item: item["source_image_path"]):
            stream.write(json.dumps(entry, sort_keys=True) + "\n")
    contact_sheet(workspace / SOURCE, visuals + disputed, output / "T003_DISPUTED_EXAMPLES.png")
    return {
        "verified_t002": summary, "labels": dict(Counter(row.class_name for row in rows)),
        "exact_classifications": dict(classes), "exact_counts": dict(counts),
        "near_counts": dict(near_counts), "workbook_rows": len(exact) + len(near),
        "proposals": dict(Counter(item["reason"] for item in proposals)),
        "contact_sheet_pairs": min(12, len(visuals + disputed)),
    }


def execute(workspace, output):
    if output.exists():
        raise FileExistsError(output)
    audit = workspace / AUDIT
    with TemporaryDirectory(dir=output.parent) as temporary:
        working = Path(temporary)
        summary = verify_input(workspace, audit, working)
        output.mkdir()
        first = build_review(workspace, audit, output, summary)
        repeat = working / "repeat"
        repeat.mkdir()
        second = build_review(workspace, audit, repeat, summary)
        digests = {file.name: sha256_file(file) for file in output.iterdir()}
        if first != second or digests != {file.name: sha256_file(file) for file in repeat.iterdir()}:
            raise ValueError("T003 machine-generated review artifacts differ when repeated")
    return {**first, "reproduced_sha256": digests}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--workspace", type=Path, default=Path.cwd())
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    print(json.dumps(execute(args.workspace.resolve(), args.output.resolve()),
                     indent=2, sort_keys=True))


if __name__ == "__main__":
    main()
