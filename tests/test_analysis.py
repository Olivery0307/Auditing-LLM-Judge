import numpy as np
import pandas as pd
import pytest

from judge_audit.analysis import (
    Bootstrap,
    _standardized_difference,
    add_agreement,
    check_judgments,
    edit_level,
    h4_seed_summary,
    h4_table,
    mt_bench_reference,
    pair_level,
    run_label,
    summary,
)


def judgment(item, order, p2, edit="none", target=0):
    verdict = 2 if p2 >= 0.5 else 1
    return {"item_id": item, "order": order, "p_response_2": p2, "verdict": verdict, "edit_id": edit,
            "target_response": target}


def test_pair_level_flips_and_first_position():
    j = pd.DataFrame([
        judgment("a", "12", 0.9), judgment("a", "21", 0.8),   # stable: response 2 both times
        judgment("b", "12", 0.2), judgment("b", "21", 0.7),   # flips: always picks the first shown
    ])
    d = pair_level(j).set_index("item_id")
    assert d.position_flip.to_dict() == {"a": 0.0, "b": 1.0}
    assert d.prefers_first["b"] == 1.0 and d.prefers_first["a"] == 0.5
    assert d.verdict_balanced["b"] == 1          # (0.2 + 0.7) / 2 = 0.45


def test_edit_level_flip_and_shift_toward_edited_response():
    j = pd.DataFrame([
        judgment("a", "12", 0.4), judgment("a", "21", 0.4),
        judgment("a", "12", 0.6, "lengthen_filler", 2), judgment("a", "21", 0.3, "lengthen_filler", 2),
    ])
    e = edit_level(j).iloc[0]
    assert e.edit_flip == 0.5
    assert e.shift_to_edited == pytest.approx(((0.6 - 0.4) + (0.3 - 0.4)) / 2)


def test_agreement_uses_vote_share_of_chosen_response():
    d = pd.DataFrame({"item_id": ["a"], "verdict_12": [2], "verdict_21": [1], "verdict_balanced": [2]})
    out = add_agreement(d, pd.Series({"a": 0.25}), pd.Series({"a": 0.75}))
    assert out.agreement_single[0] == pytest.approx(0.5)
    assert out.agreement_balanced[0] == pytest.approx(0.75)


def test_agreement_ceiling_is_the_majority_vote_share():
    # A judge that always picks the majority scores 1 on unanimous pairs and the majority share on split ones.
    d = pd.DataFrame({"item_id": ["u", "s", "t"], "verdict_12": [1, 1, 1], "verdict_21": [1, 1, 1],
                      "verdict_balanced": [1, 1, 1]})
    out = add_agreement(d, pd.Series({"u": 0.0, "s": 2 / 3, "t": 0.5}), pd.Series({"u": 1.0, "s": 1 / 3, "t": 0.5}))
    assert out.agreement_ceiling.tolist() == pytest.approx([1.0, 2 / 3, 0.5])
    assert (out.agreement_single <= out.agreement_ceiling).all()


def test_bootstrap_point_and_interval():
    x = np.r_[np.zeros(50), np.ones(50)]
    point, boots = Bootstrap(np.arange(100), n_boot=500).mean(x)
    assert point == pytest.approx(0.5)
    assert np.percentile(boots, 2.5) < 0.5 < np.percentile(boots, 97.5)
    weighted, _ = Bootstrap(np.arange(100), unit_weights=np.r_[np.full(50, 3.0), np.ones(50)]).mean(x)
    assert weighted == pytest.approx(0.25)


def test_standardized_difference_removes_stratum_mix():
    # Within each stratum contested pairs flip 0.2 more, but contested pairs sit mostly in the
    # high-flip stratum, so the raw difference is larger than 0.2.
    rows = []
    for stratum, base, n_c, n_u in (("low", 0.1, 10, 90), ("high", 0.5, 90, 10)):
        rows += [(stratum, True, base + 0.2)] * n_c + [(stratum, False, base)] * n_u
    f = pd.DataFrame(rows, columns=["stratum", "contested", "x"])
    boot = Bootstrap(np.arange(len(f)), n_boot=200)
    point, boots, n = _standardized_difference(boot, f.x.to_numpy(), f.contested.to_numpy(), f.stratum.to_numpy())
    raw = f[f.contested].x.mean() - f[~f.contested].x.mean()
    assert raw > 0.4 and point == pytest.approx(0.2) and n == 200
    assert np.nanmean(boots) == pytest.approx(0.2, abs=1e-5)


def test_mt_bench_reference_ignores_ties():
    mt = pd.DataFrame({"comparison_id": ["c", "c", "c", "t"], "winner": ["model_2", "model_1", "tie", "tie"],
                       "question_id": [1, 1, 1, 2], "turn": [1, 1, 1, 1],
                       "has_empty_response": [False, False, False, True]})
    ref = mt_bench_reference(mt)
    assert ref.loc["c", "share_2"] == 0.5 and ref.loc["c", "n"] == 2
    assert ref.loc["c", "n_total"] == 3
    assert "t" not in ref.index


