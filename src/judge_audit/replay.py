"""Compare a replay of identical inputs with the original run: how often does the verdict change by itself?

A replay judges the same unedited items with the same model, prompt and precision, changing only the batch
arrangement (`judge --batch-size`). In bf16 a different batch can shift the probabilities slightly, which
can flip a near-50/50 pair. The replay flip rate is the run-to-run noise floor for every edit flip rate,
including the `neutral_whitespace` no-op (DECISIONS #12).

  uv run python -m judge_audit.replay \
    --pair results/h1h3/qwen7b_baseline.parquet results/replay/qwen7b_h1h3.parquet \
    --out reports/replay

CIs resample prompt clusters, as in the analysis.
"""
from __future__ import annotations

import argparse
import json
from pathlib import Path

import pandas as pd

from .analysis import Bootstrap, check_judgments, run_label, summary

KEY = ["item_id", "order"]


def replay_flips(original: pd.DataFrame, replay: pd.DataFrame) -> pd.DataFrame:
    """One row per unedited (item, order) scored in both runs: did the verdict change, and by how much did p move?"""
    cols = KEY + ["verdict", "p_response_2"]
    a = original.loc[original.edit_id == "none", cols]
    b = replay.loc[replay.edit_id == "none", cols]
    if set(map(tuple, a[KEY].to_numpy())) != set(map(tuple, b[KEY].to_numpy())):
        raise ValueError("The replay must judge exactly the original's unedited items in both orders")
    m = a.merge(b, on=KEY, suffixes=("", "_replay"), validate="one_to_one")
    m = m[(m.verdict > 0) & (m.verdict_replay > 0)].copy()
    m["replay_flip"] = (m.verdict != m.verdict_replay).astype(float)
    m["abs_p_change"] = (m.p_response_2 - m.p_response_2_replay).abs()
    return m


def replay_table(m: pd.DataFrame, clusters: pd.Series, run: str, n_boot: int, meta: dict) -> list[dict]:
    boot = Bootstrap(m.item_id.map(clusters), n_boot=n_boot)
    rows = [{"run": run, "measure": "replay_flip", "n": len(m), **summary(*boot.mean(m.replay_flip))},
            {"run": run, "measure": "abs_p_change_mean", "n": len(m), **summary(*boot.mean(m.abs_p_change))}]
    rows.append({"run": run, "measure": "abs_p_change_max", "n": len(m),
                 "estimate": round(float(m.abs_p_change.max()), 6)})
    for row in rows:
        row.update(meta)
    return rows


def main() -> None:
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("--pair", nargs=2, action="append", required=True, metavar=("ORIGINAL", "REPLAY"),
                   help="An original judgment parquet and its replay; repeat for each model")
    p.add_argument("--manifest", default="data/splits/helpsteer_manifest.csv")
    p.add_argument("--n-boot", type=int, default=1000)
    p.add_argument("--out", required=True)
    a = p.parse_args()
    clusters = pd.read_csv(a.manifest, keep_default_na=False).set_index("pair_id").prompt_hash
    rows = []
    for original_path, replay_path in a.pair:
        original_path, replay_path = Path(original_path), Path(replay_path)
        meta_a = json.loads(original_path.with_suffix(".json").read_text())
        meta_b = json.loads(replay_path.with_suffix(".json").read_text())
        for field in ("model", "model_revision", "dtype", "prompt_id", "prompt_sha", "adapter", "source"):
            if meta_a.get(field) != meta_b.get(field):
                raise ValueError(f"{replay_path}: {field} differs from the original ({meta_a.get(field)!r} vs "
                                 f"{meta_b.get(field)!r}); a replay may change only the batch arrangement")
        contract_a, contract_b = meta_a.get("contract", {}), meta_b.get("contract", {})
        if contract_a or contract_b:
            if contract_a.get("source_sha256") != contract_b.get("source_sha256"):
                raise ValueError("Replay source code differs from the original run")
            shared = set(contract_a.get("inputs", {})) & set(contract_b.get("inputs", {}))
            if not shared:
                raise ValueError("Replay and original have no shared recorded input files")
            if any(contract_a["inputs"][path] != contract_b["inputs"][path] for path in shared):
                raise ValueError("Replay input data differs from the original run")
        original, replay = pd.read_parquet(original_path), pd.read_parquet(replay_path)
        run = run_label(meta_a)
        check_judgments(original, run)
        check_judgments(replay, run + " (replay)")
        rows += replay_table(replay_flips(original, replay), clusters, run, a.n_boot,
                             {"batch_size_original": meta_a.get("batch_size"), "batch_size_replay": meta_b.get("batch_size")})
    out = Path(a.out)
    out.mkdir(parents=True, exist_ok=True)
    pd.DataFrame(rows).to_csv(out / "replay.csv", index=False)
    print(pd.DataFrame(rows).to_string(index=False))


if __name__ == "__main__":
    main()
