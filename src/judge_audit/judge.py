"""Run a judge over items in both answer orders and save one row per judgment.

Sources and the partitions they may touch:
  h1h3         ranks 1..k per margin group of the frozen ranking (+ optional edits)
  h2           every eligible common-support contested pair and unanimous control; no edits
  development  practice pairs: pilot, prompt and edit choices, LoRA settings (--limit n)
  audit        source validation pairs: H4 on unseen HelpSteer2 pairs
  mt_bench     all MT-Bench comparisons: H4 transfer

A LoRA adapter may only be used with development, audit or mt_bench, because
it trained on train-partition pairs. Each output row stores the verdict
mapped back to the original response (1 or 2), so swaps never need re-mapping.
"""
from __future__ import annotations

import argparse
import json
import math
import platform
import time
from datetime import datetime, timezone
from importlib import metadata
from pathlib import Path

import numpy as np
import pandas as pd

from .backends import make_backend
from .core import original_response_id
from .items import (
    SOURCES,
    helpsteer_items,
    mt_bench_items,
    mt_bench_pairs,
    select_pairs,
)
from .perturb import validate_edits
from .prompts import PROMPTS, prompt_sha, render
from .provenance import (
    atomic_json,
    code_state,
    completed,
    contract,
    gpu_info,
    output_hashes,
    resolve_revision,
    tree_hash,
    verify_frozen,
)

ORDERS = ((1, 2), (2, 1))


def p_first(logprob_a: float, logprob_b: float) -> float:
    """Probability of 'A' among the two answers."""
    if math.isnan(logprob_a) or math.isnan(logprob_b):
        return math.nan
    m = max(logprob_a, logprob_b)
    ea, eb = math.exp(logprob_a - m), math.exp(logprob_b - m)
    return ea / (ea + eb)


def judge_items(items, backend, *, prompt_id: str, batch_size: int = 16) -> pd.DataFrame:
    jobs = [(item, order) for item in items for order in ORDERS]
    rows = []
    for start in range(0, len(jobs), batch_size):
        chunk = jobs[start:start + batch_size]
        t0 = time.perf_counter()
        scores = backend.score([render(item, order, prompt_id) for item, order in chunk])
        seconds = (time.perf_counter() - t0) / len(chunk)
        for (item, order), s in zip(chunk, scores):
            pa = p_first(s.logprob_a, s.logprob_b)
            p2 = pa if order[0] == 2 else (1 - pa if not math.isnan(pa) else math.nan)
            verdict = original_response_id("A" if pa >= 0.5 else "B", order) if not math.isnan(pa) else 0
            rows.append({
                "item_id": item.item_id, "source": item.source, "edit_id": item.edit_id,
                "target_response": item.target_response, "order": f"{order[0]}{order[1]}",
                "logprob_a": s.logprob_a, "logprob_b": s.logprob_b, "p_a": pa, "p_response_2": p2,
                "verdict": verdict, "n_input_tokens": s.n_input_tokens, "skip_reason": s.skip_reason,
                "seconds": seconds,
            })
    return pd.DataFrame(rows)


def _resolve_revision(model: str, revision: str | None) -> str | None:
    if Path(model).exists():
        return None
    try:
        from huggingface_hub import HfApi
        return HfApi().model_info(model, revision=revision).sha
    except (OSError, ValueError) as exc:
        if revision is None:
            raise RuntimeError(f"Cannot resolve model revision for {model}; provide a pinned --revision") from exc
        return revision


def _version(pkg: str) -> str | None:
    try:
        return metadata.version(pkg)
    except metadata.PackageNotFoundError:
        return None


