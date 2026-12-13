# Slide figures for the final results (2026-12-03), by hypothesis

Made by `uv run --with matplotlib python scripts/plot_results.py results_summary/2026-12-03` from the CSVs in the folder above. Each figure comes as a PNG (200 dpi) and an SVG; `no_titles/` has the same figures without the bold title.

**What the folder combines.** H1–H3, H2 and audit-pair H4 come from the 2026-11-30 judgments. MT-Bench comes from the 2026-12-03 `*_mt_edits` runs, which judge the unedited items again plus the edited ones; their unedited metrics equal the 2026-11-30 values to four decimals. The replay comes from the 2026-12-03 run (DECISIONS #12, #39 and "GPU run of 2026-12-03"). Run hashes and compute are in `../manifest/`.

**Every figure that also exists in `../../2026-11-30/figures/` shows the same data**, so the verdicts in [that README](../../2026-11-30/figures/README.md) apply unchanged. Four of them add a dotted line at the best possible agreement (see below): `h3_size_consistency_agreement`, `h4_agreement`, `h4_overview_2x2` and `h4_agreement_single_vs_balanced`. The others are byte-identical. This file covers the two figures the 2026-12-03 run added and what they change.

**Agreement ceiling and LoRA seeds.** [`../agreement_ceiling.md`](../agreement_ceiling.md) reads every agreement number against the best agreement a judge could reach on these votes (86% on HelpSteer2, 93% on MT-Bench comparisons with two or more votes) and lists the LoRA seeds. The four agreement figures draw that ceiling as a dotted line; `plot_results.py` reads it from `../agreement_ceiling.csv` (or from `agreement_ceiling` rows in `h3.csv`/`h4.csv` after a rerun).

Error bars are 95% cluster-bootstrap CIs (1,000 draws; clusters are prompts or MT-Bench questions). LoRA conditions show one dot per training seed (n = 3) and a bar at the seed mean.

## H4 transfer: edit flips on MT-Bench

| File | Shows | Verdict |
|---|---|---|
| `h4_edit_flips_mt_bench` | Share of MT-Bench verdicts that change when one final reply is edited (whitespace no-op, strip Markdown, convert to bullets), untuned 1.5B judge vs. plain and augmented LoRA | **H4's transfer claim is not supported: there is no extra robustness to transfer.** Untuned: no-op 7.1%, Markdown 7.7%, bullets 11.2%, so bullets sit about 4 pp above the floor and Markdown at it, as on HelpSteer2. Both LoRAs lower every flip rate (seed means: plain 4.3 / 6.4 / 7.1%, augmented 4.6 / 5.8 / 8.2%) while agreement rises (0.62 → 0.72), but the no-op drops nearly as much as the formatting edits (plain − untuned: −2.8 pp no-op, −1.3 Markdown, −4.1 bullets). Augmented − plain: +0.3, −0.7, +1.0 pp, and all nine per-seed paired CIs include 0 (`../paired.csv`). LoRA's general stability transfers; augmentation adds none |

The rubric prompt (in `../h4.csv`, not drawn) flips least under bullets (6.7%) but has the lowest position consistency (0.27), the same trade-off as on audit pairs. Edits apply to 3,628 (no-op), 843 (Markdown) and 877 (bullets) judged replies.

## Noise floor: batch-size replay

| File | Shows | Verdict |
|---|---|---|
| `replay_noise_floor` | Verdicts that change when identical H1–H3 inputs are judged again with half the batch size, next to the whitespace no-op flip rate | **The no-op floor is mostly the judge, not GPU arithmetic.** Replay changes 1.3% [0.9, 1.7], 0.4% [0.2, 0.7] and 0.4% [0.2, 0.6] of verdicts for 1.5B, 7B and 14B, against 10.9%, 6.8% and 4.3% under the no-op. The general instability that H3 subtracts, and that shrinks with size, is a real response to a meaningless edit |

Judging again at the original batch sizes reproduced all 27,630 H1–H3 verdicts of the 2026-11-30 run.
