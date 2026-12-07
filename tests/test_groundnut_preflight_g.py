import csv
import json
from pathlib import Path

import pytest

from agrivision.datasets import groundnut_preflight_g as preflight


def test_preflight_package_reconciles_25_pairs_and_unsigned_hash_bound_authorization(tmp_path):
    workspace = Path(__file__).resolve().parents[1]
    package_dir = tmp_path / "T004H_APPROVAL_PREFLIGHT"
    report_path = tmp_path / "T004H_SCENARIO_G_PREFLIGHT.md"

    result = preflight.build_package(workspace, package_dir, report_path)

    with (package_dir / preflight.INVENTORY_NAME).open(
        encoding="utf-8", newline=""
    ) as stream:
        inventory = list(csv.DictReader(stream))
    proposal = json.loads((package_dir / preflight.PROPOSAL_NAME).read_text())
    authorization = json.loads(
        (package_dir / preflight.AUTHORIZATION_NAME).read_text()
    )
    assert len(inventory) == result["inventory_relationships"] == 25
    assert sum(row["relationship_type"] == "T004D_HISTORICAL_PAIR" for row in inventory) == 12
    assert sum(row["relationship_type"] == "SCENARIO_C_RESIDUAL_CANDIDATE" for row in inventory) == 13
    assert all(row["current_ledger_status"] == "UNRESOLVED" for row in inventory[:12])
    assert all(row["current_ledger_status"] == "NO_T004D_PAIR_DECISION" for row in inventory[12:])
    assert all(row["original_image_ancestry"] == "UNKNOWN" for row in inventory)
    assert all(row["specimen_identity"] == "UNKNOWN" for row in inventory)
    assert all(row["augmentation_lineage"] == "UNKNOWN" for row in inventory)
    assert proposal["status"] == "DRAFT_FOR_HUMAN_REVIEW_NOT_APPROVED"
    assert authorization["status"] == "DRAFT_UNSIGNED_NOT_APPROVED"
    assert authorization["selection_decision"] == "PENDING_HUMAN_REVIEW"
    assert authorization["materialization_authorization"]["explicit_authorization"] is False
    assert authorization["training_authorization"]["explicit_authorization"] is False
    required = authorization["required_hashes"]
    assert required["manifest_sha256"] == preflight.G_MANIFEST_SHA
    assert required["proposal_sha256"] == result["proposal_sha256"]
    assert required["exclusion_policy_sha256"] == preflight.POLICY_SHA
    assert required["approved_holds_sha256"] == preflight.HOLDS_SHA
    assert "Scenario B" in authorization["hold_scope_warning"]
    assert report_path.is_file()
    assert "UNKNOWN" in report_path.read_text(encoding="utf-8")
    assert (package_dir / preflight.GATE_REPORT_NAME).is_file()
    assert (package_dir / preflight.CHECKLIST_NAME).read_text(encoding="utf-8").count(
        "../../../data/raw/groundnut_v3/"
    ) == 50


def test_preflight_fails_closed_when_g_manifest_digest_differs(tmp_path, monkeypatch):
    workspace = Path(__file__).resolve().parents[1]
    package_dir = tmp_path / "T004H_APPROVAL_PREFLIGHT"
    report_path = tmp_path / "T004H_SCENARIO_G_PREFLIGHT.md"
    monkeypatch.setattr(preflight, "G_MANIFEST_SHA", "0" * 64)

    with pytest.raises(ValueError, match="Pinned preflight input checksum mismatch"):
        preflight.build_package(workspace, package_dir, report_path)

    assert not package_dir.exists()
    assert not report_path.exists()