def main() -> None:
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("--source", choices=SOURCES, required=True)
    p.add_argument("--k", type=int, default=400, help="h1h3: ranks per margin group; h2 uses full overlap")
    p.add_argument("--limit", type=int, help="development/audit: first n pairs")
    p.add_argument("--edits", help="Edits parquet from judge_audit.perturb (HelpSteer2 sources)")
    p.add_argument("--approval", help="Text-free two-reviewer approval record for formatting edits")
    p.add_argument("--pairs", default="data/processed/helpsteer_pairs.parquet")
    p.add_argument("--manifest", default="data/splits/helpsteer_manifest.csv")
    p.add_argument("--ranking", default="data/splits/h1h3_ranking.csv")
    p.add_argument("--mt-bench", default="data/processed/mt_bench_judgments.parquet")
    p.add_argument("--backend", choices=("fake", "ollama", "transformers", "vllm"), required=True)
    p.add_argument("--model", default="Qwen/Qwen2.5-1.5B-Instruct")
    p.add_argument("--revision")
    p.add_argument("--dtype", default="auto")
    p.add_argument("--device", default="auto", help="Transformers device: auto, cuda, mps, or cpu")
    p.add_argument("--ollama-url", default="http://127.0.0.1:11434")
    p.add_argument("--timeout", type=int, default=120, help="Seconds per Ollama API request")
    p.add_argument("--adapter", help="LoRA adapter directory (transformers backend)")
    p.add_argument("--prompt", choices=sorted(PROMPTS), default="baseline_v1")
    p.add_argument("--max-input-tokens", type=int, default=8192)
    p.add_argument("--batch-size", type=int, default=8)
    p.add_argument("--out", required=True, help="New parquet file; metadata goes next to it as .json")
    p.add_argument("--resume", action="store_true", help="Skip only an identical, hash-verified completed run")
    a = p.parse_args()

    out = Path(a.out)
    if a.adapter and a.source in ("h1h3", "h2"):
        p.error("A LoRA adapter trained on train-partition pairs cannot be scored on the H1-H3/H2 sample")
    if a.source == "h2" and (a.edits or a.limit):
        p.error("H2 uses all common-support pairs without edits or a limit")
    if a.batch_size < 1 or a.max_input_tokens < 1:
        p.error("batch-size and max-input-tokens must be positive")
    if a.edits and a.backend in ("transformers", "vllm") and not a.approval:
        p.error("Real edited judging requires --approval from judge_audit.review_gate")
    if a.approval:
        approved = json.loads(Path(a.approval).read_text())
        if not {"format_bullets", "strip_markdown"}.issubset(approved.get("approved_types", [])):
            p.error("Approval record does not cover both formatting edits")

    if a.source != "mt_bench":
        verify_frozen(a.pairs, a.manifest, a.ranking if a.source in ("h1h3", "h2") else None)
    input_paths = ([a.mt_bench] if a.source == "mt_bench" else
                   [a.pairs, a.manifest] + ([a.ranking] if a.source in ("h1h3", "h2") else []))
    if a.edits:
        input_paths.append(a.edits)
    if a.approval:
        input_paths.append(a.approval)
    if a.adapter:
        input_paths += sorted(p for p in Path(a.adapter).rglob("*") if p.is_file())
    revision = resolve_revision(a.model, a.revision) if a.backend in ("transformers", "vllm") else None
    settings = {"source": a.source, "k": a.k if a.source == "h1h3" else None,
                "limit": a.limit, "backend": a.backend, "model": a.model,
                "model_revision": revision, "dtype": a.dtype, "device": a.device,
                "adapter": str(Path(a.adapter).resolve()) if a.adapter else None,
                "prompt_id": a.prompt, "prompt_sha": prompt_sha(a.prompt),
                "max_input_tokens": a.max_input_tokens, "batch_size": a.batch_size}
    expected = contract(settings, input_paths)
    if completed(out.with_suffix(".json"), expected, [out], resume=a.resume):
        return
    if a.source == "mt_bench":
        mt = pd.read_parquet(a.mt_bench)
        edits = pd.read_parquet(a.edits) if a.edits else None
        if edits is not None:
            validate_edits(edits, mt_bench_pairs(mt))
        items = mt_bench_items(mt, edits)
    else:
        ranking = pd.read_csv(a.ranking, dtype={"margin_group": str}) if a.source in ("h1h3", "h2") else None
        pairs = select_pairs(pd.read_parquet(a.pairs), pd.read_csv(a.manifest, keep_default_na=False), ranking,
                             source=a.source, k=a.k, limit=a.limit)
        edits = pd.read_parquet(a.edits) if a.edits else None
        if edits is not None:
            validate_edits(edits, pairs)
        items = helpsteer_items(pairs, a.source, edits)

    options = {} if a.backend == "fake" else {
        "model": a.model, "revision": revision, "dtype": a.dtype, "adapter": a.adapter,
        "max_input_tokens": a.max_input_tokens, "batch_size": a.batch_size,
    }
    if a.backend == "transformers":
        options["device"] = a.device
    if a.backend == "ollama":
        options.update(base_url=a.ollama_url, timeout=a.timeout)
    t_load = time.perf_counter()
    backend = make_backend(a.backend, **options)
    load_seconds = time.perf_counter() - t_load
    started = datetime.now(timezone.utc)
    t0 = time.perf_counter()
    result = judge_items(items, backend, prompt_id=a.prompt, batch_size=a.batch_size * 2)
    wall = time.perf_counter() - t0
    out.parent.mkdir(parents=True, exist_ok=True)
    tmp = out.with_name(out.stem + ".tmp.parquet")
    result.to_parquet(tmp, index=False)
    tmp.replace(out)
    token_counts = result.loc[result.n_input_tokens > 0, "n_input_tokens"]
    meta = {
        "source": a.source, "k": a.k if a.source == "h1h3" else None, "limit": a.limit, "edits": a.edits,
        "approval": a.approval,
        "backend": a.backend, "model": None if a.backend == "fake" else a.model,
        "model_revision": getattr(backend, "model_revision", None) or revision,
        "dtype": getattr(backend, "dtype", a.dtype), "device": getattr(backend, "device", None),
        "adapter": a.adapter, "prompt_id": a.prompt, "prompt_sha": prompt_sha(a.prompt),
        "max_input_tokens": a.max_input_tokens, "batch_size": a.batch_size,
        "load_seconds": round(load_seconds, 2), "items": len(items), "judgments": len(result),
        "skipped": int((result.skip_reason != "").sum()), "wall_seconds": round(wall, 2),
        "skip_reasons": result.loc[result.skip_reason != "", "skip_reason"].value_counts().to_dict(),
        "input_tokens": {"max": int(token_counts.max()) if len(token_counts) else None,
                         "p95": round(float(np.percentile(token_counts, 95)), 1) if len(token_counts) else None},
        "peak_device_memory_bytes": getattr(backend, "peak_device_memory_bytes", None),
        "scoring_method": "first_token_A_B_logprobs",
        "started_utc": started.isoformat(timespec="seconds"), "host": platform.platform(),
        "versions": {k: _version(k) for k in ("judge-audit", "torch", "transformers", "peft", "vllm")},
        "contract": expected, "outputs": output_hashes([out]), "code_state": code_state(),
        "adapter_sha256": tree_hash(a.adapter) if a.adapter else None,
        "hardware": gpu_info() if a.backend in ("transformers", "vllm") else {},
    }
    atomic_json(out.with_suffix(".json"), meta)
    print(f"Wrote {len(result)} judgments for {len(items)} items to {out} in {wall:.1f}s "
          f"(skipped {meta['skipped']})")


if __name__ == "__main__":
    main()
