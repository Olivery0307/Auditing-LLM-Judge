import json

import pandas as pd
import pytest

from judge_audit.lora_preflight import matched_examples
from judge_audit.perturb import build_edits, validate_edits
from judge_audit.provenance import completed, contract, output_hashes
from judge_audit.review_gate import check_review


def test_completed_run_checks_code_inputs_settings_and_output(tmp_path):
    source = tmp_path / "input.txt"
    output = tmp_path / "judgments.parquet"
    meta = tmp_path / "judgments.json"
    source.write_text("source")
    output.write_text("result")
    expected = contract({"batch_size": 4, "backend": "fake"}, [source])
    meta.write_text(json.dumps({"contract": expected, "outputs": output_hashes([output])}))
    assert completed(meta, expected, [output], resume=True)
    with pytest.raises(ValueError, match="contract mismatch"):
        completed(meta, contract({"batch_size": 8, "backend": "fake"}, [source]), [output], resume=True)
    source.write_text("changed")
    with pytest.raises(ValueError, match="contract mismatch"):
        completed(meta, contract({"batch_size": 4, "backend": "fake"}, [source]), [output], resume=True)
    source.write_text("source")
    output.write_text("tampered")
    with pytest.raises(ValueError, match="Output hash mismatch"):
        completed(meta, expected, [output], resume=True)


def test_edit_manifest_rejects_stale_or_altered_text():
    pairs = pd.DataFrame([{"pair_id": "x", "response_1": "**hello**", "response_2": "world"}])
    edits = build_edits(pairs, ["strip_markdown"])
    validate_edits(edits, pairs)
    with pytest.raises(ValueError, match="Stale or altered"):
        validate_edits(edits, pairs.assign(response_1="different"))
    bad = edits.copy()
    bad.loc[0, "edited_text"] = "wrong"
    with pytest.raises(ValueError, match="Stale or altered"):
        validate_edits(bad, pairs)


def test_preflight_intersects_token_retention_and_rejects_label_drift():
    base = [{"pair_id": "p1", "order": "12", "label": 1, "answer": "A", "messages": [{"content": "one"}]},
            {"pair_id": "p2", "order": "21", "label": 2, "answer": "A", "messages": [{"content": "two"}]}]
    augmented = [dict(base[0], messages=[{"content": "one plus added words"}]), base[1]]
    dev = [{"pair_id": "dev", "order": "12", "label": 1, "answer": "A", "messages": [{"content": "x"}]}]
    manifest = pd.DataFrame([{"pair_id": "p1", "partition": "train"},
                             {"pair_id": "p2", "partition": "train"},
                             {"pair_id": "dev", "partition": "development"}])
    kept, report = matched_examples(base, augmented, dev, manifest,
                                    lambda m: len(m[0]["content"].split()), 3)
    assert [r["pair_id"] for r in kept["train_plain"]] == ["p2"]
    assert [r["pair_id"] for r in kept["train_augmented"]] == ["p2"]
    assert report["plain_over_limit"] == 0 and report["augmented_over_limit"] == 1
    with pytest.raises(ValueError, match="labels differ"):
        matched_examples(base, [dict(augmented[0], answer="B"), augmented[1]], dev, manifest,
                         lambda m: 1, 3)


def test_review_gate_requires_two_matching_approved_sides(tmp_path):
    from judge_audit.edit_audit import prepare

    pairs = pd.DataFrame([{"pair_id": "p", "prompt": "Q", "response_1": "**first**",
                           "response_2": "**second**"}])
    edits = build_edits(pairs, ["strip_markdown"])
    edit_path = tmp_path / "edits.parquet"
    edits.to_parquet(edit_path)
    cases = prepare(edits, pairs, pd.DataFrame([{"pair_id": "p", "partition": "development"}]),
                    seed=42, per_side=1)
    sheet = cases.assign(meaning_preserved="yes", usefulness_preserved="yes", format_valid="yes",
                         removal_harms="uncertain", reason="")
    sheet.to_csv(tmp_path / "reviewer_a.csv", index=False)
    sheet.to_csv(tmp_path / "reviewer_b.csv", index=False)
    evidence = check_review(tmp_path, edit_path, ["strip_markdown"], 1)
    assert evidence["counts"]["strip_markdown:side1"]["accepted"] == 1
    sheet.loc[0, "format_valid"] = "no"
    sheet.to_csv(tmp_path / "reviewer_b.csv", index=False)
    with pytest.raises(ValueError, match="side rule fails"):
        check_review(tmp_path, edit_path, ["strip_markdown"], 1)
