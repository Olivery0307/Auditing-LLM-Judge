import pandas as pd
import pytest

from judge_audit.paired_analysis import analyze_pairs, paired_difference, seed_summary


def test_paired_contrast_uses_matched_items_and_clusters():
    left = pd.DataFrame({"item_id": ["a", "b", "c"], "cluster": [1, 1, 2], "value": [0.0, 1.0, 1.0]})
    right = pd.DataFrame({"item_id": ["a", "b", "d"], "cluster": [1, 1, 3], "value": [1.0, 1.0, 0.0]})
    result = paired_difference(left, right, ["item_id"], n_boot=30)
    assert result["n"] == 2 and result["estimate"] == 0.5
    assert result["valid_draws"] == 30
    with pytest.raises(ValueError, match="different clusters"):
        paired_difference(left, right.assign(cluster=[2, 1, 3]), ["item_id"], n_boot=30)


def test_h4_plain_augmented_is_paired_by_seed(tmp_path):
    import json

    paths = []
    for condition, verdict in (("base", 1), ("plain_seed1", 2), ("augmented_seed1", 1)):
        path = tmp_path / f"{condition}.parquet"
        rows = [{"item_id": item, "order": order, "edit_id": "none", "target_response": 0,
                 "verdict": verdict, "p_response_2": 0.9 if verdict == 2 else 0.1}
                for item in ("p1", "p2") for order in ("12", "21")]
        pd.DataFrame(rows).to_parquet(path)
        path.with_suffix(".json").write_text(json.dumps({"source": "audit", "model": "Qwen/example",
            "prompt_id": "baseline_v1",
            "adapter": None if condition == "base" else f"results/lora/{condition}/adapter"}))
        paths.append(path)
    pairs = pd.DataFrame([{"pair_id": "p1", "vote_share_response_1": 1.0,
                           "vote_share_response_2": 0.0, "margin_group": "1"},
                          {"pair_id": "p2", "vote_share_response_1": 1.0,
                           "vote_share_response_2": 0.0, "margin_group": "1"}])
    manifest = pd.DataFrame([{"pair_id": "p1", "prompt_hash": "h1"},
                             {"pair_id": "p2", "prompt_hash": "h2"}])
    mt = pd.DataFrame([{"comparison_id": "unused", "winner": "model_1", "question_id": 1,
                        "turn": 1, "has_empty_response": False}])
    result = analyze_pairs(paths, pairs, manifest, mt,
                           pd.DataFrame({"margin_group": ["1"]}), n_boot=30)
    contrast = result[(result.left == "plain") & (result.right == "augmented") &
                      (result.measure == "agreement_single")].iloc[0]
    assert contrast.seed == "1" and contrast.n == 2 and contrast.estimate == 1.0


def test_seed_summary_reports_spread_of_paired_effects():
    frame = pd.DataFrame([{"source": "audit", "model": "Qwen", "left": "plain", "right": "augmented",
                           "measure": "edit_flip", "seed": str(seed), "estimate": effect}
                          for seed, effect in ((1, -0.1), (2, 0.0), (3, 0.1))])
    result = seed_summary(frame).iloc[0]
    assert result.n_seeds == 3 and result.mean_difference == pytest.approx(0.0)
    assert result.sd_difference == pytest.approx(0.1)
