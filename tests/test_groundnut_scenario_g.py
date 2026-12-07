import csv
import hashlib
from collections import Counter
from pathlib import Path

import pytest

from agrivision.datasets.groundnut_scenario_c import connected_components
from agrivision.datasets.groundnut_scenario_g import (
    MANIFEST_NAME,
    NEAR_AUDIT_NAME,
    assign_graph_components,
    create_proposal,
)


def test_full_graph_assignment_is_deterministic_and_preserves_class_counts():
    rows = [
        {"record_id": "leaf-a", "class_name": "early_leaf_spot_1"},
        {"record_id": "leaf-b", "class_name": "early_leaf_spot_1"},
        {"record_id": "leaf-c", "class_name": "early_leaf_spot_1"},
        {"record_id": "leaf-d", "class_name": "early_leaf_spot_1"},
        {"record_id": "rust-a", "class_name": "rust_1"},
        {"record_id": "rust-b", "class_name": "rust_1"},
        {"record_id": "rust-c", "class_name": "rust_1"},
    ]
    current = {
        "leaf-a": "train",
        "leaf-b": "val",
        "leaf-c": "train",
        "leaf-d": "val",
        "rust-a": "train",
        "rust-b": "val",
        "rust-c": "train",
    }
    groups = {
        "leaf-a": "leaf-a",
        "leaf-b": "leaf-a",
        "leaf-c": "leaf-c",
        "leaf-d": "leaf-d",
        "rust-a": "rust-a",
        "rust-b": "rust-b",
        "rust-c": "rust-c",
    }

    first = assign_graph_components(rows, groups, current, set())
    second = assign_graph_components(rows, groups, current, set())

    assert first == second
    assert first["leaf-a"] == first["leaf-b"]
    assert Counter(
        (split, next(row["class_name"] for row in rows if row["record_id"] == identifier))
        for identifier, split in first.items()
    ) == Counter(
        (split, next(row["class_name"] for row in rows if row["record_id"] == identifier))
        for identifier, split in current.items()
    )


def test_full_graph_assignment_fails_closed_when_exact_stratification_is_impossible():
    rows = [
        {"record_id": f"leaf-{index}", "class_name": "early_leaf_spot_1"}
        for index in range(3)
    ]
    current = {"leaf-0": "train", "leaf-1": "train", "leaf-2": "val"}
    groups = {identifier: "one-component" for identifier in current}

    with pytest.raises(ValueError, match="cannot preserve exact class counts"):
        assign_graph_components(rows, groups, current, set())


def test_connected_components_join_candidate_chains_and_exact_hash_groups():
    groups = connected_components(
        {"a": "hash-a", "b": "hash-b", "c": "hash-c", "d": "hash-c"},
        [{"record_a": "a", "record_b": "b"}, {"record_a": "b", "record_b": "c"}],
    )

    assert groups["a"] == groups["b"] == groups["c"] == groups["d"]


def test_scenario_g_proposal_reaudits_and_keeps_candidate_components_together(tmp_path):
    workspace = Path(__file__).resolve().parents[1]
    output = tmp_path / "T004G_RISK_OPTIMIZED"
    report_path = tmp_path / "T004G_SPLIT_RISK_OPTIMIZATION.md"

    summary = create_proposal(workspace, output, report_path)

    manifest_path = output / MANIFEST_NAME
    manifest_digest = hashlib.sha256(manifest_path.read_bytes()).hexdigest()
    with (output / NEAR_AUDIT_NAME).open(encoding="utf-8", newline="") as stream:
        candidate_rows = list(csv.DictReader(stream))
    assert manifest_digest == summary["manifest_sha256"]
    assert len(candidate_rows) == 1715
    assert sum(row["scenario_g_status"] == "CROSS_PARTITION_CANDIDATE" for row in candidate_rows) == 0
    assert sum(row["scenario_g_status"] == "HYPOTHETICAL_HOLD_ENDPOINT" for row in candidate_rows) == 2
    assert summary["near_candidates"]["scenario_c_cross_partition"] == 13
    assert summary["near_candidates"]["scenario_g_cross_partition"] == 0
    assert summary["graph_components"]["active_cross_partition_components"] == 0
    assert summary["exact_duplicates"]["scenario_g_cross_partition_groups"] == 0
    assert summary["scenario_c"]["partitions"] == summary["scenario_g"]["partitions"]
    assert summary["integrity"]["all_18_holds_preserved"] is True
    assert summary["moved_records"]["scenario_c_to_g"] == 30
    assert report_path.is_file()
    report = report_path.read_text(encoding="utf-8")
    assert manifest_digest in report
    assert report.count("No T004-D decision; screening candidate only") == 13
    assert "Deviation (pp)" in report
