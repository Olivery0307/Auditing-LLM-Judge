# Agreement read against the best possible agreement

Follow-up to the course feedback (2026-12-13): "compute the best agreement a judge could reach on these split votes and read your 54–65% against it … Report seeds for the LoRA runs too."

## The ceiling

Agreement is soft agreement: the share of human annotators who chose the judge's response. On unanimous pairs a judge can score 100%. On split votes it can't. A judge that always picks the majority scores 67% on `[−1, 1, 1]` and 50% on a 2–2 split. The **ceiling** is that majority judge's score, averaged over the same items and weighted the same way as the reported agreement.

The ceiling depends only on the human votes, so it is the same for every judge scored on the same items. A coin flip scores 50% on every pair, so **chance is 50%** everywhere.

Numbers are in `agreement_ceiling.csv`. They come from `judge_audit.analysis` with 1,000 bootstrap draws (branch `Jack_agreement_ceiling`). It scored the same items as this run (n = 1,600, 412, 1,518, 871 and 1,510), so no rerun is needed. A future rerun of the analysis writes the same rows into `h3.csv` and `h4.csv` as `agreement_ceiling*`.

| Test set | Items | Ceiling | 95% CI |
|---|---|---|---|
| H1–H3 sample, pool-weighted | 1,600 | **85.9%** | 85.0–86.9 |
| HelpSteer2 test pairs (`audit`) | 412 | **85.8%** | 84.3–87.4 |
| MT-Bench, all with a directional human vote | 1,518 | 96.0% | 95.2–96.6 |
| MT-Bench, 2 or more human votes | 871 | **93.0%** | 91.7–94.0 |

- **HelpSteer2:**
  - Unanimous pairs cap at 100%.
  - Contested pairs average a 67.9% cap (H1–H3 sample).
  - Contested pairs are 44% of the pool, so the overall ceiling is 86%.
- **MT-Bench:**
  - 647 of the 1,518 comparisons have a single human vote, which always caps at 100%. That makes 96% look like near-perfect human agreement, which it isn't.
  - Quote the 2-or-more-votes ceiling (93%) when comparing with `agreement_single_n_ge_2`.

## Reading the agreement numbers against it

"Share of reachable gain" = (agreement − 50%) / (ceiling − 50%). It's the fraction of the distance from chance to the ceiling that the judge covers.

### H3: judge size (untuned judges, 1,600-pair sample, ceiling 85.9%)

| Judge | Agreement | Share of reachable gain |
|---|---|---|
| 0.5B | 50.0% (always answers A) | 0% |
| 1.5B | 54.2% | 12% |
| 7B | 63.8% | 39% |
| 14B | 64.9% | 41% |

**Reading:** the 7B → 14B plateau (64 → 65%) is not caused by the split votes. 14B is still 21 points below what the votes allow. Larger Qwen judges help a lot from 1.5B to 7B and then barely at all. No size reaches half of the possible gain above chance. A bigger judge would help only if it broke this pattern, and nothing in the run suggests it would.

### H4: 1.5B judge with mitigations

LoRA rows are the mean of 3 seeds; the individual seeds are in brackets.

| Setup | Test pairs (ceiling 85.8%) | Share | MT-Bench, all (ceiling 96.0%) | Share | MT-Bench, ≥ 2 votes (ceiling 93.0%) | Share |
|---|---|---|---|---|---|---|
| Base | 53.6% | 10% | 62.5% | 27% | 63.0% | 30% |
| Rubric prompt | 53.0% | 8% | 58.9% | 19% | 59.1% | 21% |
| Base, order-balanced | 58.7% | 24% | 70.2% | 44% | — | — |
| Plain LoRA | 66.8% [66.2, 66.7, 67.6] | 47% | 72.4% [73.3, 71.7, 72.1] | 49% | 71.4% [72.4, 70.9, 70.9] | 50% |
| Augmented LoRA | 65.8% [66.5, 65.0, 66.0] | 44% | 72.5% [73.0, 72.5, 71.9] | 49% | 71.5% [71.6, 71.4, 71.4] | 50% |

**Reading:**
- LoRA moves the 1.5B judge from about 10% to about 45–50% of the reachable gain on both test sets.
- No setup gets past half.
- Augmentation makes no difference to agreement.

The H3 and H4 shares come from different item sets: the balanced 1,600-pair sample vs. the natural `audit` mix. Compare each share with its own ceiling, not across tables.

## LoRA seeds

Both conditions were trained with seeds **1, 2 and 3**. The records are in `../2026-11-30/manifest/training.csv`.

All six runs shared these settings:
- 6,000 training examples (none skipped as too long);
- 375 optimizer steps;
- the checkpoint chosen by dev accuracy on 400 `development` pairs.

| Condition | Seed | Best dev accuracy | Chosen step | Training time |
|---|---|---|---|---|
| Plain | 1 | 64.5% | 375 | 2,624 s |
| Plain | 2 | 65.75% | 375 | 2,596 s |
| Plain | 3 | 63.25% | 375 | 2,587 s |
| Augmented | 1 | 65.75% | 300 | 2,625 s |
| Augmented | 2 | 63.25% | 300 | 2,600 s |
| Augmented | 3 | 62.25% | 375 | 2,604 s |

Test results per seed are in `h4.csv` (rows ending `_seed1/2/3`). The mean and SD across seeds are in `h4_seeds.csv`; paired plain-vs-augmented contrasts by seed are in `paired_seeds.csv`. In the report, give the seeds and show either each seed or the mean with its range. With n = 3, the range is more honest than an SD.
