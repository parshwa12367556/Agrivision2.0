from collections import Counter

import pytest

from agrivision.datasets.groundnut_scenario_c import (
    connected_components,
    image_extension,
    repair_pair_assignments,
)


def test_connected_components_include_transitive_pairs_and_exact_hashes():
    components = connected_components(
        {
            "record-a": "sha-a",
            "record-b": "sha-b",
            "record-c": "sha-c",
            "record-d": "sha-a",
        },
        [
            {"record_a": "record-b", "record_b": "record-c"},
            {"record_a": "record-c", "record_b": "record-d"},
        ],
    )

    assert len(set(components.values())) == 1


def test_connected_components_reject_unknown_pair_endpoints():
    with pytest.raises(ValueError, match="unknown record ID"):
        connected_components(
            {"record-a": "sha-a"},
            [{"record_a": "record-a", "record_b": "record-missing"}],
        )


def test_image_extension_handles_dot_named_source_image():
    assert image_extension("Groundnut_Leaf_dataset/train/class/.jpg") == ".jpg"
    assert image_extension("Groundnut_Leaf_dataset/train/class/image.JPG") == ".jpg"
    with pytest.raises(ValueError, match="no extension"):
        image_extension("Groundnut_Leaf_dataset/train/class/image")


def test_pair_repair_is_deterministic_and_preserves_class_counts():
    rows = [
        {"record_id": "pair-a", "partition": "train", "class_name": "rust_1"},
        {"record_id": "pair-b", "partition": "val", "class_name": "rust_1"},
        {"record_id": "neutral-train", "partition": "train", "class_name": "rust_1"},
        {"record_id": "neutral-val", "partition": "val", "class_name": "rust_1"},
    ]
    groups = {
        "pair-a": "pair-group",
        "pair-b": "pair-group",
        "neutral-train": "neutral-train",
        "neutral-val": "neutral-val",
    }
    pairs = [{"pair_id": "pair-1", "record_a": "pair-a", "record_b": "pair-b"}]
    candidates = [("pair-a", "pair-b")]

    first, first_metrics = repair_pair_assignments(rows, groups, pairs, candidates)
    second, second_metrics = repair_pair_assignments(rows, groups, pairs, candidates)

    assert first == second
    assert first_metrics == second_metrics
    assert first["pair-a"] == first["pair-b"]
    assert Counter(first.values()) == Counter({"train": 2, "val": 2})
    assert first_metrics["scenario_b_candidate_crossings"] == 1
    assert first_metrics["scenario_c_candidate_crossings"] == 0


def test_pair_repair_rejects_class_mismatch_and_missing_balancer():
    rows = [
        {"record_id": "pair-a", "partition": "train", "class_name": "rust_1"},
        {"record_id": "pair-b", "partition": "val", "class_name": "healthy_leaf_1"},
    ]
    groups = {"pair-a": "pair-group", "pair-b": "pair-group"}
    pairs = [{"pair_id": "pair-1", "record_a": "pair-a", "record_b": "pair-b"}]

    with pytest.raises(ValueError, match="same-class"):
        repair_pair_assignments(rows, groups, pairs, [("pair-a", "pair-b")])

    rows[1]["class_name"] = "rust_1"
    with pytest.raises(ValueError, match="No balancing singleton"):
        repair_pair_assignments(rows, groups, pairs, [("pair-a", "pair-b")])
