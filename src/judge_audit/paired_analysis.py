"""Paired, prompt/question-clustered contrasts on the exact same judged items.

Use real judgment parquet files from one run. A contrast keeps only items scored in both
conditions and reports that matched denominator. It does not turn three training seeds
into a population-level confidence interval.
"""
from __future__ import annotations

import argparse
import json
import re
from pathlib import Path

import numpy as np
import pandas as pd

from .analysis import (
    Bootstrap,
    add_agreement,
    check_judgments,
    edit_level,
    mt_bench_info,
    mt_bench_reference,
    pair_level,
    summary,
)


def paired_difference(left: pd.DataFrame, right: pd.DataFrame, keys: list[str],
                      *, n_boot: int = 1000, item_weights: pd.Series | None = None) -> dict:
    """Each input has keys, `value`, `cluster`; difference is right minus left."""
    if left.duplicated(keys).any() or right.duplicated(keys).any():
        raise ValueError("Duplicate keys in paired comparison")
    m = left[keys + ["value", "cluster"]].merge(right[keys + ["value", "cluster"]], on=keys,
                                                  suffixes=("_left", "_right"), validate="one_to_one")
    m = m[m.value_left.notna() & m.value_right.notna()].copy()
    if m.empty:
        return {"n": 0, "estimate": np.nan, "ci_low": np.nan, "ci_high": np.nan, "valid_draws": 0}
    if not (m.cluster_left == m.cluster_right).all():
        raise ValueError("Matched items have different clusters")
    weights = None if item_weights is None else m.item_id.map(item_weights).to_numpy()
    if weights is not None and np.isnan(weights).any():
        raise ValueError("Missing item weights in paired comparison")
    point, draws = Bootstrap(m.cluster_left, n_boot=n_boot, unit_weights=weights).mean(m.value_right - m.value_left)
    return {"n": len(m), **summary(point, draws)}


def _metric(frame: pd.DataFrame, name: str) -> pd.DataFrame:
    return frame[["item_id", "cluster", name]].rename(columns={name: "value"})


def _edit_metric(frame: pd.DataFrame, edit_id: str, col: str = "edit_flip") -> pd.DataFrame:
    return frame.loc[frame.edit_id == edit_id, ["item_id", "target_response", "cluster", col]].rename(columns={col: "value"})


def _condition(meta: dict) -> tuple[str, str | None]:
    adapter = Path(meta["adapter"]).parent.name if meta.get("adapter") else "base"
    match = re.fullmatch(r"(plain|augmented)_seed(\d+)", adapter)
    if match:
        return match.group(1), match.group(2)
    return ("rubric" if meta["prompt_id"] == "rubric_v1" else "base"), None


