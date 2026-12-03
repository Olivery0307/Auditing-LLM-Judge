"""Write a text-free run manifest: input and output hashes, compute records and LoRA training lineage.

Run it where the run's files are (the GPU VM, or wherever `results/` was copied):

  uv run python -m judge_audit.manifest --results results --data data --out results_summary/<date>/manifest
  uv run --group model python -m judge_audit.manifest ... --tokenizer Qwen/Qwen2.5-1.5B-Instruct  # adds token counts

Outputs (IDs, hashes, counts and timings only; no dataset text):
  inputs.csv      SHA-256 and size of every prepared data file used by the run
  compute.csv     one row per judge run: settings, judgments, wall/load seconds, peak memory,
                  per-batch seconds per judgment (median, p95, max), output hash
  training.csv    one row per LoRA run: examples kept and skipped, optimizer steps, best dev checkpoint, time
  lora_data.csv   plain vs augmented training data: examples, pairs, applied edits, characters
                  (and tokens, examples over the length limit and retained pairs with --tokenizer)
  MANIFEST.md     the code commit and a short summary of the above
"""
from __future__ import annotations

import argparse
import hashlib
import json
import subprocess
from pathlib import Path

import numpy as np
import pandas as pd

DATA_FILES = ("processed/helpsteer_pairs.parquet", "processed/mt_bench_judgments.parquet",
              "splits/helpsteer_manifest.csv", "splits/h1h3_ranking.csv")
DATA_GLOBS = ("perturbations/*.parquet", "lora/*.jsonl", "lora/meta.json")


def sha256(path: Path) -> str:
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for block in iter(lambda: f.read(1 << 20), b""):
            h.update(block)
    return h.hexdigest()


def input_table(data: Path) -> pd.DataFrame:
    paths = [data / f for f in DATA_FILES] + sorted(p for g in DATA_GLOBS for p in data.glob(g))
    rows = [{"file": str(p), "bytes": p.stat().st_size, "sha256": sha256(p)} for p in paths if p.exists()]
    return pd.DataFrame(rows, columns=["file", "bytes", "sha256"])


def compute_table(results: Path) -> pd.DataFrame:
    rows = []
    for meta_path in sorted(results.rglob("*.json")):
        out = meta_path.with_suffix(".parquet")
        if meta_path.name == "training.json" or not out.exists():
            continue
        meta = json.loads(meta_path.read_text())
        if "judgments" not in meta:
            continue
        seconds = pd.read_parquet(out, columns=["seconds"]).seconds.to_numpy(dtype=float)
        peak = meta.get("peak_device_memory_bytes")
        rows.append({
            "run": str(out.relative_to(results)), "source": meta.get("source"), "model": meta.get("model"),
            "model_revision": meta.get("model_revision"), "dtype": meta.get("dtype"), "adapter": meta.get("adapter"),
            "prompt_id": meta.get("prompt_id"), "batch_size": meta.get("batch_size"), "items": meta.get("items"),
            "judgments": meta.get("judgments"), "skipped": meta.get("skipped"),
            "wall_seconds": meta.get("wall_seconds"), "load_seconds": meta.get("load_seconds"),
            "peak_memory_gb": round(peak / 1e9, 2) if peak else None,
            "seconds_per_judgment_median": round(float(np.median(seconds)), 5) if len(seconds) else None,
            "seconds_per_judgment_p95": round(float(np.percentile(seconds, 95)), 5) if len(seconds) else None,
            "seconds_per_judgment_max": round(float(seconds.max()), 5) if len(seconds) else None,
            "started_utc": meta.get("started_utc"), "output_sha256": sha256(out),
        })
    return pd.DataFrame(rows)


def training_table(results: Path) -> pd.DataFrame:
    rows = []
    for path in sorted(results.rglob("training.json")):
        t = json.loads(path.read_text())
        history = t.get("history") or []
        best = max(history, key=lambda h: h["dev_accuracy"], default={})   # first maximum, as train_lora keeps it
        rows.append({
            "run": str(path.parent.relative_to(results)), "train_file": t["args"].get("train"),
            "seed": t["args"].get("seed"), "train_examples": t.get("train_examples"),
            "train_skipped_too_long": t.get("train_skipped_too_long"), "dev_examples": t.get("dev_examples"),
            "optimizer_steps": t.get("optimizer_steps"), "best_dev_accuracy": t.get("best_dev_accuracy"),
            "best_step": best.get("step"), "train_seconds": t.get("train_seconds"), "device": t.get("device"),
        })
    return pd.DataFrame(rows)


