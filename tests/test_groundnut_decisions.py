import hashlib
import json

import pytest

from agrivision.datasets.groundnut_decisions import (
    MANIFEST_SHA, baseline_decisions, hold_record, identified_pairs, pair_id, render_html,
    validate_export, verify_image,
)
from agrivision.datasets.groundnut_split import SOURCE, materialize


def sample_pairs():
    def row(i):
        return {
            "record_a": f"left-{i}", "record_b": f"right-{i}", "status_b_revised": "CROSS_SPLIT",
            "relationship_status": "UNRESOLVED", "hamming_distance": "4",
            "filename_relationship": "SHARED_PATTERN_PREFIX", "evidence_class": "UNCERTAIN",
            "augmentation_evidence": "NO_VERIFIED_ANCESTRY", "cross_label_evidence": "0",
            **{f"{field}_{side}": value for side in ("a", "b") for field, value in {
                "source": f"folder/a{i}<tag>.jpg", "class": '<script>alert("test")</script>',
                "publisher_partition": "train", "original_partition": "train",
                "revised_partition": "train" if side == "a" else "val", "width": "256",
                "height": "256", "image_format": "JPEG", "dhash": "0" * 16, "sha256": "1" * 64,
            }.items()},
        }
    return identified_pairs([row(i) for i in range(12)])


def payload(rows):
    return {"schema_version": 1, "scenario_manifest_sha256": MANIFEST_SHA, "decisions": rows}


def test_twelve_ids_and_honest_baseline_are_stable():
    pairs = sample_pairs()
    assert pairs == sample_pairs()
    assert pair_id("a", "b") == pair_id("b", "a")
    assert len({pair["pair_id"] for pair in pairs}) == 12
    baseline = baseline_decisions(pairs)
    result = validate_export(payload(baseline), pairs)
    assert result["unresolved"] == result["missing_review"] == 12
    assert result["confirmed_equivalent"] == result["confirmed_distinct"] == 0
    with pytest.raises(ValueError, match="twelve"):
        identified_pairs(pairs[:-1])
    with pytest.raises(ValueError, match="twelve"):
        identified_pairs(pairs[:-1] + [pairs[0]])


def test_export_rejects_missing_unknown_duplicate_and_substituted_pairs():
    pairs = sample_pairs()
    baseline = baseline_decisions(pairs)
    with pytest.raises(ValueError, match="every expected"):
        validate_export(payload(baseline[:-1]), pairs)
    for replacement in ({**baseline[0], "pair_id": "unknown"}, baseline[1]):
        with pytest.raises(ValueError, match="Unknown or duplicate"):
            validate_export(payload([replacement, *baseline[1:]]), pairs)
    with pytest.raises(ValueError, match="substituted"):
        validate_export(payload([{**baseline[0], "record_a": "unknown"}, *baseline[1:]]), pairs)


@pytest.mark.parametrize("decision", ["UNRESOLVED", "CONFIRMED_EQUIVALENT", "CONFIRMED_DISTINCT"])
def test_saved_decisions_require_real_fields_and_preserve_notes(decision):
    pairs = sample_pairs()
    baseline = baseline_decisions(pairs)
    row = {**baseline[0], "decision": decision, "saved_at_utc": "2026-12-04T01:02:03.456Z",
           "notes": "  notes on line 1\nnotes on line 2  "}
    with pytest.raises(ValueError, match="supporting evidence"):
        validate_export(payload([row, *baseline[1:]]), pairs)
    row["evidence"] = "Synthetic validation fixture"
    result = validate_export(payload([row, *baseline[1:]]), pairs)
    assert row["notes"] == "  notes on line 1\nnotes on line 2  "
    assert result["missing_review"] == 11
    assert result["cross_partition_confirmed_equivalent"] == (decision == "CONFIRMED_EQUIVALENT")
    if decision == "CONFIRMED_EQUIVALENT":
        assert result["partition_readiness"] == "NOT_READY_SPLIT_REVISION_REQUIRED"
    row["decision"] = "APPROVED"
    with pytest.raises(ValueError, match="Unknown review decision"):
        validate_export(payload([row, *baseline[1:]]), pairs)


def test_html_escapes_metadata_links_local_images_and_uses_unique_exports():
    text = render_html(sample_pairs())
    assert text == render_html(sample_pairs())
    assert '<script>alert("test")</script>' not in text
    assert "&lt;script&gt;" in text and "a0%3Ctag%3E.jpg" in text
    assert "Content-Security-Policy" in text and "script-src 'sha256-" in text
    assert "crypto.getRandomValues" in text and "window.confirm" in text
    assert text.count("loading=\"lazy\"") == 24
    assert "data:image" not in text


