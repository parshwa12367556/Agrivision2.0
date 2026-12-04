"""Audit the pinned Groundnut v3 archive without modifying source images."""

import argparse
import csv
import json
from collections import Counter, defaultdict
from dataclasses import asdict
from pathlib import Path
from tempfile import TemporaryDirectory

from PIL import Image, ImageOps, __version__ as pillow_version

from agrivision.datasets.archives import extract_verified
from agrivision.datasets.quality import SourceImage
from agrivision.datasets.registry import load_registry
from agrivision.datasets.verification import IMAGE_SUFFIXES
from agrivision.utils.artifacts import sha256_file

ARCHIVE = "Groundnut_Leaf_dataset.zip"
SHA256 = "b15a69b3ce431ae239e96d94fd2d68b02f6a4fb95e70c7c419c8860e42b387c3"
SIZE = 117033315
PUBLISHER_ROOT = "Groundnut_Leaf_dataset"
SPLITS = ("train", "test")
LABELS = (
    "early_leaf_spot_1", "early_rust_1", "healthy_leaf_1",
    "late_leaf_spot_1", "nutrition_deficiency_1", "rust_1",
)
MAX_PIXELS = 16_000_000
MAX_NEAR_PAIRS = 1_000_000
NEAR_DISTANCE = 5


def validate_layout(members):
    inventory = set()
    for member, name, _ in members:
        parts = name.split("/")
        if (parts[0] != PUBLISHER_ROOT or len(parts) > (3 if member.is_dir() else 4)
                or (len(parts) >= 2 and parts[1] not in SPLITS)
                or (len(parts) >= 3 and parts[2] not in LABELS)):
            raise ValueError(f"Unexpected Groundnut source path: {name}")
        if not member.is_dir():
            if len(parts) != 4 or not parts[-1].lower().endswith(tuple(IMAGE_SUFFIXES)):
                raise ValueError(f"Unexpected non-image ZIP member: {name}")
            inventory.add((parts[1], parts[2]))
    if inventory != {(split, label) for split in SPLITS for label in LABELS}:
        raise ValueError("Publisher split or label inventory is incomplete")


def read_image(path):
    with Image.open(path) as image:
        width, height = image.size
        if width * height > MAX_PIXELS or getattr(image, "n_frames", 1) != 1:
            raise ValueError("Image exceeds pixel limit or contains multiple frames")
        image.verify()
    with Image.open(path) as image:
        image.load()
        resampled = ImageOps.exif_transpose(image).convert("L").resize(
            (9, 8), Image.Resampling.LANCZOS
        )
        pixels = resampled.tobytes()
        dhash = 0
        for row in range(8):
            for column in range(8):
                index = row * 9 + column
                dhash = (dhash << 1) | (pixels[index] > pixels[index + 1])
        return width, height, image.format, f"{dhash:016x}"


def audit_images(source, records):
    for name, digest, length in records:
        _, split, label, _ = name.split("/")
        try:
            width, height, image_format, dhash = read_image(source / name)
            decode_error = None
        except (OSError, SyntaxError, ValueError, Image.DecompressionBombError) as error:
            width = height = image_format = dhash = None
            decode_error = type(error).__name__
        yield SourceImage(name, label, split, digest, length, width, height, image_format,
                          dhash, decode_error)


def write_json(path, data):
    path.write_text(json.dumps(data, indent=2, sort_keys=True) + "\n", encoding="utf-8", newline="\n")


def write_jsonl(path, records):
    with path.open("x", encoding="utf-8", newline="\n") as stream:
        for record in records:
            stream.write(json.dumps(record, sort_keys=True) + "\n")


def group_flags(rows):
    return (
        len({row.class_name for row in rows}) > 1,
        len({row.publisher_split for row in rows}) > 1,
    )