def _read_jsonl(path: Path) -> list[dict]:
    with open(path) as f:
        return [json.loads(line) for line in f]


def lora_data_table(data: Path, tokenizer: str | None = None, max_tokens: int = 4096) -> pd.DataFrame:
    """Compare the plain and augmented training files. Pairs and orders must match; only the edits differ."""
    files = {cond: data / "lora" / f"train_{cond}.jsonl" for cond in ("plain", "augmented")}
    if not all(p.exists() for p in files.values()):
        return pd.DataFrame()
    encode = None
    if tokenizer:
        from transformers import AutoTokenizer  # model group; only for token counts
        tok = AutoTokenizer.from_pretrained(tokenizer)

        def encode(messages):
            text = tok.apply_chat_template(messages, tokenize=False, add_generation_prompt=True)
            return len(tok(text, add_special_tokens=False)["input_ids"])
    examples = {cond: _read_jsonl(p) for cond, p in files.items()}
    keys = {cond: [(e["pair_id"], e["order"]) for e in ex] for cond, ex in examples.items()}
    same_examples = sorted(keys["plain"]) == sorted(keys["augmented"])
    retained = {}
    rows = []
    for cond, ex in examples.items():
        chars = [sum(len(m["content"]) for m in e["messages"]) for e in ex]
        edits = pd.Series([e.get("edit_id", "none") for e in ex]).value_counts()
        row = {"condition": cond, "file_sha256": sha256(files[cond]), "examples": len(ex),
               "pairs": len({e["pair_id"] for e in ex}), "same_pairs_and_orders_as_other": same_examples,
               "edited_examples": int(len(ex) - edits.get("none", 0)),
               **{f"edit_{k}": int(v) for k, v in edits.items() if k != "none"},
               "chars_total": int(sum(chars)), "chars_mean": round(float(np.mean(chars)), 1)}
        if encode:
            tokens = np.array([encode(e["messages"]) for e in ex])
            keep = tokens + 1 <= max_tokens   # train_lora adds the answer token
            retained[cond] = {k for k, kept in zip(keys[cond], keep) if kept}
            row.update({"tokens_total_kept": int(tokens[keep].sum()), "over_max_tokens": int((~keep).sum()),
                        "examples_kept": int(keep.sum())})
        rows.append(row)
    out = pd.DataFrame(rows)
    if retained:
        out["same_retained_examples_as_other"] = retained["plain"] == retained["augmented"]
        out["retained_only_here"] = [len(retained[c] - retained[o]) for c, o in (("plain", "augmented"),
                                                                                   ("augmented", "plain"))]
    return out


def _git_commit() -> str:
    try:
        return subprocess.run(["git", "rev-parse", "HEAD"], capture_output=True, text=True, check=True).stdout.strip()
    except (OSError, subprocess.CalledProcessError):
        return "unknown"


def main() -> None:
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("--results", default="results")
    p.add_argument("--data", default="data")
    p.add_argument("--tokenizer", help="Count tokens with this tokenizer (needs the model dependency group)")
    p.add_argument("--max-tokens", type=int, default=4096, help="train_lora --max-tokens used for the run")
    p.add_argument("--out", required=True)
    a = p.parse_args()
    results, data, out = Path(a.results), Path(a.data), Path(a.out)
    tables = {"inputs": input_table(data), "compute": compute_table(results), "training": training_table(results),
              "lora_data": lora_data_table(data, a.tokenizer, a.max_tokens)}
    out.mkdir(parents=True, exist_ok=True)
    for name, frame in tables.items():
        frame.to_csv(out / f"{name}.csv", index=False)
    c, t = tables["compute"], tables["training"]
    lines = ["# Run manifest\n", f"- Code commit when this manifest was written: `{_git_commit()}`",
             f"- Input files hashed: {len(tables['inputs'])} (`inputs.csv`)",
             (f"- Judge runs: {len(c)}, {int(c.judgments.sum()) if len(c) else 0} judgments, "
             f"{c.wall_seconds.sum() / 3600 if len(c) else 0:.2f} GPU-hours judging after model loading (`compute.csv`)"),
             f"- LoRA runs: {len(t)}, {t.train_seconds.sum() / 3600 if len(t) else 0:.2f} hours training (`training.csv`)",
             "- Plain vs augmented training data: `lora_data.csv`",
             "", "Billing totals are not here: take them from the GCP billing console.", ""]
    (out / "MANIFEST.md").write_text("\n".join(lines))
    print("\n".join(lines))


if __name__ == "__main__":
    main()