def test_source_checksum_and_no_modification(tmp_path):
    relative = "fixture/image.jpg"
    image = tmp_path / SOURCE / relative
    image.parent.mkdir(parents=True)
    image.write_bytes(b"original")
    verify_image(tmp_path, relative, hashlib.sha256(b"original").hexdigest())
    with pytest.raises(ValueError, match="Source image checksum"):
        verify_image(tmp_path, relative, "0" * 64)
    assert image.read_bytes() == b"original"


def test_scoped_holds_cannot_be_mistaken_for_materialization_approval(tmp_path):
    holds = [
        {
            "record_id": str(i), "source_image_path": f"source/{i}",
            "reason": "cross_label_conflict" if i < 16 else "confirmed_byte_duplicate",
            "proposed_handling": "hold", "decision_status": "PROPOSED", "evidence_references": ["fixture"],
        }
        for i in range(18)
    ]
    policy = {"approved": False, "records": [dict(item, human_decision=None) for item in holds]}
    receipt = hold_record(holds, policy)
    assert len(receipt["approved_holds"]) == 18
    assert receipt["selected_scenario"] == "B" and receipt["reviewer_identity"] is None
    assert "materialization" not in receipt and "reviewer" not in receipt
    bundle = tmp_path / "bundle"
    bundle.mkdir()
    (bundle / "t004_partition_proposal.json").write_text('{"scenario":"B"}')
    approval = tmp_path / "record.json"
    approval.write_text(json.dumps(receipt))
    with pytest.raises(PermissionError):
        materialize(tmp_path, bundle, approval, True, hashlib.sha256(approval.read_bytes()).hexdigest())
    assert not (tmp_path / "data/processed/classification/groundnut").exists()
    policy["records"][0]["reason"] = "altered"
    with pytest.raises(ValueError, match="evidence"):
        hold_record(holds, policy)


def test_review_export_path_errors_and_content(tmp_path):
    from agrivision.datasets.groundnut_decisions import read_submission

    with pytest.raises(ValueError, match="Replace the placeholder"):
        read_submission(tmp_path / "PATH_TO_EXPORTED_JSON")
    with pytest.raises(ValueError, match="Show in folder"):
        read_submission(tmp_path / "missing.json")
    path = tmp_path / "synthetic.json"
    path.write_text("{invalid")
    with pytest.raises(ValueError, match="Cannot read review export"):
        read_submission(path)
    rows = baseline_decisions(sample_pairs())
    rows[0].update(evidence="Synthetic evidence", notes="  line one\nline two  ",
                   reviewer="Synthetic reviewer", saved_at_utc="2026-12-04T01:02:03.456Z")
    value = payload(rows)
    raw = json.dumps(value).encode()
    path.write_bytes(raw)
    assert read_submission(path) == value
    assert validate_export(read_submission(path), sample_pairs())["missing_review"] == 11
    assert path.read_bytes() == raw


def test_viewer_exposes_backup_and_status_controls():
    text = render_html(sample_pairs())
    for identifier in ("review-counts", "readiness", "export-filename", "draft", "restore", "verify-download"):
        assert f'id="{identifier}"' in text
    assert "beforeunload" in text
    assert "sessionStorage" not in text and "localStorage" not in text


def test_manual_backup_uses_explicit_click_and_the_same_payload():
    page = render_html(sample_pairs())
    assert 'id="copy-json"' in page and 'id="manual-json" readonly' in page
    assert "querySelector('#copy-json').addEventListener('click'" in page
    assert "navigator.clipboard.writeText(text)" in page
    assert "new Blob([submissionText()]" in page
    assert "Press Ctrl+C to copy the selected JSON" in page


def test_saved_decisions_can_be_edited_or_cancelled_without_implicit_replacement():
    page = render_html(sample_pairs())
    assert 'class="edit-decision" type="button" hidden' in page
    assert page.index("Save decision</button></fieldset>") < page.index('class="edit-decision"')
    assert "const editing = new Set();" in page
    assert "if (saved.has(card.dataset.pair) && !editing.has(card.dataset.pair)) return;" in page
    assert "Edits cancelled. The previously saved decision is unchanged." in page
    assert "The previous value remains until you confirm Save decision." in page