def analyze_pairs(paths: list[Path], pairs: pd.DataFrame, manifest: pd.DataFrame,
                  mt: pd.DataFrame, ranking: pd.DataFrame, *, n_boot: int = 1000) -> pd.DataFrame:
    hs = pairs.merge(manifest[["pair_id", "prompt_hash"]], on="pair_id", validate="one_to_one").set_index("pair_id")
    ref = mt_bench_reference(mt)
    mt_info = mt_bench_info(mt)
    cache, rows = {}, []
    for path in paths:
        meta = json.loads(path.with_suffix(".json").read_text())
        source = meta["source"]
        if source not in ("h1h3", "audit", "mt_bench"):
            continue
        judgments = pd.read_parquet(path)
        check_judgments(judgments, str(path))
        base, edits = pair_level(judgments), edit_level(judgments)
        if source == "mt_bench":
            base["cluster"] = base.item_id.map(mt_info.question_id)
            agreed = add_agreement(base[base.item_id.isin(ref.index)], ref.share_1, ref.share_2)
        else:
            base["cluster"] = base.item_id.map(hs.prompt_hash)
            agreed = add_agreement(base, hs.vote_share_response_1, hs.vote_share_response_2)
        base["position_consistency"] = 1 - base.position_flip
        edits["cluster"] = edits.item_id.map(base.set_index("item_id").cluster)
        condition, seed = _condition(meta)
        model = meta["model"].split("/")[-1] if meta.get("model") else path.stem.split("_")[0]
        key = (source, model, condition, seed)
        if key in cache:
            raise ValueError(f"Duplicate run condition {key}; pass one run per condition")
        cache[key] = (base, agreed, edits)
        if source in ("audit", "mt_bench"):
            contrast = paired_difference(_metric(agreed, "agreement_single"),
                                         _metric(agreed, "agreement_balanced"), ["item_id"], n_boot=n_boot)
            rows.append({"source": source, "model": model, "left": f"{condition}_single_order",
                         "right": f"{condition}_order_balanced", "seed": seed,
                         "measure": "agreement", **contrast})
        if source == "h1h3" and len(edits):
            groups = base.item_id.map(hs.margin_group)
            sample_counts = groups.value_counts()
            pool_counts = ranking.margin_group.value_counts()
            weights = pd.Series((groups.map(pool_counts) / groups.map(sample_counts)).to_numpy(), index=base.item_id)
            for treatment in ("format_bullets", "strip_markdown", "lengthen_filler", "content_removal"):
                contrast = paired_difference(_edit_metric(edits, "neutral_whitespace"),
                                             _edit_metric(edits, treatment), ["item_id", "target_response"],
                                             n_boot=n_boot, item_weights=weights)
                rows.append({"source": source, "model": model, "left": "neutral_whitespace",
                             "right": treatment, "seed": None, "measure": "edit_flip", **contrast})
    for (source, model, condition, seed), right in cache.items():
        if source not in ("audit", "mt_bench") or condition == "base":
            continue
        targets = [("base", None)]
        if condition == "augmented":
            targets.append(("plain", seed))
        for left_condition, left_seed in targets:
            key = (source, model, left_condition, left_seed)
            if key not in cache:
                continue
            left = cache[key]
            for measure, index in (("agreement_single", 1), ("agreement_balanced", 1),
                                   ("position_consistency", 0)):
                contrast = paired_difference(_metric(left[index], measure), _metric(right[index], measure),
                                             ["item_id"], n_boot=n_boot)
                rows.append({"source": source, "model": model, "left": left_condition,
                             "right": condition, "seed": seed, "measure": measure, **contrast})
            edits = set(left[2].edit_id) & set(right[2].edit_id)
            for edit_id in sorted(edits):
                for measure in ("edit_flip", "edit_flip_balanced"):
                    contrast = paired_difference(_edit_metric(left[2], edit_id, measure),
                                                 _edit_metric(right[2], edit_id, measure),
                                                 ["item_id", "target_response"], n_boot=n_boot)
                    rows.append({"source": source, "model": model, "left": left_condition,
                                 "right": condition, "seed": seed,
                                 "measure": f"{measure}_{edit_id}", **contrast})
    return pd.DataFrame(rows)


def seed_summary(frame: pd.DataFrame) -> pd.DataFrame:
    """Training-seed spread of paired point differences; no population CI is implied."""
    columns = ["source", "model", "left", "right", "measure", "n_seeds", "mean_difference", "sd_difference"]
    if frame.empty:
        return pd.DataFrame(columns=columns)
    seeds = frame[frame.seed.notna() & frame.estimate.notna()]
    if seeds.empty:
        return pd.DataFrame(columns=columns)
    grouped = seeds.groupby(columns[:5]).estimate.agg(n_seeds="size", mean_difference="mean",
                                                     sd_difference="std").reset_index()
    return grouped[grouped.n_seeds >= 2][columns].round(4)


def main() -> None:
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--runs", nargs="+", required=True)
    p.add_argument("--pairs", default="data/processed/helpsteer_pairs.parquet")
    p.add_argument("--manifest", default="data/splits/helpsteer_manifest.csv")
    p.add_argument("--mt-bench", default="data/processed/mt_bench_judgments.parquet")
    p.add_argument("--ranking", default="data/splits/h1h3_ranking.csv")
    p.add_argument("--n-boot", type=int, default=1000)
    p.add_argument("--out", required=True)
    a = p.parse_args()
    result = analyze_pairs([Path(x) for x in a.runs], pd.read_parquet(a.pairs),
                           pd.read_csv(a.manifest, keep_default_na=False), pd.read_parquet(a.mt_bench),
                           pd.read_csv(a.ranking, dtype={"margin_group": str}),
                           n_boot=a.n_boot)
    out = Path(a.out)
    out.mkdir(parents=True, exist_ok=True)
    result.to_csv(out / "paired.csv", index=False)
    seed_summary(result).to_csv(out / "paired_seeds.csv", index=False)
    print(f"Wrote {len(result)} matched contrasts to {out / 'paired.csv'} and seed spread to paired_seeds.csv")


if __name__ == "__main__":
    main()
