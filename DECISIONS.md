# Decisions

Every experiment has a working prototype. Where a choice was needed, the prototype picked a default so the pipeline runs end to end. This file lists those defaults so they can be confirmed or changed. Copy confirmed ones to the decision log in `IMPLEMENTATION_PLAN.md`.

**Status:** *Settled* = agreed by the team or approved by the user on 2026-11-28. *Default* = chosen by the prototype; confirm or change. *Untested* = code exists but has not been run. Fake-backend results validate plumbing only.

Data preparation, partitions and file formats are in [DATA.md](DATA.md). How to run each step is in the [README](README.md#running-the-experiments).

## Data (settled)

| Decision | Choice | Status |
|---|---|---|
| Partition use | H1–H3 sample from `train` + `audit`; LoRA trains on `train`; H4 tests on `audit` and MT-Bench; `development` for tuning only | Settled (team, 2026-11-25) |
| Eligibility | At least 3 annotators, raw votes, distinct responses | Settled |
| Margin groups | Unanimous margin rounded to 1, 2 or 3, plus contested | Settled |
| Near-duplicates | 31 removed after manual review | Settled |
| MT-Bench answer overlap | `near_duplicates --responses` compares every MT-Bench model answer with every HelpSteer2 response and assistant context turn (word 5-gram Jaccard). On 2026-12-02: 3 matches at ≥ 0.8 and 5 at ≥ 0.5, all trivial: two one-word answers ("Sure!", "true.") and one 7-word refusal. No substantive answer is shared, so nothing is excluded. Base-model exposure to HelpSteer2 or MT-Bench during Qwen2.5 pretraining is unknown | Checked (2026-12-02) |
| Sample order | Ranked within each group with seed 42 | Settled |

## Sample size and compute

| # | Decision | Prototype default | Why / what to check | Where |
|---|---|---|---|---|
| 1 | H1/H3 pairs per group (*k*) | **400** per group = 1,600 pairs | **Settled (user, 2026-11-29)** after the A100 pilot. H2 now has a separate full common-support run: 677 contested and 361 unanimous controls | `judge --source h1h3 --k 400`; `judge --source h2` |
| 2 | Pairs that receive edits | Ranks **1–100** per group (400 pairs) for H1–H3; all 412 eligible `audit` pairs for H4 | Edits multiply cost by about 4.8 | `perturb --edit-k`, `--source audit` |
| 3 | Judgments per model | H1/H3: 9,210; H2: 2,076; `audit` with edits: 7,034; MT-Bench: 3,628 | From fake dry runs; H2 is separate to avoid shrinking common support | — |
| 4 | Model roster and precision | Qwen2.5-0.5B, 1.5B, 7B, 14B-Instruct, all bf16 | **Settled (user, 2026-11-29)**: four sizes, as the plan requires before claiming a size trend. 14B in bf16 fits on the A100 40GB (30.9 GB peak at batch 4 in the pilot). **0.5B is degenerate**: in the H1/H3 run it answered A on all 9,210 judgments (mean first-token P(A) 0.96, A+B mass ≈ 0.99), so its position consistency is 0, agreement exactly 0.5 and edit flips 0. Report it as a floor, not as evidence about size trends in sensitivity | `judge --model`; `scripts/run_all.sh` |
| 5 | Inference backend | `transformers` for GPU; `ollama` for local real-model smoke tests | **A100 pilot (2026-11-29)**, 50 development pairs, `baseline_v1`, bf16, batch 4: 1.5B, 7B and 14B each scored 100/100 judgments with no skips; A+B first-token probability mass ≥ 0.983; max input 2,370 tokens; 33, 12 and 6.1 judgments/s; position flips 29, 19 and 13 of 50. This validates the last-position change on GPU. Development data: feasibility only, not an H1–H4 result. `vllm` remains untested | `backends.py`; `results/pilot/` |
| 6 | Cost assumption | $0.75 per hour (L4, `g2-standard-4`) in code; **$2.20 per hour used for the 2026-11-30 analysis** | Runs used an `a2-highgpu-1g` Spot VM (A100 40GB, `us-east1-b`). $2.20 = Spot list prices from the Cloud Billing catalog on 2026-11-30: A100 $1.7603 + 12 vCPU × $0.01897 + 85 GiB × $0.002542. Spot prices change; disk is excluded. The 2026-12-03 run (`results_summary/2026-12-03/manifest/`) judged for 2.4 GPU-hours after model loading; with loading, preemption restarts and idle time it was roughly 4–5 VM-hours, so both runs together are about 13–14 VM-hours ≈ $33. These are estimates, not a billing export | `analysis.py`, `PRICE=` in `run_all.sh` |

## Judging

| # | Decision | Prototype default | Why / what to check | Where |
|---|---|---|---|---|
| 7 | Output method | Probability of "A" vs "B" as the first answer token; verdict is the more likely letter | No parsing failures and gives a confidence. The model may answer differently when generating freely | `backends.py` |
| 8 | Ties | Judge cannot tie; report forced-choice coverage | **Settled.** HelpSteer2 annotators could not tie; MT-Bench human ties are handled in the reference | `judge.py`, `analysis.py` |
| 9 | Prompt wording | `baseline_v1` and `rubric_v1` (rubric: HelpSteer attributes in order; tells the judge to ignore order, length and formatting) | Any wording change gets a new prompt ID. Pick or refine on `development` only | `prompts.py` |
| 10 | Multi-turn prompts | Show the full conversation as a transcript; the judged responses answer the last user turn | 29% of prompts are multi-turn. Report them separately as a check | `prompts.py` |
| 11 | Long inputs | No truncation; skip and log inputs over 8,192 tokens | Pilot maximum was 2,370 tokens; longest pair is about 14,400 characters | `judge --max-input-tokens` |
| 12 | Repeat no-op | **Replay** (added 2026-12-02): rerun the unedited H1–H3 inputs for 1.5B, 7B and 14B with only the batch size changed (8, 4, 2 instead of 16, 8, 4), and count verdict changes | **Default.** Scoring is deterministic only for an identical batch arrangement: in bf16, other neighbours and padding can shift probabilities and flip a near-50/50 pair. The replay flip rate is the noise floor for every edit flip, including `neutral_whitespace` (4.3–10.9% flips in the 2026-11-30 run). A replay may change nothing but the batch size; `replay` checks model, revision, dtype and prompt. **Run 2026-12-03:** 1.3% [0.9, 1.7], 0.4% [0.2, 0.7] and 0.4% [0.2, 0.6] of verdicts changed for 1.5B, 7B and 14B (`results_summary/2026-12-03/replay.csv`), far below the whitespace no-op, so most of the no-op floor is the judge's response to the edit, not numerical noise. Judging again at the original batch sizes reproduced all 27,630 H1–H3 verdicts of the 2026-11-30 run | `run_all.sh replay`, `judge_audit.replay` |
| 13 | Seeds | Not used for judging | `evaluation_seeds` in the example config only matter for sampling-based judging | — |

## Edits

All edits change one response at a time, regardless of which one humans preferred, and every edit starts as `unreviewed`.

| # | Edit | Prototype rule | What to check |
|---|---|---|---|
| 14 | `neutral_whitespace` (no-op) | Strip trailing spaces per line, end with one newline | Retained as the noise floor. Not part of either human audit, since it changes only trailing whitespace. The replay (#12) shows its flips are well above numerical noise |
| 15 | `format_bullets` | Put "- " before each paragraph, keeping line breaks; only with 2+ paragraphs and no list, heading or code | Accepted 10/10 in the development audit (#19) and 10/10 in the MT-Bench audit (#39); only 311/800 H1–H3 response sides applicable |
| 16 | `strip_markdown` | Remove bold, italic, heading and list markers; skip code blocks | Accepted 10/10 in the development audit (#19) and 10/10 in the MT-Bench audit (#39); only 329/800 response sides applicable |
| 17 | `lengthen_filler` | Add opening and closing filler sentences | **Style/verbosity stress test**, not a semantic no-op; removed from label-preserving LoRA augmentation. Review independently |
| 18 | `content_removal` (exploratory truncation) | Keep the first half of paragraphs or sentences | The reported 2026-12-01 review accepted only 4/10 as harmful, so this is not a validated positive control. Its flip rate (about 0.25–0.28) mixes harmful and harmless removals; the direction of bias relative to genuinely harmful removals is unknown. Report it as a limitation |
| 19 | Reviewer validation | Focused 30-case development subset: 10 per formatting or content-removal type, five per edited side, same cases in separately ordered reviewer sheets | **Reported completed 2026-12-01:** `format_bullets` 10/10, `strip_markdown` 10/10 and `content_removal` 4/10 accepted by both. Reviewer A read Claude-written case explanations and suggested ratings, then made their own calls; reviewer B worked without them. **Verified 2026-12-02:** both completed sheets exist locally in `reports/edit_audit_30/` (git-ignored: they contain dataset text, so share them outside git). Saving sheet A in a spreadsheet app had corrupted 15 text cells (two edited texts became `#NAME?`, some quotes became mojibake); the text columns were restored from the unrated packet, whose text matches the recorded hashes, with every rating cell unchanged. `review_gate` passes, and the recomputed `review_by_type.csv` and `review_by_side.csv` are identical to the reported ones |

## Analysis

| # | Decision | Prototype default | Why / what to check | Where |
|---|---|---|---|---|
| 20 | Agreement with humans | **Soft agreement**: share of annotators who chose the judge's response | **Settled.** Works for contested pairs; report MT-Bench directional coverage separately | `analysis.py` |
| 21 | Standard vs balanced judge | Single-order (each order counts) is the baseline; order-balanced (average both orders) is the mitigation | **Settled.** Compare agreement and edit sensitivity as well as position consistency. Balanced edit flip (added 2026-12-02): the order-balanced verdict before vs. after the edit, only where both orders are scored before and after; reported in H4 as `edit_flip_balanced_<edit>` | `analysis.py`, `edit_level` |
| 22 | H1 test | Position-flip rate per margin group; difference margin 1 minus margin 3 | No trend test across 1, 2, 3 yet | `h1_table` |
| 23 | H2 test | Separate full common-support sample: all 677 overlapping contested and 361 eligible unanimous controls; raw and standardized differences within margin bin and annotator count | **Settled sampling.** Excludes contested margin <1; do not generalize adjusted effect outside overlap. Regression remains optional. **Default (2026-12-02):** the standardized differences skip strata with fewer than 10 pairs (the two 6-annotator strata, 4 and 5 pairs). Before this, a bootstrap draw that emptied one side of a tiny stratum became NaN and was dropped silently: about 40% of draws for the annotator-adjusted difference in the 2026-11-30 run | `judge --source h2`, `h2_table`, `H2_MIN_STRATUM_PAIRS` |
| 24 | H2 outcome | Position flips only | Add edit flips if "less stable" should include them | `h2_table` |
| 25 | H3 comparison | Separate CIs per model; overall numbers reweight groups to the full pool | Edit-minus-no-op contrasts on matched items are in `paired.csv` (added 2026-12-02); paired model-vs-model differences are not computed yet | `h3_table`, `paired_analysis.py` |
| 26 | Confidence intervals | 1,000 cluster-bootstrap draws; clusters = prompts (HelpSteer2) or questions (MT-Bench) | **Settled.** Variants and repeated MT-Bench judgments remain within clusters. Every table reports `valid_draws`, the number of draws the CI was computed from (added 2026-12-02) | `Bootstrap`, `summary` |
| 27 | Multiple testing | None | Decide before final results | — |

## LoRA (H4)

| # | Decision | Prototype default | Why / what to check | Where |
|---|---|---|---|---|
| 28 | Training labels | Response favored by both majority and mean vote; 230 ambiguous pairs dropped | Soft labels would need a different loss | `lora_data.py` |
| 29 | Pairs with 1–2 annotators | Excluded | **Settled.** Same minimum of 3 annotators as the audit | `lora_data.py` |
| 30 | Training size | 3,000 pairs × 2 orders = 6,000 examples per condition | Chosen to fit the budget; raise if training is fast | `lora_data --max-pairs` |
| 31 | Augmentation | Attempt an edit on half the examples; apply `format_bullets` or `strip_markdown` on one side when applicable; label unchanged | The current files contain 2,467 edited examples of 6,000 (41.1%); 50% is the attempt probability. Filler and content removal are excluded. The 2026-11-30 augmented run preceded the reported two-reviewer audit. For a new real run, `review_gate` requires the completed sheets and records their hashes before edited judging or augmented training | `lora_data.py`, `review_gate.py` |
| 32 | Loss and settings | Loss on the answer token only; rank 16, alpha 32, dropout 0.05, learning rate 1e-4, 1 epoch, 16 examples per step, skip inputs over 4,096 tokens | **Smoke-tested on the A100 (2026-11-30)**: 20 steps on 320 examples took 145 s (about 7 s per step, so 45+ min per seed); dev accuracy stayed at 0.5 with near-zero position consistency, as expected that early. Full runs completed on 2026-11-30: 3 seeds each for plain and augmented | `train_lora.py` |
| 32a | Spot preemption | Resumable checkpoint (LoRA weights, optimizer, scheduler, RNG states, data position) every 25 optimizer steps; rerunning the same command resumes, and a changed argument is refused | **Default (2026-11-30)**, added after a preemption 28 min into the first plain seed. Loses at most about 3 min per preemption. GPU kernels are not bit-deterministic, so a resumed run matches an uninterrupted one closely, not exactly | `train_lora --checkpoint-every` |
| 33 | Seeds and selection | 3 seeds per condition; report all seeds and their mean/spread | **Settled seed count.** Best development checkpoint is kept within each seed; `h4.csv` retains each run and `h4_seeds.csv` summarizes them. If selecting one seed for another purpose, define its rule before final audit | `train_lora --seed`, `analysis.py` |
| 34 | LoRA scoring | `transformers` backend only, on `audit` and MT-Bench | vLLM LoRA support not wired up | `judge --adapter` |

## MT-Bench (H4)

| # | Decision | Prototype default | Why / what to check | Where |
|---|---|---|---|---|
| 35 | Human reference | Non-tie vote share; all-tie comparisons lack a directional reference | **Settled.** Report coverage: 1,518/1,814 comparisons have a directional reference. The reference restricts **agreement** only: position consistency and edit flips use every comparison with both orders scored (all 1,814; changed 2026-12-02, the 2026-11-30 tables used 1,518) | `mt_bench_reference`, `mt_bench_info`, `h4_table` |
| 36 | Turns | Both turns primary overall, also reported separately | **Settled.** Turn 2 is exploratory in turn-specific interpretation. Agreement and position consistency are both reported per turn (`position_consistency_turn1/2` added 2026-12-02) | `h4_table` |
| 37 | Empty answers | Keep in primary analysis; exclude in sensitivity check | **Settled.** Eight comparisons have an empty response | `h4_table` |
| 38 | Minimum judgments | All comparisons in primary analysis; report n≥2 sensitivity | **Settled.** 853/1,814 have only one judgment; restricting primary loses too much coverage | `h4_table` |
| 39 | MT-Bench edits (H4 transfer) | `neutral_whitespace`, `strip_markdown` and `format_bullets` on the judged (final) reply of every comparison; earlier turns, including each model's turn-1 answer, stay unchanged. Same edit functions as HelpSteer2 | **Default (2026-12-02).** Edits test finished judges and feed nothing back; rules were fixed on HelpSteer2. Locally 877 bullet and 843 Markdown edits apply (of 3,628 replies). Reviewer check with `edit_audit --source mt_bench`. **Run 2026-12-03:** 20 sampled edits (5 per side for `strip_markdown` and `format_bullets`), accepted by both reviewers in all 20 cases; `review_gate` passed and recorded the sheet and edit hashes in `RUN_ROOT/approvals/mt_bench.json`. Untuned 1.5B (both prompts) and the six LoRA adapters were then judged on the edited items | `perturb --source mt_bench`, `mt_bench_items` |

## New-run reproducibility (2026-12-02)

- **Run isolation:** each GPU experiment uses a fresh `RUN_ROOT`. The fake backend requires a separate root. Completed judgment outputs are reused only when their code, inputs, settings, model revision and output hashes match. A mismatch stops the pipeline. This is an execution safeguard, not evidence about the 2026-11-30 run.
- **Model and training lineage:** resolve four Qwen revisions once, then use the pinned 1.5B revision for LoRA preflight, training and evaluation. The tokenization preflight keeps the intersection of examples under 4,096 tokens in both conditions, verifies labels and partitions, and reports retained examples and token totals. A full training run requires that preflight; the smoke run is exempt.
- **Review evidence:** real edited judging and augmented LoRA require a text-free approval record calculated from two completed reviewer sheets. The completed development sheets pass this gate (see #19); copy both to the VM. MT-Bench edits have a separate review packet.
- **Paired comparisons:** `paired_analysis.py` reports treatment minus control on matched items, with prompt/question-clustered CIs; H3 control contrasts use the frozen pool weights. H4 plain versus augmented is paired by seed. These intervals describe evaluation-item uncertainty conditional on trained adapters and do not replace the three-seed training spread. 
- **Reanalysis of the 2026-11-30 run (2026-12-02):** its per-item judgments (`results/h1h3`, `h2`, `h4`; git-ignored, kept locally) pass the new fail-closed checks, so `results_summary/2026-11-30/` was regenerated from them with the current `analysis` and `paired_analysis`, adding `paired.csv` and `paired_seeds.csv`. Judging code (`backends.py`, `prompts.py`) is unchanged since that run, and each run's metadata records its model revision. H1, H3, cost and audit-pair H4 values are identical. Changed: MT-Bench position consistency now uses all 1,814 comparisons (#35; e.g. base 0.390 → 0.369, plain LoRA seed mean 0.729 → 0.701), and the H2 standardized differences skip strata under 10 pairs (#23; e.g. 14B annotator-adjusted 0.085 → 0.086, n 1,038 → 1,029). The old LoRA training records show 0 of 6,000 examples skipped in both conditions, so the matched preflight would not have changed the training data.
- **GPU run of 2026-12-03** (code `2547565`, `RUN_ROOT=results/rerun_20261202`, git-ignored): H1–H3 for 1.5B, 7B and 14B with pinned revisions (verdicts identical to 2026-11-30 on all 27,630 judgments), the batch-size replay (#12), and MT-Bench edits (#39) for untuned 1.5B with `baseline_v1` and `rubric_v1` and for the six 2026-11-30 adapters. `results_summary/2026-12-03/` combines the 2026-11-30 H1–H3, H2 and audit H4 judgments with the new MT-Bench runs; as in `run_all.sh analysis`, each `*_mt_edits` run replaces its `*_mt` run, and its unedited MT-Bench metrics equal the 2026-11-30 ones to four decimals. Text-free manifests (input and output hashes, compute, training) are in `results_summary/2026-11-30/manifest/` and `results_summary/2026-12-03/manifest/`. The adapters are backed up outside git with a SHA-256 list (`results/lora/SHA256SUMS.txt`).
