# Auditing LLM-as-a-Judge

A CPU-first scaffold for the COMS 4995 project. Read [IMPLEMENTATION_PLAN.md](IMPLEMENTATION_PLAN.md) before running an experiment.

**The data is prepared.** To use it, read [DATA.md](DATA.md): what each file and partition means, which data each hypothesis uses, how to take the H1–H3 sample, and how to rebuild and verify the files. Every experiment has a working prototype; the defaults they use, and what still needs confirming, are in [DECISIONS.md](DECISIONS.md).

## Quick start

From the repo root:

```bash
uv sync
uv run pytest -q
uv run python -m judge_audit.inspect_dataset --dataset nvidia/HelpSteer2 --data-dir preference --split train \
  --revision 990b2711a36180dd19d9c94b8627844866f8982a --limit 2 --out reports/helpsteer_schema.json
```

`uv sync` uses Python 3.12 from `.python-version`, installs the default development group, and creates or updates `.venv` from the committed `uv.lock`.

## Reproducing the report

`uv run --with matplotlib python scripts/plot_results.py results_summary/2026-12-03` redraws the figures from the committed tables on a CPU (`h2_margin_overlap` also needs the prepared data). The report's figures are restyled versions of the files below, with the same data.

| Report item | File in `results_summary/2026-12-03/` | Stages of `scripts/run_all.sh` that produce the data (GPU) |
|---|---|---|
| Figure 1 | `figures/h1_flip_by_margin`, from `h1.csv` | `core` |
| Split-vote results (Section 5.2) | `h2.csv` | `core` |
| Figure 2 | `figures/h3_size_consistency_agreement`, from `h3.csv` and `agreement_ceiling.csv` | `core` |
| Table 1 | `paired.csv` | `core` |
| Table 2, Figure A1, Table A1 | `h4.csv`, `h4_seeds.csv`, `figures/h4_agreement`; checkpoint steps in `../2026-11-30/manifest/training.csv` | `core`, `plain`, `augmented` |
| Figure 3 | `figures/h4_edit_flips_mt_bench`, from `h4.csv` | `plain`, `augmented`, `mt_edits` |
| Replay check (Section 6.4) | `replay.csv` | `core`, `replay` |
| Table 3 | `manifest/compute.csv` | `core` |

After the GPU stages, `PRICE=2.20 bash scripts/run_all.sh analysis` writes the tables and `judge_audit.manifest` writes the compute records, both on a CPU. Setup is in Quick start above; the full commands are in "Running the experiments" below. Judging and LoRA training need a GPU (we used one A100 with 40 GB); data preparation, analysis and figures do not.

## Data pipeline

