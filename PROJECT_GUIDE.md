# Project guide: Auditing LLM-as-a-Judge

This document is the detailed map of the repository: the research objective, hypotheses, data flow, implementation status, and purpose of each tracked and generated file. For exact commands, use `README.md`; for approved methodology, use `IMPLEMENTATION_PLAN.md`; for data semantics, use `DATA.md`; and for unresolved experimental choices, use `DECISIONS.md`.

## 1. Research objective

Large language models are often used as automatic judges that choose the better of two responses. This project asks whether those judgments are stable, aligned with humans, and robust to presentation changes that should not alter the substantive answer.

The primary dataset is HelpSteer2-Preference. It contains a prompt, two responses, and individual human preference strengths. The out-of-domain generalization dataset is MT-Bench human judgments. The planned judge family is Qwen2.5-Instruct, evaluated through both response orders so that an apparent preference for the first or second displayed answer can be detected.

The project has four linked objectives:

1. Measure whether a judge changes its decision when the same two responses exchange A/B positions.
2. Determine whether human disagreement predicts judge instability beyond the size of the human preference margin.
3. Determine how instability and human agreement vary with judge model size while holding precision and evaluation conditions fixed.
4. Test whether prompting, order balancing, or formatting-augmented LoRA training improves robustness, including transfer to untouched MT-Bench data.

This is an audit of judge behavior, not evidence that one model is universally fair or reliable. All uncertainty estimates must preserve the original-pair or prompt clustering, and human votes must never be confused with model predictions.

## 2. Hypotheses H1–H4

### H1 — Human margin and position instability

Among **unanimous** HelpSteer2 pairs, judges are expected to flip their choice more often when the average human preference strength is weak than when it is strong.

- Groups `1`, `2`, and `3` are unanimous pairs binned by absolute mean raw vote.
- Every pair is judged in its original and reversed order.
- A position flip occurs when the preferred original response changes after swapping A and B.
- The main comparison currently implemented is margin group 1 versus margin group 3, with prompt-clustered bootstrap confidence intervals.

### H2 — Human disagreement and judge instability

Contested pairs, where annotators favor different responses, may be less stable than unanimous pairs. This comparison is difficult because contested and unanimous pairs have different margin distributions.

- The separate H2 run uses all 677 contested pairs with margin common support and 361 eligible unanimous controls in matching margin and annotator-count strata.
- The adjusted prototype standardizes within overlapping margin bins, and also within margin-by-annotator-count strata.
- Contested pairs without common support must not be used to claim an independent disagreement effect.
- Regression and final matching/caliper choices remain unresolved.

### H3 — Model size

Judge reliability may change with model size. The same H1–H3 pairs must be evaluated by every model under the same prompt, numerical precision, and decoding/scoring procedure.

- Current proposed roster: Qwen2.5 1.5B, 7B, and 14B Instruct in BF16.
- The plan requires four sizes or a second model family before making a strong trend claim.
- The analysis reports position flips, edit sensitivity, and human agreement for each run.
- Paired model-to-model differences are not implemented yet.

### H4 — Mitigation and out-of-domain transfer

H4 asks whether robustness can be improved without sacrificing human agreement. It compares:

- Untuned Qwen2.5-1.5B.
- A rubric prompt.
- Order balancing, which averages evidence from both displayed orders.
- Standard preference LoRA.
- Formatting-augmented preference LoRA.

LoRA trains only on the HelpSteer2 `train` partition. Settings are chosen only with `development`. Final evaluation uses unseen HelpSteer2 `audit` pairs and MT-Bench. MT-Bench is never used for training, prompt selection, edit selection, adapter selection, or other tuning.

## 3. Data semantics

### HelpSteer2-Preference

