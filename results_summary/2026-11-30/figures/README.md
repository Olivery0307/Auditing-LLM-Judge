# Slide figures for the 2026-11-30 run, by hypothesis

Made by `uv run --with matplotlib python scripts/plot_results.py results_summary/2026-11-30` from the CSVs in the folder above. `h2_margin_overlap` also reads the prepared data in `data/` and is skipped when that folder is absent. Each figure comes as a PNG (200 dpi) and an SVG. `no_titles/` has the same figures without the bold title. Every figure keeps its footnote, which says what the error bars are.

The CSVs were regenerated on 2026-12-02 from the same per-item judgments with the current analysis code (DECISIONS.md, "Reanalysis"). Only MT-Bench position consistency (now over all 1,814 comparisons) and the H2 adjusted differences changed; the figures were redrawn from them.

Error bars are 95% cluster-bootstrap CIs (1,000 draws). LoRA conditions show one dot per training seed (n = 3) and a bar at the seed mean. Qwen2.5-0.5B answers A on every judgment, so it appears only as a hollow "floor" marker or is left out (DECISIONS #4).

Hypotheses are quoted from the proposal (`IMPLEMENTATION_PLAN.md` summarizes them).

## H1: among unanimous pairs, position flips fall as the margin grows

| File | Shows | Verdict |
|---|---|---|
| `h1_flip_by_margin` | Flip rate at margins 1, 2 and 3 per size, plus the margin 1 − margin 3 difference with 95% CI | **Supported for 7B (+15 pp) and 14B (+12 pp)**; 1.5B shows none (−2 pp, CI spans 0) |

## H2: contested pairs are less stable than unanimous pairs, tested beyond margin only where margins overlap

| File | Shows | Verdict |
|---|---|---|
| `h2_margin_overlap` | Margin distributions for contested vs. unanimous pairs, and H2 sample counts per stratum. Show this first: it justifies the adjusted test | Overlap is weak. Unanimous margins are always ≥ 1, while most contested margins are below 1, so the adjusted test uses 677 of 3,318 contested pairs (20%) |
| `h2_contested_vs_unanimous` | Raw and adjusted contested − unanimous flip differences per size | **Weak**: differences of +2 to +9 pp, and most CIs include 0. Only 14B's raw difference and its margin + annotator-adjusted difference exclude 0. Report descriptively, as the plan requires when overlap is weak |

## H3: scale raises agreement and consistency, but does not steadily reduce length or formatting sensitivity

| File | Shows | Verdict |
|---|---|---|
| `h3_size_consistency_agreement` | Consistency 37 → 67 → 76%; agreement 54 → 64 → 65% (1.5B → 7B → 14B) | **First half supported** |
| `h3_sensitivity_vs_size` | One panel per edit type with size on the x-axis, with the whitespace no-op drawn as a dashed floor in each panel; labels give the flip rate and the points above the floor. Content removal is an exploratory truncation test | **Second half supported once the no-op floor is subtracted.** Raw formatting flips fall (bullets 15 → 12 → 8%), but the no-op falls just as fast (11 → 7 → 4%). Above it, formatting flips stay flat at 2–5 pp (bullets +4, +5, +4; Markdown +2, +3, +2) and filler drops after 1.5B (+14 → +6 → +8). What falls with size is general jitter, not formatting sensitivity. Pooled-rate differences; the replay run will show how much of the floor is GPU noise |
| `h3_edit_shift_by_size` | Supplementary: signed change in P(edited response wins) | Bigger judges penalise removed content most |
| `h3_prefers_first` | Supplementary: which slot each size favours | 1.5B favours the second slot (31%), 14B the first (58%). 50% means no net slot preference, not no position bias: 7B picks first 49% of the time yet flips a third of its verdicts |

Caveat: with 0.5B degenerate, the size trend rests on three sizes, which the plan calls "a limited within-family observation".

## H4: mitigations improve consistency more than agreement; augmented LoRA beats plain LoRA on unseen pairs and MT-Bench

| File | Shows | Verdict |
|---|---|---|
| `h4_consistency_vs_agreement_gain` | **Main H4 figure.** Change from the base judge in consistency vs. agreement for each mitigation | **Supported for LoRA only**: +32 to +35 pp consistency vs. +10 to +13 pp agreement. Not for prompting: the rubric prompt lowers both (consistency −3 pp on audit [−8, +1], −10 pp on MT-Bench [−13, −7]). Order balancing adds +5 to +8 pp agreement, and its consistency is fixed by construction. Gains are shown without error bars; paired CIs for each difference are in `../paired.csv` (per seed for LoRA) |
| `h4_edit_flips_ablation` | Plain vs. augmented LoRA flip rate per edit type on audit pairs, with each setup's whitespace no-op rate as a dotted floor | **Not supported (mixed)**: augmented vs. plain cuts Markdown flips (15 → 9%) but not bullet flips (11 → 13.5%). Paired by seed (`../paired.csv`), augmented − plain Markdown flips are −5, −5 and −8 pp, every CI below 0; bullet flips are +4, −1 and +3 pp. LoRA halves the no-op floor (11.5 → 6%) but barely lowers formatting flips, so above the floor neither LoRA beats the base judge (Markdown +0.1 base, +8.9 plain, +2.9 augmented; bullets +3.1, +5.3, +7.4 pp). LoRA makes the judge steadier overall, not specifically less sensitive to formatting |
| `h4_overview_2x2`, `h4_position_consistency`, `h4_agreement` | Absolute levels behind the gains | — |
| `h4_agreement_single_vs_balanced` | Agreement in one order vs. averaged over both orders | One-order LoRA beats order-balancing the base judge on audit pairs and matches it on MT-Bench |
| `h4_edit_flips_all_setups` | The ablation chart with the rubric prompt added | The rubric prompt lowers most edit flips (bullets 15 → 9%, filler 21 → 16%) while lowering consistency: a trade-off, not a fix |

## Exploratory and cost

| File | Shows |
|---|---|
| `exploratory_mt_bench_agreement_by_turn` | **Agreement** by MT-Bench turn. The base judge falls on turn 2 (68 → 57%); LoRA doesn't |
| `exploratory_mt_bench_consistency_by_turn` | **Position consistency** by MT-Bench turn, all 1,814 comparisons. Every setup is less stable on turn 2: base 53 → 21%, rubric 43 → 11%, plain LoRA 76 → 64%, augmented LoRA 72 → 65% (seed means). LoRA narrows the gap but does not close it |
| `h4_edit_flips_order_balancing` | Edit flips of the single-order verdict vs. the order-balanced verdict, base judge and rubric prompt, audit pairs | **Order balancing does not reduce edit sensitivity.** For the base judge (single-order vs. balanced) the balanced verdict flips about as often after whitespace (12 vs 11%) and Markdown edits (12 vs 13%), and more after bullets (15 vs 19%), filler (21 vs 27%) and content removal (22 vs 27%). These are unpaired estimates; the paired single − balanced difference is not computed. Averaging both orders pulls inconsistent pairs toward 50%, where a small edit tips the verdict |
| `cost_per_1000_judgments` | **Estimated** dollars per 1,000 verdicts by size and by setup: measured seconds per judgment (after model loading) × an assumed $2.20 per A100-hour. Order balancing counts as two judgments per verdict. Judging alone is about $4.25 for 130,440 judgments. The whole run, including model loading, LoRA training (2,587–2,625 s per seed) and idle VM time, is about 9.3 VM-hours ≈ $23 at the same price (from the run's metadata, via an outside review; to be confirmed with `judge_audit.manifest`). Neither is a billing export |

## Figures added after this run

`plot_results.py` also draws these once the tables have the rows; until then it skips them. The first two are drawn (see above); the last two need the `mt_edits` and `replay` GPU stages of `run_all.sh`.

| File | Shows | Needs |
|---|---|---|
| `exploratory_mt_bench_consistency_by_turn` | Position consistency by MT-Bench turn, all comparisons including all-tie ones | `position_consistency_turn1/2` in `h4.csv` |
| `h4_edit_flips_order_balancing` | Edit flips in one order vs. for the order-balanced verdict, base judge and rubric prompt | `edit_flip_balanced_*` in `h4.csv` |
| `h4_edit_flips_mt_bench` | H4 transfer: whitespace, Markdown and bullet edit flips on MT-Bench, base vs. plain vs. augmented LoRA | MT-Bench `edit_flip_*` in `h4.csv` (`run_all.sh mt_edits`) |
| `replay_noise_floor` | Verdict changes when identical inputs are judged again at another batch size, next to whitespace flips | `replay.csv` (`run_all.sh replay`) |

## What this run cannot show yet

1. **H4 transfer to MT-Bench.** MT-Bench was judged only in both orders, without edits, so there are no MT-Bench edit-flip rates. The plan calls augmented vs. plain LoRA on MT-Bench "the decisive H4 test". This needs a new GPU run with edited MT-Bench items.
2. **The replay noise floor.** How much of the whitespace no-op flip rate is bf16 batch noise rather than a response to the edit needs the `replay` GPU stage.

Resolved on 2026-12-02 without new GPU work: turn-2 vs. turn-1 stability (`exploratory_mt_bench_consistency_by_turn`) and paired CIs for H4 differences (`../paired.csv`, `../paired_seeds.csv`).

Don't put H3 numbers (train + audit sample, reweighted) on the same axis as H4 numbers (audit pairs only): the samples differ.