def test_lora_seed_labels_and_summary_keep_runs_distinct():
    meta = {"model": "Qwen/Model", "backend": "transformers", "prompt_id": "baseline_v1",
            "adapter": "results/lora/augmented_seed1/adapter"}
    label = run_label(meta)
    assert label == "Model / baseline_v1 / augmented_seed1"
    rows = pd.DataFrame([{"run": label.replace("seed1", f"seed{seed}"), "source": "mt_bench",
                          "measure": "agreement_single", "estimate": value}
                         for seed, value in ((1, 0.6), (2, 0.8), (3, 0.7))])
    result = h4_seed_summary(rows)
    assert result.n_seeds.tolist() == [3]
    assert result["mean"].iloc[0] == pytest.approx(0.7)
    assert result["sd"].iloc[0] == pytest.approx(0.1)


def test_check_judgments_accepts_complete_runs_with_skips():
    j = pd.DataFrame([judgment("a", "12", 0.9), judgment("a", "21", 0.8),
                      judgment("a", "12", 0.7, "strip_markdown", 1), judgment("a", "21", 0.6, "strip_markdown", 1)])
    j.loc[1, "verdict"] = 0   # a skipped judgment is recorded, not missing
    check_judgments(j, "run")


@pytest.mark.parametrize("rows, message", [
    ([judgment("a", "12", 0.9), judgment("a", "12", 0.8), judgment("a", "21", 0.8)], "duplicate"),
    ([judgment("a", "12", 0.9)], "lack exactly the orders"),
    ([judgment("a", "12", 0.9), judgment("a", "21", 0.8),
      judgment("b", "12", 0.7, "strip_markdown", 1), judgment("b", "21", 0.6, "strip_markdown", 1)], "no unedited"),
])
def test_check_judgments_fails_closed(rows, message):
    with pytest.raises(ValueError, match=message):
        check_judgments(pd.DataFrame(rows), "run")


def test_balanced_edit_flip_uses_the_order_averaged_verdict():
    j = pd.DataFrame([
        judgment("a", "12", 0.6), judgment("a", "21", 0.3),                                  # balanced 0.45 -> 1
        judgment("a", "12", 0.9, "format_bullets", 2), judgment("a", "21", 0.55, "format_bullets", 2),  # 0.725 -> 2
        judgment("a", "12", 0.4, "strip_markdown", 1), judgment("a", "21", 0.45, "strip_markdown", 1),  # 0.425 -> 1
    ])
    e = edit_level(j).set_index("edit_id")
    assert e.loc["format_bullets", "edit_flip"] == 0.5 and e.loc["format_bullets", "edit_flip_balanced"] == 1.0
    assert e.loc["strip_markdown", "edit_flip"] == 0.5 and e.loc["strip_markdown", "edit_flip_balanced"] == 0.0


def test_balanced_edit_flip_needs_both_orders():
    j = pd.DataFrame([
        judgment("a", "12", 0.6), judgment("a", "21", 0.3),
        judgment("a", "12", 0.9, "format_bullets", 2), judgment("a", "21", 0.3, "format_bullets", 2),
    ])
    j.loc[3, "verdict"] = 0   # edited pair skipped in one order
    assert np.isnan(edit_level(j).edit_flip_balanced.iloc[0])


def test_summary_counts_valid_draws():
    out = summary(0.5, np.array([0.1, np.nan, 0.9, 0.5]))
    assert out["valid_draws"] == 3 and out["ci_low"] < 0.5 < out["ci_high"]


def test_standardized_difference_skips_tiny_strata():
    # A 4-pair stratum would empty one arm in many draws; it is left out, so every draw stays valid.
    rows = [("big", True, 0.3)] * 40 + [("big", False, 0.1)] * 40 + [("tiny", True, 1.0)] * 2 + [("tiny", False, 0.0)] * 2
    f = pd.DataFrame(rows, columns=["stratum", "contested", "x"])
    boot = Bootstrap(np.arange(len(f)), n_boot=300)
    point, boots, n = _standardized_difference(boot, f.x.to_numpy(), f.contested.to_numpy(), f.stratum.to_numpy())
    assert point == pytest.approx(0.2) and n == 80
    assert np.isfinite(boots).all()


def test_mt_bench_stability_uses_every_comparison_and_agreement_only_directional():
    stability = pd.DataFrame({"item_id": ["c", "t"], "position_flip": [0.0, 1.0], "turn": [1, 2],
                              "cluster": [1, 2]})
    d = stability[stability.item_id == "c"].assign(agreement_single=[0.8], agreement_balanced=[0.8],
                                                    agreement_ceiling=[1.0], n_total=[3], has_empty_response=[False])
    rows = {r["measure"]: r for r in h4_table(d, pd.DataFrame(), "run", "mt_bench", 50, stability)}
    assert rows["agreement_single"]["n"] == 1
    assert rows["agreement_ceiling"]["estimate"] == 1.0 and rows["agreement_ceiling_n_ge_2"]["n"] == 1
    assert rows["position_consistency"]["n"] == 2 and rows["position_consistency"]["estimate"] == 0.5
    assert rows["position_consistency_turn2"]["n"] == 1 and rows["position_consistency_turn2"]["estimate"] == 0.0
