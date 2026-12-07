"""PROVISIONAL_EXPERIMENT materialization for Scenario G.

This path deliberately does not invoke publication-grade review or approval gates.
It verifies the existing Scenario G evidence bundle and stages an isolated dataset
under the explicit experimental output root.
"""

from __future__ import annotations

import argparse
import json
import os
import shutil
import tempfile
import zipfile
from pathlib import Path

from agrivision.datasets.groundnut_scenario_g_gate import (
    CLASS_TO_INDEX,
    PARTITION_COUNTS,
    PINNED_MANIFEST_SHA256,
    validate_scenario_g_bundle,
)
from agrivision.utils.artifacts import safe_path, sha256_file

EXPERIMENT_LABEL = "PROVISIONAL_EXPERIMENT"
DEFAULT_OUTPUT = Path("experiments/PROVISIONAL_SCENARIO_G/dataset")
STRICT_APPROVED_ROOTS = (
    Path("data/processed/groundnut"),
    Path("data/processed/classification/groundnut-scenario-g"),
)


def _reject_links(root: Path) -> None:
    is_junction = getattr(Path, "is_junction", lambda path: False)
    if root.is_symlink() or is_junction(root):
        raise ValueError(f"Experimental dataset roots cannot be links: {root}")
    if any(path.is_symlink() or is_junction(path) for path in root.rglob("*")):
        raise ValueError(f"Experimental dataset trees cannot contain links: {root}")


def _verify_archive(workspace: Path, context: dict) -> None:
    archive = context["paths"]["archive"]
    if sha256_file(archive) != context["artifact_sha256"]["archive"]:
        raise ValueError("Scenario G source archive checksum mismatch")
    names = set()
    with zipfile.ZipFile(archive) as source_zip:
        for entry in source_zip.infolist():
            name = entry.filename.replace("\\", "/")
            if entry.is_dir():
                continue
            if name.startswith("/") or ".." in name.split("/") or name in names:
                raise ValueError("Unsafe, traversing or duplicate archive path")
            names.add(name)
        for row in context["rows"]:
            name = row["source_file"]
            if name not in names:
                raise ValueError(f"Source archive is missing manifest image: {name}")
            with source_zip.open(name) as stream:
                if __import__("hashlib").sha256(stream.read()).hexdigest() != row["sha256"]:
                    raise ValueError(f"Archive image checksum mismatch: {name}")


def _tree_sha256(root: Path) -> str:
    import hashlib
    import json

    records = []
    for path in sorted(root.rglob("*")):
        if path.is_symlink():
            raise ValueError(f"Experimental output cannot contain symlinks: {path}")
        if path.is_file():
            records.append({
                "path": path.relative_to(root).as_posix(),
                "sha256": sha256_file(path),
            })
    payload = json.dumps(records, sort_keys=True, separators=(",", ":")).encode()
    return hashlib.sha256(payload).hexdigest()


def prepare_provisional_dataset(
    workspace: Path,
    output: Path | None = None,
) -> dict:
    workspace = Path(workspace).resolve(strict=True)
    output = (
        workspace / DEFAULT_OUTPUT
        if output is None
        else Path(output)
        if Path(output).is_absolute()
        else workspace / output
    ).resolve(strict=False)

    for relative in STRICT_APPROVED_ROOTS:
        strict = (workspace / relative).resolve(strict=False)
        if output == strict or output in strict.parents or strict in output.parents:
            raise ValueError("PROVISIONAL_EXPERIMENT may not use or nest a strict approved-data root")
    if "PROVISIONAL" not in output.as_posix().upper():
        raise ValueError("PROVISIONAL_EXPERIMENT output path must contain PROVISIONAL")
    if output.exists() or output.is_symlink():
        raise FileExistsError(f"Refusing to overwrite provisional dataset: {output}")

    context = validate_scenario_g_bundle(workspace)
    if context["artifact_sha256"]["manifest"] != PINNED_MANIFEST_SHA256:
        raise ValueError("Pinned Scenario G manifest mismatch")
    _verify_archive(workspace, context)
    _reject_links(context["source_root"])

    train_val = output / "train_val"
    test = output / "test"
    if train_val == test or train_val in test.parents or test in train_val.parents:
        raise ValueError("Experimental train/validation and test roots must be disjoint")

    plan = []
    targets = set()
    for row in context["rows"]:
        if not row["partition"]:
            continue
        split, label, filename = row["output_path"].split("/")
        root = test if split == "test" else train_val
        relative = f"{label}/{filename}" if split == "test" else f"{split}/{label}/{filename}"
        target = safe_path(root, relative)
        if target in targets or target.exists():
            raise FileExistsError(f"Experimental dataset collision: {target}")
        targets.add(target)
        plan.append((safe_path(context["source_root"], row["source_file"]), target, row["sha256"]))

    output.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(prefix=".provisional-g-stage-", dir=output.parent) as tmp:
        staged = Path(tmp) / "PROVISIONAL_SCENARIO_G"
        staged_train = staged / "train_val"
        staged_test = staged / "test"
        for source, target, digest in plan:
            relative = target.relative_to(output)
            destination = staged / relative
            destination.parent.mkdir(parents=True, exist_ok=True)
            shutil.copyfile(source, destination)
            if sha256_file(destination) != digest:
                raise ValueError(f"Experimental source changed during materialization: {source}")

        for split in ("train", "val"):
            for label in CLASS_TO_INDEX:
                (staged_train / split / label).mkdir(parents=True, exist_ok=True)
        for label in CLASS_TO_INDEX:
            (staged_test / label).mkdir(parents=True, exist_ok=True)

        counts = {split: {label: 0 for label in CLASS_TO_INDEX} for split in ("train", "val", "test")}
        for row in context["rows"]:
            if row["partition"]:
                counts[row["partition"]][row["class_name"]] += 1
        if counts != PARTITION_COUNTS:
            raise ValueError("Experimental materialized counts differ from Scenario G")

        receipt = {
            "experiment_label": EXPERIMENT_LABEL,
            "scenario": "G",
            "manifest_sha256": PINNED_MANIFEST_SHA256,
            "archive_sha256": context["artifact_sha256"]["archive"],
            "source_records": len(context["rows"]),
            "assigned_records": sum(bool(row["partition"]) for row in context["rows"]),
            "held_records": len(context["held_ids"]),
            "class_to_index": CLASS_TO_INDEX,
            "partition_counts": PARTITION_COUNTS,
            "publication_grade": False,
            "missing_reviews_and_approvals_disclosed": True,
            "source_ancestry": "UNKNOWN",
            "augmentation_lineage": "UNKNOWN",
            "independence_limitations": (
                "Internal test is physically separate, but source identity and specimen "
                "ancestry cannot establish independent field generalization."
            ),
            "train_val_output_sha256": _tree_sha256(staged_train),
            "independent_test_output_sha256": _tree_sha256(staged_test),
        }
        (staged / "PROVISIONAL_DATASET_RECEIPT.json").write_text(
            json.dumps(receipt, indent=2, sort_keys=True) + "\n",
            encoding="utf-8",
        )
        os.rename(staged, output)

    _reject_links(output)
    return {
        **receipt,
        "train_val_root": str(train_val),
        "independent_test_root": str(test),
        "dataset_root": str(output),
    }


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--workspace", type=Path, default=Path.cwd())
    parser.add_argument("--output", type=Path)
    args = parser.parse_args()
    result = prepare_provisional_dataset(args.workspace, args.output)
    print(json.dumps(result, indent=2, sort_keys=True))


if __name__ == "__main__":
    main()
