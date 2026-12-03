import pandas as pd
import pytest

from judge_audit.replay import replay_flips, replay_table


def run(values):
    return pd.DataFrame([{"item_id": item, "order": order, "edit_id": "none", "target_response": 0,
                          "p_response_2": p, "verdict": 2 if p >= 0.5 else 1}
                         for (item, order), p in values.items()])


def test_replay_counts_verdict_changes_between_identical_inputs():
    original = run({("a", "12"): 0.51, ("a", "21"): 0.9, ("b", "12"): 0.2, ("b", "21"): 0.3})
    edited = pd.DataFrame([{"item_id": "a", "order": "12", "edit_id": "strip_markdown", "target_response": 1,
                            "p_response_2": 0.1, "verdict": 1}])
    replay = run({("a", "12"): 0.49, ("a", "21"): 0.9, ("b", "12"): 0.2, ("b", "21"): 0.3})
    m = replay_flips(pd.concat([original, edited]), replay)   # edited rows in the original are ignored
    assert m.replay_flip.tolist() == [1.0, 0.0, 0.0, 0.0]
    rows = {r["measure"]: r for r in replay_table(m, pd.Series({"a": "p1", "b": "p2"}), "run", 50, {})}
    assert rows["replay_flip"]["estimate"] == 0.25
    assert rows["abs_p_change_max"]["estimate"] == pytest.approx(0.02)


def test_replay_must_cover_the_same_inputs():
    original = run({("a", "12"): 0.6, ("a", "21"): 0.6})
    with pytest.raises(ValueError, match="exactly the original"):
        replay_flips(original, run({("a", "12"): 0.6}))
