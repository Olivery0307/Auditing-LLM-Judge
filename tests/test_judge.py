import json
from unittest.mock import patch

import pandas as pd
import pytest

from judge_audit.backends import FakeBackend, OllamaBackend
from judge_audit.items import (
    helpsteer_items,
    mt_bench_items,
    mt_bench_pairs,
    select_pairs,
)
from judge_audit.judge import _resolve_revision, judge_items, p_first
from judge_audit.perturb import build_edits
from judge_audit.prompts import render


def pairs():
    turns = json.dumps([{"role": "user", "content": "Question?"}])
    return pd.DataFrame([
        {"pair_id": "p1", "turns": turns, "response_1": "short", "response_2": "a much longer answer " * 20,
         "audit_eligible": True},
        {"pair_id": "p2", "turns": turns, "response_1": "x", "response_2": "y", "audit_eligible": True},
        {"pair_id": "p3", "turns": turns, "response_1": "x", "response_2": "z", "audit_eligible": True},
    ])


def manifest():
    return pd.DataFrame({"pair_id": ["p1", "p2", "p3"], "partition": ["train", "development", "audit"]})


def test_render_swaps_responses_and_keeps_context():
    item = helpsteer_items(pairs().head(1), "h1h3")[0]
    first = render(item, (1, 2), "baseline_v1")[-1]["content"]
    swapped = render(item, (2, 1), "baseline_v1")[-1]["content"]
    assert first.index("short") < first.index("longer")
    assert swapped.index("longer") < swapped.index("short")
    assert "User: Question?" in first and first.endswith("A or B.")
    assert "order of importance" in render(item, (1, 2), "rubric_v1")[-1]["content"]


def test_verdicts_map_back_to_original_response():
    items = helpsteer_items(pairs().head(1), "h1h3")
    result = judge_items(items, FakeBackend(position_bias=0.0, length_weight=5.0), prompt_id="baseline_v1")
    assert result.order.tolist() == ["12", "21"]
    assert (result.verdict == 2).all()          # longer response wins in both orders
    assert result.p_response_2.gt(0.5).all()
    assert p_first(0.0, float("-inf")) == 1.0


def test_position_bias_shows_up_as_a_flip():
    items = helpsteer_items(pairs().iloc[[1]], "h1h3")   # equal-length responses
    result = judge_items(items, FakeBackend(position_bias=1.0, length_weight=0.0), prompt_id="baseline_v1")
    assert result.verdict.tolist() == [1, 2]       # always picks whatever is shown first


def test_edits_create_extra_items():
    edits = pd.DataFrame([{"pair_id": "p1", "edit_id": "lengthen_filler", "target_response": 1,
                           "applicable": True, "edited_text": "short, but longer now"},
                          {"pair_id": "p1", "edit_id": "format_bullets", "target_response": 1,
                           "applicable": False, "edited_text": "short"}])
    items = helpsteer_items(pairs().head(1), "h1h3", edits)
    assert [(i.edit_id, i.target_response) for i in items] == [("none", 0), ("lengthen_filler", 1)]
    assert items[1].response_1 == "short, but longer now" and items[1].response_2 == items[0].response_2


def test_select_pairs_enforces_partitions():
    ranking = pd.DataFrame({"pair_id": ["p1"], "margin_group": ["1"], "rank": [1]})
    assert select_pairs(pairs(), manifest(), ranking, source="h1h3", k=1).pair_id.tolist() == ["p1"]
    assert select_pairs(pairs(), manifest(), None, source="development").pair_id.tolist() == ["p2"]
    assert select_pairs(pairs(), manifest(), None, source="audit").pair_id.tolist() == ["p3"]
    bad = pd.DataFrame({"pair_id": ["p2"], "margin_group": ["1"], "rank": [1]})
    with pytest.raises(ValueError, match="development"):
        select_pairs(pairs(), manifest(), bad, source="h1h3", k=1)