def write_duplicates(output, rows):
    groups = defaultdict(list)
    for row in rows:
        groups[row.sha256].append(row)

    exact = Counter(groups=0, affected_images=0, excess_copies=0, cross_label=0, cross_split=0)
    with (output / "exact_duplicates.jsonl").open("x", encoding="utf-8", newline="\n") as stream:
        for digest, group in sorted(groups.items()):
            if len(group) < 2:
                continue
            cross_label, cross_split = group_flags(group)
            exact.update(groups=1, affected_images=len(group), excess_copies=len(group) - 1,
                         cross_label=int(cross_label), cross_split=int(cross_split))
            stream.write(json.dumps({
                "sha256": digest, "source_files": [row.source_file for row in group],
                "cross_label": cross_label, "cross_publisher_split": cross_split,
            }, sort_keys=True) + "\n")

    near = Counter(pairs=0, cross_label=0, cross_split=0)
    representatives = [
        (digest, int(group[0].dhash, 16), group)
        for digest, group in sorted(groups.items()) if group[0].dhash is not None
    ]
    with (output / "near_duplicate_candidates.csv").open("x", encoding="utf-8", newline="") as stream:
        writer = csv.writer(stream, lineterminator="\n")
        writer.writerow(("sha256_a", "sha256_b", "source_file_a", "source_file_b",
                         "hamming_distance", "cross_label", "cross_publisher_split"))
        for index, (digest_a, hash_a, group_a) in enumerate(representatives):
            for other in range(index + 1, len(representatives)):
                digest_b, hash_b, group_b = representatives[other]
                distance = (hash_a ^ hash_b).bit_count()
                if distance > NEAR_DISTANCE:
                    continue
                cross_label, cross_split = group_flags(group_a + group_b)
                near.update(pairs=1, cross_label=int(cross_label), cross_split=int(cross_split))
                if near["pairs"] > MAX_NEAR_PAIRS:
                    raise ValueError("Near-duplicate candidate output exceeds the configured limit")
                writer.writerow((digest_a, digest_b, group_a[0].source_file, group_b[0].source_file,
                                 distance, int(cross_label), int(cross_split)))
    return dict(exact), dict(near)


def run(workspace: Path, output: Path):
    source = workspace / "data/raw/groundnut_v3"
    archive = workspace / "data/archives" / ARCHIVE
    if output.exists():
        raise FileExistsError(output)
    registry = load_registry(workspace / "configs/datasets/registry.json")
    candidate = registry[0]
    records = extract_verified(archive, source, SHA256, SIZE, validate_layout)
    rows = list(audit_images(source, records))
    with TemporaryDirectory(dir=output.parent) as staging:
        staged = Path(staging) / "audit"
        staged.mkdir()
        write_jsonl(staged / "images.jsonl", (asdict(row) for row in rows))
        counts = Counter((row.class_name, row.publisher_split) for row in rows)
        inventory = {
            label: {split: counts[label, split] for split in SPLITS}
            for label in LABELS
        }
        write_json(staged / "label_inventory.json", inventory)
        exact, near = write_duplicates(staged, rows)
        summary = {
            "images": len(rows),
            "uncompressed_image_bytes": sum(row.size_bytes for row in rows),
            "decode_failures": sum(row.decode_error is not None for row in rows),
            "decoded_formats": dict(Counter(row.image_format for row in rows if row.image_format)),
            "decoded_dimensions": dict(Counter(
                f"{row.width}x{row.height}" for row in rows if row.width is not None
            )),
            "publisher_split_counts": dict(Counter(row.publisher_split for row in rows)),
            "exact_duplicate_groups": exact,
            "near_duplicate_candidates": near,
            "near_duplicate_method": {"hash": "64-bit grayscale difference hash", "distance_max": NEAR_DISTANCE,
                                      "unit": "pairs of distinct byte-SHA-256 groups"},
        }
        write_json(staged / "audit_summary.json", summary)
        write_json(staged / "source_provenance.json", {
            "source_url": candidate["source_url"],
            "publisher": candidate["publisher"],
            "citation": candidate["citation"],
            "license": "CC BY 4.0",
            "version": 3,
            "doi": "10.17632/22p2vcbxfk.3",
            "archive": {"filename": ARCHIVE, "sha256": SHA256, "size_bytes": SIZE,
                        "checksum_reference": "user-provided historical SHA-256"},
            "raw_root": source.relative_to(workspace).as_posix(),
            "publisher_tree_preserved": True,
            "annotation_type": "image-level publisher folder labels",
            "augmentation_ancestry": "unknown",
            "research_partition": None,
            "pillow_version": pillow_version,
            "artifact_sha256": {
                path.name: sha256_file(path) for path in sorted(staged.iterdir())
            },
        })
        if output.exists():
            raise FileExistsError(output)
        staged.rename(output)
    return summary


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--workspace", type=Path, default=Path.cwd())
    parser.add_argument("--output", type=Path)
    args = parser.parse_args()
    workspace = args.workspace.resolve()
    output = args.output or workspace / "data/manifests/groundnut_v3"
    print(json.dumps(run(workspace, output), indent=2, sort_keys=True))


if __name__ == "__main__":
    main()