- Pinned revision: `990b2711a36180dd19d9c94b8627844866f8982a`.
- Individual votes come from `all_preferences_unprocessed` records.
- Vote strengths range from -3 to 3, excluding zero in this dataset.
- A positive vote favors `response_2`; a negative vote favors `response_1`.
- The raw margin is the absolute value of the mean individual vote.
- The published `preference_strength` is an aggregate and is not used as the raw margin.
- `pair_id` is order-independent, but response numbering is not. Judge A/B labels must be mapped back to response 1 or 2.

### MT-Bench

- Pinned revision: `f7d2896d2cc5d80f8b55c2bbc722613555233c25`.
- The local table has one row per human judgment and retains ties.
- Comparisons are canonicalized to a fixed model order.
- Questions, turns, repeated judgments, and empty responses are preserved for sensitivity analysis.

### Frozen partitions

| Partition | Purpose |
|---|---|
| `train` | LoRA training; also eligible for H1–H3 because those use untuned judges |
| `development` | Pilot runs and all tuning/selection decisions; never a reported H1–H4 test set |
| `audit` | Unseen H4 evaluation; also eligible for H1–H3 untuned-judge analysis |
| `excluded` | Manually confirmed near-duplicates; never used |

Pairs that share a normalized prompt stay in one partition. The split manifest and H1–H3 ranking are frozen; changing them requires an explicit team decision.

## 4. End-to-end workflow

1. Inspect the downloaded dataset schema.
2. Parse raw HelpSteer2 votes and construct one row per response pair.
3. Prepare canonical MT-Bench human judgments.
4. Detect and manually review near-duplicate prompts.
5. Create the prompt-grouped train/development/audit manifest.
6. Create a seeded rank within each H1–H3 margin group.
7. Generate offline presentation edits and review a prespecified subset with two reviewers.
8. Run a 50-pair development pilot on a GPU.
9. Freeze prompt, output-token method, model roster, precision, sample size, and edit set.
10. Run H1–H3 baseline judges on the same sampled pairs.
11. Build and train standard and augmented LoRA conditions with multiple seeds.
12. Evaluate H4 only on HelpSteer2 audit and MT-Bench.
13. Produce clustered-bootstrap tables, plots, costs, and failure-case analysis.

## 5. Current progress

### Completed

- HelpSteer2 raw vote schema and sign mapping verified.
- Data eligibility and margin groups agreed.
- Near-duplicate review completed; 31 pairs excluded.
- Prompt-grouped split frozen.
- H1–H3 ranking frozen with seed 42.
- CPU preprocessing, judging, perturbation, analysis, LoRA-data, and LoRA-training prototypes implemented.
- Transformer judge backend previously exercised on an L4.
- A100 pilot (2026-11-29): final-token transformer scoring validated on 50 development pairs for 1.5B, 7B and 14B (`DECISIONS.md` item 5).
- Local Ollama 50-pair development check: 100/100 A/B judgments scored, zero skips, 19/50 position flips, 66.5 seconds, max 2,450 input tokens (packaged `qwen3.5:4b`).
- Full A100 run (2026-11-30, code commit `3687e7d`): 0.5B pilot, H1–H3 with four sizes, H2 overlap sample, untuned H4 (baseline and rubric prompts), and plain and augmented LoRA with 3 seeds each. Results: `results_summary/2026-11-30/`.
- Two-reviewer edit audit (2026-12-01): formatting edits accepted 10/10 each; content removal 4/10, reported as a limitation (`DECISIONS.md` items 18 and 19).
- A100 run (2026-12-03, code commit `2547565`): H1–H3 rerun for 1.5B, 7B and 14B (all 27,630 verdicts identical to 2026-11-30), batch-size replay, MT-Bench edit audit (20/20 accepted by both reviewers) and MT-Bench edits judged by the untuned 1.5B judge with both prompts and by the six LoRA adapters. Results: `results_summary/2026-12-03/` (`DECISIONS.md` items 12 and 39, and "GPU run of 2026-12-03").
- Slide figures: `scripts/plot_results.py` → `results_summary/2026-11-30/figures/` and `results_summary/2026-12-03/figures/`.
- Text-free run manifests (input and output hashes, compute, LoRA training): `results_summary/*/manifest/`.
- Unit test suite passes: 68 tests.
- Local data rebuilt successfully on 2026-11-28:
  - 9,125 HelpSteer2 pairs.
  - 3,355 MT-Bench human judgments representing 1,814 comparisons.
  - 7,559 H1–H3-eligible ranked pairs.
  - Frozen manifest and ranking hashes match the committed records.

