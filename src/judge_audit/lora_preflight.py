"""Prepare identical retained examples for plain and augmented LoRA training.

Run on the GPU VM after installing the model group. Tokenization is the same as train_lora.
This reads the frozen source partition and writes matched JSONL files plus a hash report.
"""
from __future__ import annotations

import argparse
import json
from collections import Counter
from pathlib import Path

import pandas as pd

from .provenance import (
    atomic_json,
    code_state,
    file_hashes,
    resolve_revision,
    verify_frozen,
)


def matched_examples(plain: list[dict], augmented: list[dict], dev: list[dict],
                     manifest: pd.DataFrame, length, max_tokens: int) -> tuple[dict, dict]:
    keys = lambda rows: [(r["pair_id"], r["order"]) for r in rows]
    if keys(plain) != keys(augmented) or len(set(keys(plain))) != len(plain):
        raise ValueError("Plain and augmented examples have different or duplicate pair/order keys")
    if any((a["label"], a["answer"]) != (b["label"], b["answer"]) for a, b in zip(plain, augmented)):
        raise ValueError("Plain and augmented labels differ")
    partitions = manifest.set_index("pair_id").partition
    for rows, allowed in ((plain, "train"), (augmented, "train"), (dev, "development")):
        if any(partitions.get(r["pair_id"]) != allowed for r in rows):
            raise ValueError(f"LoRA examples leave the {allowed} partition")
    if {r["pair_id"] for r in plain} & {r["pair_id"] for r in dev}:
        raise ValueError("Training and development pairs overlap")
    lp, la = [length(r["messages"]) + 1 for r in plain], [length(r["messages"]) + 1 for r in augmented]
    keep = [p <= max_tokens and a <= max_tokens for p, a in zip(lp, la)]
    kept = {"train_plain": [r for r, yes in zip(plain, keep) if yes],
            "train_augmented": [r for r, yes in zip(augmented, keep) if yes],
            "dev": [r for r in dev if length(r["messages"]) + 1 <= max_tokens]}
    if not kept["train_plain"] or not kept["dev"]:
        raise ValueError("Token limit retained no train or development examples")
    report = {"max_tokens": max_tokens, "examples_input": len(plain),
              "examples_retained_each": len(kept["train_plain"]),
              "plain_over_limit": sum(n > max_tokens for n in lp),
              "augmented_over_limit": sum(n > max_tokens for n in la),
              "retained_pairs": len({r["pair_id"] for r in kept["train_plain"]}),
              "retained_pairs_with_both_orders": sum(
                  count == 2 for count in Counter(r["pair_id"] for r in kept["train_plain"]).values()),
              "dev_examples_retained": len(kept["dev"]),
              "plain_tokens_retained": sum(n for n, yes in zip(lp, keep) if yes),
              "augmented_tokens_retained": sum(n for n, yes in zip(la, keep) if yes),
              "matched_keys_and_labels": True}
    return kept, report


def main() -> None:
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--data", default="data")
    p.add_argument("--model", default="Qwen/Qwen2.5-1.5B-Instruct")
    p.add_argument("--revision")
    p.add_argument("--max-tokens", type=int, default=4096)
    p.add_argument("--out", required=True)
    p.add_argument("--verify", action="store_true", help="Verify an existing preflight and its inputs")
    a = p.parse_args()
    data, out = Path(a.data), Path(a.out)
    if out.exists() and not a.verify:
        p.error(f"{out} exists; use a new preflight directory")
    verify_frozen(data / "processed/helpsteer_pairs.parquet", data / "splits/helpsteer_manifest.csv")
    files = {name: data / "lora" / f"{name}.jsonl" for name in ("train_plain", "train_augmented", "dev")}
    if a.verify:
        report = json.loads((out / "preflight.json").read_text())
        if (report.get("inputs") != file_hashes(files.values()) or
                report.get("outputs") != file_hashes(out.glob("*.jsonl")) or
                report.get("model") != a.model or report.get("model_revision") != a.revision or
                report.get("max_tokens") != a.max_tokens or
                report.get("code_source_sha256") != code_state()["source_sha256"]):
            raise ValueError("Preflight inputs, outputs or settings changed")
        print("Verified existing LoRA preflight:", out)
        return
    examples = {name: [json.loads(line) for line in path.read_text().splitlines()] for name, path in files.items()}
    from transformers import AutoTokenizer
    revision = resolve_revision(a.model, a.revision)
    tokenizer = AutoTokenizer.from_pretrained(a.model, revision=revision)
    def length(messages):
        rendered = tokenizer.apply_chat_template(messages, tokenize=False, add_generation_prompt=True)
        return len(tokenizer(rendered, add_special_tokens=False)["input_ids"])
    matched, report = matched_examples(examples["train_plain"], examples["train_augmented"], examples["dev"],
                                       pd.read_csv(data / "splits/helpsteer_manifest.csv", keep_default_na=False),
                                       length, a.max_tokens)
    out.mkdir(parents=True)
    for name, rows in matched.items():
        with (out / f"{name}.jsonl").open("w") as f:
            for row in rows:
                f.write(json.dumps(row, ensure_ascii=False) + "\n")
    report.update({"model": a.model, "model_revision": revision,
                   "code_source_sha256": code_state()["source_sha256"],
                   "inputs": file_hashes(files.values()),
                   "outputs": file_hashes(out.glob("*.jsonl"))})
    atomic_json(out / "preflight.json", report)
    print(json.dumps(report, indent=2))


if __name__ == "__main__":
    main()
