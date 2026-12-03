"""Train a LoRA judge on A/B answer tokens (prototype; needs a GPU).

Loss is computed only on the single answer token after the chat prompt, so
the adapter learns the verdict, not the prompt text. The checkpoint with the
best development accuracy is kept within each seed. Run once per condition and seed, e.g.

  uv run --group model python -m judge_audit.train_lora \
    --train data/lora/train_augmented.jsonl --dev data/lora/dev.jsonl \
    --out results/lora/augmented_seed1 --seed 1

Then score it with `judge_audit.judge --adapter results/lora/augmented_seed1/adapter`
on `audit` or `mt_bench` only.

Training saves a checkpoint (LoRA weights, optimizer, scheduler, RNG states, position in
the shuffled data) every --checkpoint-every optimizer steps. Rerunning the same command
on an unfinished --out directory resumes from that checkpoint, so a Spot preemption
loses at most that many steps. The checkpoint is deleted when training finishes.
"""
from __future__ import annotations

import argparse
import json
import math
import random
import shutil
import time
from pathlib import Path

from .provenance import code_state, file_hashes, gpu_info, resolve_revision, tree_hash


def load_jsonl(path: str) -> list[dict]:
    with open(path) as f:
        return [json.loads(line) for line in f]


def main() -> None:
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("--train", required=True)
    p.add_argument("--dev", required=True)
    p.add_argument("--model", default="Qwen/Qwen2.5-1.5B-Instruct")
    p.add_argument("--revision")
    p.add_argument("--preflight", help="Matched LoRA preflight directory; required for full GPU training")
    p.add_argument("--approval", help="Two-reviewer approval record for augmented training")
    p.add_argument("--out", required=True)
    p.add_argument("--seed", type=int, default=1)
    p.add_argument("--epochs", type=int, default=1)
    p.add_argument("--lr", type=float, default=1e-4)
    p.add_argument("--rank", type=int, default=16)
    p.add_argument("--alpha", type=int, default=32)
    p.add_argument("--dropout", type=float, default=0.05)
    p.add_argument("--grad-accum", type=int, default=16, help="Examples per optimizer step (batch size 1)")
    p.add_argument("--max-tokens", type=int, default=4096, help="Longer examples are skipped and counted")
    p.add_argument("--eval-every", type=int, default=100, help="Optimizer steps between dev evaluations")
    p.add_argument("--dev-limit", type=int, default=400, help="Dev examples per evaluation")
    p.add_argument("--checkpoint-every", type=int, default=25,
                   help="Optimizer steps between resumable checkpoints (0 disables them)")
    a = p.parse_args()

    resolved_revision = resolve_revision(a.model, a.revision)
    a.revision = resolved_revision
    if a.preflight:
        report = json.loads((Path(a.preflight) / "preflight.json").read_text())
        if (report["model"] != a.model or report["model_revision"] != resolved_revision or
                report["max_tokens"] != a.max_tokens or
                report["code_source_sha256"] != code_state()["source_sha256"]):
            p.error("Preflight model, revision or token limit differs from training")
        expected = report["outputs"]
        for path in (a.train, a.dev):
            if expected.get(str(Path(path).resolve())) != file_hashes([path])[str(Path(path).resolve())]:
                p.error(f"{path} does not match the preflight output")
    elif "lora_smoke" not in a.out:
        p.error("Full training requires --preflight with matched, token-checked examples")
    if "train_augmented" in a.train and not a.approval:
        p.error("Augmented training requires --approval from judge_audit.review_gate")
    if a.approval:
        approved = json.loads(Path(a.approval).read_text())
        if not {"format_bullets", "strip_markdown"}.issubset(approved.get("approved_types", [])):
            p.error("Approval record does not cover both formatting edits")
    input_hashes = file_hashes([a.train, a.dev, a.approval,
                               Path(a.preflight) / "preflight.json" if a.preflight else None])

    import torch
    from peft import LoraConfig, get_peft_model
    from transformers import (
        AutoModelForCausalLM,
        AutoTokenizer,
        get_linear_schedule_with_warmup,
    )

    from .backends import _answer_token_ids

    out = Path(a.out)
    ckpt = out / "checkpoint"
    if (out / "training.json").exists():
        p.error(f"{out} already holds a finished run; choose a new directory")
    resume = (ckpt / "state.pt").exists()
    if out.exists() and not resume:
        p.error(f"{out} exists without a checkpoint to resume; delete it or choose a new directory")
    random.seed(a.seed)
    torch.manual_seed(a.seed)
    device = "cuda" if torch.cuda.is_available() else "cpu"
    tokenizer = AutoTokenizer.from_pretrained(a.model, revision=a.revision)
    id_a, id_b = _answer_token_ids(tokenizer)
    model = AutoModelForCausalLM.from_pretrained(
        a.model, revision=a.revision, dtype=torch.bfloat16 if device == "cuda" else torch.float32)
    model.gradient_checkpointing_enable()
    model.enable_input_require_grads()
    model = get_peft_model(model, LoraConfig(
        r=a.rank, lora_alpha=a.alpha, lora_dropout=a.dropout, task_type="CAUSAL_LM",
        target_modules=["q_proj", "k_proj", "v_proj", "o_proj", "gate_proj", "up_proj", "down_proj"]))
    model.to(device)

    def encode(example):
        text = tokenizer.apply_chat_template(example["messages"], tokenize=False, add_generation_prompt=True)
        return tokenizer(text, add_special_tokens=False)["input_ids"]

    def prepare(rows):
        kept, skipped = [], 0
        for row in rows:
            ids = encode(row)
            if len(ids) + 1 > a.max_tokens:
                skipped += 1
                continue
            kept.append((ids, id_a if row["answer"] == "A" else id_b, row))
        return kept, skipped

    train, train_skipped = prepare(load_jsonl(a.train))
    dev, dev_skipped = prepare(load_jsonl(a.dev)[: a.dev_limit])
    if a.preflight and (train_skipped or dev_skipped):
        raise ValueError("Matched preflight files exceeded the training token limit")

    @torch.no_grad()
    def evaluate():
        model.eval()
        correct, picks = 0, {}
        for ids, target, row in dev:
            logits = model(input_ids=torch.tensor([ids], device=device)).logits[0, -1]
            pick = id_a if logits[id_a] >= logits[id_b] else id_b
            correct += pick == target
            letter = "A" if pick == id_a else "B"
            chosen = (int(row["order"][0]) if letter == "A" else int(row["order"][1]))
            picks.setdefault(row["pair_id"], []).append(chosen)
        model.train()
        both = [v for v in picks.values() if len(v) == 2]
        return {"dev_accuracy": correct / max(len(dev), 1),
                "dev_position_consistency": sum(v[0] == v[1] for v in both) / max(len(both), 1)}

    optimizer = torch.optim.AdamW([q for q in model.parameters() if q.requires_grad], lr=a.lr)
    total_steps = math.ceil(len(train) * a.epochs / a.grad_accum)
    scheduler = get_linear_schedule_with_warmup(optimizer, max(1, int(0.03 * total_steps)), total_steps)
    trainable = {name for name, q in model.named_parameters() if q.requires_grad}
    history, best, step, t0 = [], -1.0, 0, time.time()
    start_epoch, start_n = 0, 0
    if resume:
        # Loaded on the CPU: RNG states must stay there; weights and optimizer state are copied to the GPU.
        state = torch.load(ckpt / "state.pt", map_location="cpu", weights_only=False)
        if state["args"] != vars(a):
            p.error(f"{ckpt} was written with different arguments: {state['args']}")
        if state.get("input_hashes") != input_hashes or state.get("code_state", {}).get("source_sha256") != code_state()["source_sha256"]:
            p.error("Checkpoint inputs or code changed; choose a fresh output directory")
        result = model.load_state_dict(state["weights"], strict=False)
        missing = trainable & set(result.missing_keys)
        if missing or result.unexpected_keys:
            raise RuntimeError(f"checkpoint mismatch: missing {sorted(missing)[:3]}, "
                               f"unexpected {result.unexpected_keys[:3]}")
        optimizer.load_state_dict(state["optimizer"])
        scheduler.load_state_dict(state["scheduler"])
        history, best, step = state["history"], state["best"], state["step"]
        start_epoch, start_n = state["epoch"], state["n"]
        t0 = time.time() - state["elapsed"]
        torch.set_rng_state(state["rng_cpu"])
        if device == "cuda" and state["rng_cuda"] is not None:
            torch.cuda.set_rng_state(state["rng_cuda"])
        print(f"Resuming {out} at optimizer step {step} of {total_steps}", flush=True)
    else:
        out.mkdir(parents=True)

    def save_checkpoint(epoch: int, n: int) -> None:
        # Written to a temporary directory and renamed, so a preemption mid-save keeps the old one.
        tmp = out / "checkpoint.tmp"
        shutil.rmtree(tmp, ignore_errors=True)
        tmp.mkdir()
        torch.save({
            "args": vars(a), "epoch": epoch, "n": n, "step": step, "best": best, "history": history,
            "input_hashes": input_hashes, "code_state": code_state(),
            "elapsed": time.time() - t0,
            "weights": {k: v for k, v in model.state_dict().items() if k in trainable},
            "optimizer": optimizer.state_dict(), "scheduler": scheduler.state_dict(),
            "rng_cpu": torch.get_rng_state(),
            "rng_cuda": torch.cuda.get_rng_state() if device == "cuda" else None,
        }, tmp / "state.pt")
        shutil.rmtree(ckpt, ignore_errors=True)
        tmp.rename(ckpt)

    def save_best_adapter() -> None:
        tmp = out / "adapter.tmp"
        shutil.rmtree(tmp, ignore_errors=True)
        model.save_pretrained(tmp)
        shutil.rmtree(out / "adapter", ignore_errors=True)
        tmp.rename(out / "adapter")

    model.train()
    for epoch in range(a.epochs):
        order = list(range(len(train)))
        random.shuffle(order)  # replayed on resume: the seeded shuffle is the only use of `random`
        if epoch < start_epoch:
            continue
        running = 0.0
        for n, idx in enumerate(order, start=1):
            if epoch == start_epoch and n <= start_n:
                continue
            ids, target, _ = train[idx]
            inputs = torch.tensor([ids + [target]], device=device)
            labels = torch.full_like(inputs, -100)
            labels[0, -1] = target
            loss = model(input_ids=inputs, labels=labels).loss / a.grad_accum
            loss.backward()
            running += loss.item()
            if n % a.grad_accum == 0 or n == len(order):
                torch.nn.utils.clip_grad_norm_(model.parameters(), 1.0)
                optimizer.step()
                scheduler.step()
                optimizer.zero_grad()
                step += 1
                if step % a.eval_every == 0 or step == total_steps:
                    metrics = {"epoch": epoch, "step": step, "train_loss": running, **evaluate(),
                               "elapsed_seconds": round(time.time() - t0, 1)}
                    history.append(metrics)
                    print(json.dumps(metrics), flush=True)
                    if metrics["dev_accuracy"] > best:
                        best = metrics["dev_accuracy"]
                        save_best_adapter()
                running = 0.0
                if a.checkpoint_every and step % a.checkpoint_every == 0 and step < total_steps:
                    save_checkpoint(epoch, n)
    summary = {"args": vars(a), "train_examples": len(train), "train_skipped_too_long": train_skipped,
               "dev_examples": len(dev), "dev_skipped_too_long": dev_skipped, "optimizer_steps": step,
               "best_dev_accuracy": best, "history": history,
               "train_seconds": round(time.time() - t0, 1), "device": device,
               "input_hashes": input_hashes, "code_state": code_state(),
               "hardware": gpu_info(), "preflight": a.preflight,
               "adapter_sha256": tree_hash(out / "adapter")}
    (out / "training.json").write_text(json.dumps(summary, indent=2) + "\n")
    shutil.rmtree(ckpt, ignore_errors=True)
    print(f"Saved best adapter (dev accuracy {best:.3f}) to {out / 'adapter'}")


if __name__ == "__main__":
    main()