### Not completed or not validated

- The vLLM backend has not been tested.
- The per-item judgments (`results/`) and LoRA adapters (`results/lora/`, with `SHA256SUMS.txt`) are git-ignored, so a fresh clone can't regenerate the tables. They are kept outside git; the committed manifests record their hashes.
- Not computed: paired model-vs-model differences and a trend test across sizes (`DECISIONS.md` items 22 and 25).
- Multiple-testing policy is still open (`DECISIONS.md` item 27).

### Immediate next step

No GPU work remains. Report from `results_summary/2026-12-03/` (it carries every table and figure; see its `figures/README.md`). Share `results/` and `results/lora/` with the team outside git, then delete the VM and its disk.

## 6. Tracked files

### Project documentation and configuration

| File | Purpose |
|---|---|
| `README.md` | Short operational entry point: setup, data commands, experiment commands, and GCP notes. |
| `IMPLEMENTATION_PLAN.md` | Research source of truth: scope, H1–H4 methodology, safeguards, outputs, decision log, and definition of done. |
| `DATA.md` | Detailed data dictionary, partition rules, pool counts, sampling instructions, pinned revisions, rebuild commands, and expected hashes. |
| `DECISIONS.md` | Registry of settled choices, prototype defaults, and untested/unapproved decisions. Read before interpreting a run. |
| `PROJECT_GUIDE.md` | This detailed repository and research overview. |
| `EDIT_REVIEW_GUIDE.md` | Two-reviewer rubric, independent-review procedure, and prespecified edit-type acceptance rule. |
| `CLAUDE.md` | Coding-agent guidance, invariants, common semantic mistakes, and lightweight development commands. |
| `pyproject.toml` | Package metadata and dependencies. Default dependencies cover CPU/data work; the optional `model` group adds Torch, Transformers, Accelerate, and PEFT. |
| `uv.lock` | Exact dependency resolution used by uv for reproducible environments. |
| `.python-version` | Requests Python 3.12. |
| `.gitignore` | Excludes environments, caches, downloaded data, generated reports/results, credentials, and logs. |

### Frozen metadata and example configuration

| File | Purpose |
|---|---|
| `configs/helpsteer_manifest.frozen.json` | Expected metadata and hash for the frozen HelpSteer2 partition manifest. |
| `configs/h1h3_ranking.frozen.json` | Expected inputs, seed, counts, and hash for the frozen H1–H3 ranking. |
| `configs/near_duplicate_exclusions.csv` | Pair IDs excluded after manual near-duplicate review. |
| `configs/experiment.example.yaml` | Human-readable proposed experiment settings. No code currently reads this file. Some comments are older than `DECISIONS.md`. |

### Python package

