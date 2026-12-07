import json
from pathlib import Path

import pytest

from agrivision.datasets.groundnut_provisional_g import (
    EXPERIMENT_LABEL,
    prepare_provisional_dataset,
)


ROOT = Path(__file__).resolve().parents[1]


def test_provisional_label_and_strict_root_are_separate():
    assert EXPERIMENT_LABEL == "PROVISIONAL_EXPERIMENT"
    for relative in (
        ROOT / "data" / "processed" / "groundnut",
        ROOT / "data" / "processed" / "classification" / "groundnut-scenario-g",
    ):
        with pytest.raises(ValueError, match="strict approved-data root"):
            prepare_provisional_dataset(
                ROOT,
                relative,
            )


def test_provisional_refuses_existing_output(tmp_path):
    output = tmp_path / "PROVISIONAL_SCENARIO_G"
    output.mkdir()
    with pytest.raises(FileExistsError, match="Refusing to overwrite"):
        prepare_provisional_dataset(ROOT, output)


def test_provisional_receipt_contract_is_not_an_approval(tmp_path):
    receipt = {
        "experiment_label": EXPERIMENT_LABEL,
        "publication_grade": False,
        "missing_reviews_and_approvals_disclosed": True,
        "source_ancestry": "UNKNOWN",
        "augmentation_lineage": "UNKNOWN",
    }
    path = tmp_path / "receipt.json"
    path.write_text(json.dumps(receipt), encoding="utf-8")
    loaded = json.loads(path.read_text(encoding="utf-8"))
    assert loaded["experiment_label"] == "PROVISIONAL_EXPERIMENT"
    assert loaded["publication_grade"] is False
    assert loaded["missing_reviews_and_approvals_disclosed"] is True
