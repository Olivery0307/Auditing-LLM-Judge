import json

import pandas as pd

from judge_audit.manifest import compute_table, lora_data_table, training_table


def test_compute_and_training_records(tmp_path):
    runs = tmp_path / "results" / "h4"
    runs.mkdir(parents=True)
    pd.DataFrame({"seconds": [0.01, 0.01, 0.03, 0.03]}).to_parquet(runs / "a.parquet")
    (runs / "a.json").write_text(json.dumps({"source": "audit", "judgments": 4, "skipped": 0, "wall_seconds": 0.08,
                                             "batch_size": 2, "load_seconds": 5.0,
                                             "peak_device_memory_bytes": 3_700_000_000}))
    lora = tmp_path / "results" / "lora" / "plain_seed1"
    lora.mkdir(parents=True)
    (lora / "training.json").write_text(json.dumps({
        "args": {"train": "data/lora/train_plain.jsonl", "seed": 1}, "train_examples": 5990,
        "train_skipped_too_long": 10, "dev_examples": 400, "optimizer_steps": 375, "best_dev_accuracy": 0.7,
        "history": [{"step": 100, "dev_accuracy": 0.6}, {"step": 200, "dev_accuracy": 0.7},
                    {"step": 375, "dev_accuracy": 0.7}], "train_seconds": 3000.0, "device": "cuda"}))
    c = compute_table(tmp_path / "results").iloc[0]
    assert (c.run, c.batch_size, c.peak_memory_gb, c.seconds_per_judgment_max) == ("h4/a.parquet", 2, 3.7, 0.03)
    t = training_table(tmp_path / "results").iloc[0]
    assert (t.run, t.best_step, t.train_skipped_too_long) == ("lora/plain_seed1", 200, 10)


def test_lora_data_compares_plain_and_augmented(tmp_path):
    (tmp_path / "lora").mkdir()
    def example(pair, order, edit="none", text="x"):
        return {"pair_id": pair, "order": order, "edit_id": edit, "messages": [{"role": "user", "content": text}]}
    plain = [example("p", "12"), example("p", "21")]
    augmented = [example("p", "12", "strip_markdown", "xy"), example("p", "21")]
    for name, rows in (("plain", plain), ("augmented", augmented)):
        (tmp_path / "lora" / f"train_{name}.jsonl").write_text("".join(json.dumps(r) + "\n" for r in rows))
    out = lora_data_table(tmp_path).set_index("condition")
    assert out.same_pairs_and_orders_as_other.all()
    assert out.loc["augmented", "edited_examples"] == 1 and out.loc["augmented", "edit_strip_markdown"] == 1
    assert out.loc["plain", "chars_total"] == 2 and out.loc["augmented", "chars_total"] == 3