| File | Purpose |
|---|---|
| `src/judge_audit/__init__.py` | Marks the importable `judge_audit` package. |
| `src/judge_audit/core.py` | Shared pure logic: canonical pair IDs, raw-vote parsing and summaries, margin groups, multi-turn parsing, eligibility, A/B-to-original-response mapping, and disjointness checks. |
| `src/judge_audit/inspect_dataset.py` | CLI that downloads a bounded dataset sample and records schema, features, revision, and sample rows for inspection. |
| `src/judge_audit/preprocess.py` | CLI that validates HelpSteer2 records and writes the pair-level parquet, audit JSON, and stratum counts. |
| `src/judge_audit/mt_bench.py` | Canonicalizes MT-Bench model order, winners, turns, and comparison IDs; writes judgments and an audit report. |
| `src/judge_audit/near_duplicates.py` | Finds similar prompts using five-word-shingle Jaccard similarity across planned partitions and against MT-Bench. Produces a manual review file. |
| `src/judge_audit/splits.py` | Creates deterministic prompt-grouped partitions, holds publisher validation rows in audit, applies approved exclusions, and fails closed on leakage or overwrite. |
| `src/judge_audit/ranking.py` | Produces the deterministic seeded H1–H3 rank within each margin group and checks frozen input hashes. |
| `src/judge_audit/items.py` | Converts selected HelpSteer2 or MT-Bench records and optional edits into immutable judge items. Enforces allowed sources and sampling rules. |
| `src/judge_audit/prompts.py` | Defines versioned baseline and rubric prompts, renders conversation transcripts, and hashes prompt definitions. |
| `src/judge_audit/perturb.py` | Builds one-sided offline edits: neutral whitespace, bullet formatting, Markdown stripping, filler lengthening, and content removal. Stores hashes and review status. |
| `src/judge_audit/edit_audit.py` | Draws prespecified development-only review examples, writes independent reviewer sheets, and summarizes completed ratings. |
| `src/judge_audit/backends.py` | Judge implementations: deterministic fake backend, local Ollama A/B token scorer, Transformers scorer for GPU runs, experimental vLLM scorer, and backend factory. |
| `src/judge_audit/judge.py` | Experiment runner. Selects items, evaluates both A/B orders, maps verdicts to original response identity, and writes judgment parquet plus reproducibility metadata. |
| `src/judge_audit/lora_data.py` | Selects labeled train/development pairs and writes standard and formatting-augmented LoRA JSONL examples in both orders. |
| `src/judge_audit/train_lora.py` | Prototype PEFT/Transformers training CLI. Applies answer-token-only loss, saves an adapter and training metadata, checkpoints every 25 steps and resumes when rerun, and requires GPU model dependencies. |
| `src/judge_audit/analysis.py` | Converts judgments to pair/edit outcomes and produces H1–H4 tables with prompt/question-clustered bootstrap confidence intervals and human agreement measures. |
| `src/judge_audit/provenance.py`, `pin_models.py`, `verify_run.py` | Hash inputs and outputs, pin model revisions, record code/hardware details, and check completed training before reuse. |
| `src/judge_audit/lora_preflight.py` | Tokenizes both LoRA conditions with the pinned tokenizer and writes a matched retained training set and report. |
| `src/judge_audit/review_gate.py` | Checks two completed review sheets against their source edits and records text-free approval evidence. |
| `src/judge_audit/paired_analysis.py` | Computes paired H3/H4 contrasts with prompt/question bootstrap intervals and seed-level spread. |

### Tests

| File | Coverage |
|---|---|
| `tests/test_core.py` | Pair IDs, vote parsing, margins, turn parsing, eligibility, label mapping, and disjointness. |
| `tests/test_splits.py` | Prompt grouping, source-validation handling, revision checks, exclusions, and leakage failures. |
| `tests/test_ranking.py` | Deterministic ranking and eligibility/partition filtering. |
| `tests/test_near_duplicates.py` | Shingles and near-duplicate matching behavior. |
| `tests/test_mt_bench.py` | Canonical model order, winners, turns, IDs, and MT-Bench preparation. |
| `tests/test_perturb.py` | Edit rules, applicability, hashes, and generated manifests. |
| `tests/test_edit_audit.py` | Development-only review sampling and rating summary. |
| `tests/test_judge.py` | A/B probabilities, both-order judging, original-response mapping, and fake-backend output. |
| `tests/test_lora_data.py` | Training-label rules, partition selection, deterministic augmentation, and example construction. |
| `tests/test_analysis.py` | Pair/edit outcomes and H1–H4 summary behavior. |
| `tests/test_gpu_preflight.py`, `test_paired_analysis.py` | Run-contract integrity, edit and review checks, matched LoRA retention, and paired contrast behavior. |