def test_h2_selects_all_common_support_and_no_development():
    frame = pairs().assign(absolute_mean_margin_raw=[1.2, 1.1, 1.2],
                           n_annotators=[4, 4, 4], margin_group=["contested", "contested", "1"])
    partitions = pd.DataFrame({"pair_id": ["p1", "p2", "p3"],
                               "partition": ["train", "development", "audit"]})
    ranking = pd.DataFrame({"pair_id": ["p1", "p3"], "margin_group": ["contested", "1"], "rank": [50, 100]})
    selected = select_pairs(frame, partitions, ranking, source="h2", k=1)
    assert set(selected.pair_id) == {"p1", "p3"}


def test_mt_bench_turn2_keeps_each_sides_context():
    def conv(answer1, answer2):
        return json.dumps([{"role": "user", "content": "q1"}, {"role": "assistant", "content": answer1},
                           {"role": "user", "content": "q2"}, {"role": "assistant", "content": answer2}])
    frame = pd.DataFrame([{"comparison_id": "c", "conversation_1": conv("m1 t1", "m1 t2"),
                           "conversation_2": conv("m2 t1", "m2 t2")}])
    item = mt_bench_items(frame)[0]
    assert (item.response_1, item.response_2) == ("m1 t2", "m2 t2")
    text = render(item, (1, 2), "baseline_v1")[-1]["content"]
    assert "[Conversation A]" in text and "m1 t1" in text and "m2 t1" in text


def test_mt_bench_edits_replace_only_the_final_reply():
    def conv(answer1, answer2):
        return json.dumps([{"role": "user", "content": "q1"}, {"role": "assistant", "content": answer1},
                           {"role": "user", "content": "q2"}, {"role": "assistant", "content": answer2}])
    frame = pd.DataFrame([{"comparison_id": "c", "conversation_1": conv("**m1 t1**", "**m1 t2**"),
                           "conversation_2": conv("m2 t1", "m2 t2")}])
    base = mt_bench_pairs(frame)
    assert base.iloc[0].to_dict() == {"pair_id": "c", "prompt": "q2", "response_1": "**m1 t2**", "response_2": "m2 t2"}
    edits = build_edits(base, ["strip_markdown"])
    items = mt_bench_items(frame, edits)
    edited = [i for i in items if i.edit_id == "strip_markdown"]
    assert len(items) == 2 and len(edited) == 1   # response 2 has no Markdown: not applicable
    assert (edited[0].response_1, edited[0].response_2) == ("m1 t2", "m2 t2")
    assert edited[0].context_1 == items[0].context_1   # the turn-1 answer "**m1 t1**" is untouched
    with pytest.raises(ValueError, match="unknown comparisons"):
        mt_bench_items(frame, edits.assign(pair_id="other"))


def test_ollama_first_token_logprobs_flow_through_judge():
    def response(method, path, payload=None):
        if path == "/api/tags":
            return {"models": [{"name": "small:test", "digest": "sha256:test"}]}
        assert method == "POST" and payload["options"]["num_predict"] == 1
        return {"prompt_eval_count": 42, "logprobs": [{"token": "A", "logprob": -0.1,
                "top_logprobs": [{"token": "A", "logprob": -0.1}, {"token": "B", "logprob": -2.1}]}]}
    with patch.object(OllamaBackend, "_request", side_effect=response, autospec=False):
        backend = OllamaBackend("small:test")
        rows = judge_items(helpsteer_items(pairs().head(1), "development"), backend, prompt_id="baseline_v1")
    assert backend.model_revision == "sha256:test"
    assert rows.verdict.tolist() == [1, 2]
    assert rows.n_input_tokens.tolist() == [42, 42]
    assert not rows.skip_reason.any()


def test_remote_model_run_requires_recorded_revision_when_lookup_fails():
    with patch("huggingface_hub.HfApi") as api:
        api.return_value.model_info.side_effect = OSError("offline")
        with pytest.raises(RuntimeError, match="pinned --revision"):
            _resolve_revision("Qwen/example", None)
        assert _resolve_revision("Qwen/example", "full-commit-sha") == "full-commit-sha"
