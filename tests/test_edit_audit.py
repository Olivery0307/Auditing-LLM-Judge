import hashlib

import pandas as pd
import pytest

from judge_audit.edit_audit import prepare, summarize


def test_review_cases_are_development_only_and_require_two_ratings():
    edits = pd.DataFrame([{"pair_id": "p", "edit_id": "strip_markdown", "target_response": target,
                           "applicable": True, "edited_text": "Title", "original_chars": 8,
                           "edited_chars": 5,
                           "original_sha256": hashlib.sha256(("# Title" if target == 1 else "Other").encode()).hexdigest(),
                           "edited_sha256": hashlib.sha256(b"Title").hexdigest()}
                          for target in (1, 2)])
    pairs = pd.DataFrame([{"pair_id": "p", "prompt": "Question", "response_1": "# Title", "response_2": "Other"}])
    manifest = pd.DataFrame([{"pair_id": "p", "partition": "development"}])
    cases = prepare(edits, pairs, manifest, seed=42, per_side=1)
    assert set(cases.original_text) == {"# Title", "Other"}
    assert set(cases.other_response) == {"# Title", "Other"}
    sheet = cases.assign(meaning_preserved="yes", usefulness_preserved="yes", format_valid="yes",
                         removal_harms="uncertain", reason="")
    result = summarize(sheet, sheet)
    assert result.accepted_by_both.tolist() == [True, True]
    positive_control = sheet.assign(edit_id="content_removal", meaning_preserved="no",
                                    usefulness_preserved="no", removal_harms="yes")
    assert summarize(positive_control, positive_control).accepted_by_both.tolist() == [True, True]
    with pytest.raises(ValueError, match="development"):
        prepare(edits, pairs, manifest.assign(partition="audit"), seed=42, per_side=1)
    mt_manifest = pd.DataFrame([{"pair_id": "p", "partition": "mt_bench"}])
    assert len(prepare(edits, pairs, mt_manifest, seed=42, per_side=1, partition="mt_bench")) == 2
    with pytest.raises(ValueError, match="mt_bench"):
        prepare(edits, pairs, manifest, seed=42, per_side=1, partition="mt_bench")