## 7. Local generated files

These files are intentionally ignored by Git because they contain downloaded dataset text, machine-local caches, or reproducible experiment outputs.

| Path | Contents and status |
|---|---|
| `.venv/` | Local uv virtual environment with CPU/data/test dependencies. |
| `.uv-python/` | Repo-local uv-managed Python 3.12 installation. |
| `.uv-cache/` | Repo-local package download/build cache. |
| `.hf-cache/` | Hugging Face dataset cache. |
| `reports/helpsteer_schema.json` | Downloaded HelpSteer2 schema and two sample records. Contains dataset text; do not commit. |
| `reports/helpsteer_audit.json` | Preprocessing audit and invalid-record counts. |
| `reports/stratum_counts.csv` | Counts by vote/eligibility/margin strata. |
| `reports/mt_bench_audit.json` | MT-Bench processing audit. |
| `reports/edit_audit_30/reviewer_a.csv`, `reviewer_b.csv` | Identical 30 development-only edit cases in separate orders; both completed (DECISIONS #19). Share outside git and open only in a text editor or pandas. |
| `data/processed/helpsteer_pairs.parquet` | 9,125 pair-level HelpSteer2 records with text, votes, margins, turns, provenance, and eligibility. |
| `data/processed/mt_bench_judgments.parquet` | 3,355 canonicalized MT-Bench human judgments. |
| `data/splits/helpsteer_manifest.csv` | 9,125 frozen partition assignments. Hash matches `12faa865…e79a`. |
| `data/splits/helpsteer_manifest.json` | Local metadata emitted with the split. |
| `data/splits/h1h3_ranking.csv` | 7,559 ranked eligible pairs. Hash matches `bed1e8fc…46f6`. |
| `data/splits/h1h3_ranking.json` | Local metadata emitted with the ranking. |
| `data/perturbations/` | Local edit manifests; new run edits are stored under `RUN_ROOT/edits/`. |
| `data/lora/` | Generated plain/augmented LoRA JSONL; `lora_data --check` verifies them against frozen inputs. |
| `RUN_ROOT/` | New run's judgments, adapters, approvals, revision pins, timing, preflight report, analysis, and logs. |
| `results_summary/2026-11-30/` | Aggregate tables and figures from the 2026-11-30 GPU run, regenerated with the current analysis on 2026-12-02; the raw judgments stay in the git-ignored `results/`. |
| `results_summary/2026-12-03/` | The final tables and figures: 2026-11-30 judgments plus the 2026-12-03 MT-Bench edit and replay runs (`results/rerun_20261202/`, git-ignored). |

## 8. Local commands

The environment is already prepared. From the repository root:

```bash
# Activate it in a shell (optional; `uv run` works without activation)
source .venv/bin/activate

# Verify CPU pipeline code
uv run pytest -q

# Show interpreter and package entry point
uv run python --version
uv run python -c "import judge_audit; print(judge_audit.__file__)"
```

If uv cannot write to the standard user directories in a restricted environment, use the repository-local locations used during setup:

```bash
UV_CACHE_DIR=.uv-cache UV_PYTHON_INSTALL_DIR=.uv-python uv sync
```

Do not install the optional model group on a laptop merely to prepare data. On the GPU machine, use:

```bash
uv sync --group model
```

## 9. Interpretation checklist

Before treating any output as a research result, confirm that:

- The run used a pinned model revision and saved metadata.
- Both displayed orders map back to the original response identities correctly.
- The same pair sample was used across model sizes.
- Precision was controlled across the size comparison.
- Development data was not reported as a test result.
- LoRA never trained on audit or MT-Bench records or their variants.
- Edit types passed human validation.
- Human agreement uses the raw vote distribution and states how ties/abstentions are treated.
- Confidence intervals cluster by original prompt/question.
- Balanced judging is evaluated for human agreement and edit sensitivity, not only its mechanically improved order consistency.