The full commands with pinned revisions and expected hashes are in [DATA.md](DATA.md#rebuilding-and-checking-the-files). In order:

| Step | Command | Output |
|---|---|---|
| 1 | `judge_audit.inspect_dataset` | Schema and resolved revision; review before preprocessing |
| 2 | `judge_audit.preprocess` | One row per HelpSteer2 pair with raw-vote statistics, margin group, audit eligibility and parsed turns |
| 3 | `judge_audit.mt_bench` | One row per MT-Bench human judgment, winner mapped to a fixed model order |
| 4 | `judge_audit.near_duplicates` | Near-duplicate prompts for manual review; confirmed copies go in `configs/near_duplicate_exclusions.csv` |
| 5 | `judge_audit.splits` | Frozen train / development / audit manifest; refuses to overwrite |
| 6 | `judge_audit.ranking` | Seeded rank of every H1–H3-eligible pair within its margin group; refuses to overwrite |

**Vote schema.** `all_preferences_unprocessed` is a list of `{strength, justification}` records with strengths -3 to 3. Positive means response 2 is preferred; this was checked against the annotators' written statements in the pinned snapshot. Annotators could not choose a tie, so HelpSteer2 has no zero votes. The CLI rejects records that do not match this structure.

**Splits.** The preference download's Hugging Face `train` split contains both the publisher's internal `train` and `val` rows, identified by the `split` column. `val` rows always go to `audit`. Other rows go to `train` or `development` by a seeded hash of the whitespace-normalized prompt, so pairs sharing a prompt stay together. The command rejects duplicate normalized pairs, prompts crossing the publisher's split, and a pairs file from a different revision. Output files are ignored by Git; frozen hashes are in `configs/`.

## Running the experiments

The GPU experiment uses the optional model libraries (`uv sync --group model`). Use `--backend fake` for a dry run or `--backend ollama` with an installed local model for a real local inference check. Run from the repo root:

```bash
# 1. Edits (CPU): H1-H3 sample ranks 1-100 per group, and all eligible audit pairs for H4
uv run python -m judge_audit.perturb --source h1h3 --edit-k 100 --out data/perturbations/h1h3_edits.parquet
uv run python -m judge_audit.perturb --source audit --out data/perturbations/audit_edits.parquet

# Independent human edit review on development data
uv run python -m judge_audit.perturb --source development --out data/perturbations/development_edits.parquet
uv run python -m judge_audit.edit_audit --out reports/edit_audit_30
# After both reviewers fill their separate CSVs:
uv run python -m judge_audit.edit_audit --summarize --out reports/edit_audit_30

# 2. Pilot on development pairs
uv run --group model python -m judge_audit.judge --source development --limit 50 \
  --backend transformers --device cuda --dtype bfloat16 --batch-size 4 \
  --model Qwen/Qwen2.5-1.5B-Instruct --out results/pilot/qwen1p5b_dev50.parquet

# 3. H1-H3: one run per model size, same pairs
uv run --group model python -m judge_audit.judge --source h1h3 --k 400 --edits data/perturbations/h1h3_edits.parquet \
  --backend transformers --model Qwen/Qwen2.5-7B-Instruct --out results/h1h3/qwen7b_baseline.parquet

# Separate H2 common-support run: 677 contested and 361 unanimous controls
uv run --group model python -m judge_audit.judge --source h2 \
  --backend transformers --model Qwen/Qwen2.5-7B-Instruct --out results/h2/qwen7b_baseline.parquet

# 4. H4 inference-time mitigations: baseline and rubric prompts on audit pairs and MT-Bench
uv run --group model python -m judge_audit.judge --source audit --edits data/perturbations/audit_edits.parquet \
  --prompt rubric_v1 --backend transformers --model Qwen/Qwen2.5-1.5B-Instruct --out results/h4/qwen1p5b_rubric_audit.parquet
uv run --group model python -m judge_audit.judge --source mt_bench \
  --backend transformers --model Qwen/Qwen2.5-1.5B-Instruct --out results/h4/qwen1p5b_baseline_mt.parquet

# 5. H4 LoRA: build data (CPU), train each condition and seed, then score on audit and MT-Bench only
uv run python -m judge_audit.lora_data
uv run --group model python -m judge_audit.train_lora --train data/lora/train_augmented.jsonl \
  --dev data/lora/dev.jsonl --out results/lora/augmented_seed1 --seed 1
uv run --group model python -m judge_audit.judge --source audit --edits data/perturbations/audit_edits.parquet \
  --adapter results/lora/augmented_seed1/adapter --backend transformers --model Qwen/Qwen2.5-1.5B-Instruct \
  --out results/h4/lora_augmented_s1_audit.parquet

# 6. Tables with confidence intervals (CPU)
uv run python -m judge_audit.analysis --runs results/h1h3/*.parquet results/h2/*.parquet results/h4/*.parquet --out reports/analysis
```

**On the GPU VM**, use a fresh `RUN_ROOT` for each real experiment; `scripts/run_all.sh` stores judgments, adapters, approvals, model pins, analysis and logs under that directory. It checks code, inputs, model revision, settings and output hashes before skipping a completed judgment; a mismatch stops rather than overwriting data. The four Qwen2.5 revisions are resolved once into `RUN_ROOT/revisions.json`, then reused for training and inference. Keep the exact prepared files whose hashes are listed in `DATA.md` on the VM.

```bash
uv sync --locked --group model
export RUN_ROOT=results/gpu_2026_12_02
bash scripts/run_all.sh status
bash scripts/run_all.sh core
bash scripts/run_all.sh plain
bash scripts/run_all.sh augmented
bash scripts/run_all.sh mt_edits
# After the MT-Bench reviewer sheets are complete:
MT_EDITS_APPROVED=1 bash scripts/run_all.sh mt_edits
bash scripts/run_all.sh replay
PRICE=2.20 bash scripts/run_all.sh analysis
uv run python -m judge_audit.manifest --results "$RUN_ROOT" --out "$RUN_ROOT/manifest"
```

`core` requires completed development review sheets in `reports/edit_audit_30/` before any real GPU work. Both completed sheets exist (DECISIONS #19) but are git-ignored because they contain dataset text: copy them to the VM. Open them only in a text editor or with pandas, since a spreadsheet app can rewrite cells (for example, text starting with `- ` becomes `#NAME?`) and the gate then rejects the hashes. If the packet is unavailable, create a fresh packet from the generated development edits with `uv run python -m judge_audit.edit_audit --edits "$RUN_ROOT/edits/development_edits.parquet" --review-edits strip_markdown format_bullets --out reports/edit_audit_30_rerun`, obtain two genuine reviews, and set `REVIEW_DEV_DIR=reports/edit_audit_30_rerun`. `augmented` checks the same evidence again. `mt_edits` first prepares the MT-Bench edit file; generate its sheets with `uv run python -m judge_audit.edit_audit --source mt_bench --edits "$RUN_ROOT/edits/mt_bench_edits.parquet" --review-edits strip_markdown format_bullets --out reports/edit_audit_mt`, complete both sheets, then rerun the stage with `MT_EDITS_APPROVED=1`. Use `REVIEW_MT_DIR` if that packet is elsewhere. The review gate records text-free evidence under `RUN_ROOT/approvals/`; it cannot infer human ratings. Run logs are in `RUN_ROOT/logs/run_all.log`.

`core` also tokenizes both LoRA conditions using the pinned tokenizer and writes matched retained train/dev examples to `RUN_ROOT/lora_preflight/`. Training refuses unverified full-run input and records actual kept examples, token totals, hashes and hardware. The `analysis` stage writes `paired.csv` for matched H3 control contrasts and H4 mitigation/augmentation differences, `paired_seeds.csv` for their three-seed mean/spread, and `replay.csv` when replay outputs are present. The per-seed paired CIs measure evaluation-pair uncertainty conditional on each adapter; the three-seed spread measures training variability separately. `BACKEND=fake RUN_ROOT=results/fake_smoke bash scripts/run_all.sh core` checks the plumbing locally without loading models; fake and real outputs cannot share a run root.

Every run writes a parquet of judgments and a `.json` with the model revision, prompt, device, timing and library versions. The order-balanced mitigation needs no extra run; the analysis computes it from both orders. The analysis also writes `h4_seeds.csv` with the mean and sample standard deviation for runs named like `plain_seed1` or `augmented_seed1`, while `h4.csv` retains every seed.

For a local real-model smoke test, start the Ollama server and use an installed model:

```bash
ollama list
uv run python -m judge_audit.judge --source development --limit 5 \
  --backend ollama --model qwen3.5:4b --batch-size 1 \
  --out results/pilot/ollama_dev5.parquet
```

The Ollama backend requests first-token A/B log probabilities from the local chat API and records the installed model digest. Its template, quantization, and runtime differ from the planned GPU Qwen2.5 checkpoint, so use this run to check the harness and prompt behavior on development data. The GPU pilot metadata now records input-token lengths, skip reasons, and peak CUDA allocation. Do not reuse an output filename: the runner refuses to overwrite it.

On this machine, `qwen3.5:4b` scored all 100 orders of 50 development pairs with no skips in 66.5 seconds; 19 pairs changed winner after the swap. This is a development check of the local model and scoring path. The result is in `results/pilot/ollama_qwen3p5_4b_dev50.parquet` and its adjacent JSON metadata.

The focused packet at `reports/edit_audit_30/` has 30 prespecified development examples in each independently shuffled reviewer sheet. See [EDIT_REVIEW_GUIDE.md](EDIT_REVIEW_GUIDE.md) for the rubric and approval rule.

**Google Cloud.** The course organization blocks public IP addresses on machines. Create the machine with `--no-address`, connect with `gcloud compute ssh --tunnel-through-iap`, and add a Cloud Router with Cloud NAT in the machine's region so it can download packages and models. A `g2-standard-4` with one L4 and Google's `common-cu129-ubuntu-2204-nvidia-580` image worked for the pilot. Delete the machine (and NAT, if not needed) when done.

## Included

- Schema inspection of Hugging Face datasets and bounded sample records.
- Deterministic pair hashes and per-pair raw-vote statistics.
- Margin groups, audit eligibility and parsed multi-turn prompts.
- MT-Bench human judgments in a fixed model order.
- Near-duplicate prompt detection across partitions and against MT-Bench.
- Prompt-grouped, immutable split manifests with source validation held out and reviewed near-duplicates excluded.
- Seeded H1–H3 sample ranking.
- Pure label mapping between A/B order and original response identity.
- Prototypes: presentation edits, judge harness (transformers backend), H1–H4 analysis with cluster-bootstrap intervals, LoRA data builder and training script.
- Full A100 run (2026-11-30, code commit `3687e7d`): Qwen2.5 0.5B, 1.5B, 7B and 14B judges on H1–H3 and the H2 overlap sample; untuned 1.5B, rubric prompt, and plain and augmented LoRA (3 seeds each) on audit pairs and MT-Bench. Aggregate tables are in `results_summary/2026-11-30/` and slide figures in its `figures/` folder.
- Two-reviewer edit audit (2026-12-01): `format_bullets` and `strip_markdown` accepted 10/10; `content_removal` 4/10, reported as a limitation (DECISIONS #18, #19).
- A100 run (2026-12-03): H1–H3 rerun with pinned revisions (verdicts identical to 2026-11-30), batch-size replay, and MT-Bench edits after a two-reviewer check (20/20 accepted). Final tables and figures are in `results_summary/2026-12-03/`; text-free run manifests in `results_summary/*/manifest/`.

## Not verified yet

The vLLM backend has not been run. The per-item judgments (`results/`) and the LoRA adapters (`results/lora/`) are git-ignored, so the tables can't be regenerated from a fresh clone; they are kept outside git, and `results_summary/*/manifest/` records their hashes. The figures can be redrawn from the committed CSVs (`results_summary/2026-12-03/figures/README.md`). See [DECISIONS.md](DECISIONS.md) for defaults that still need confirming.
