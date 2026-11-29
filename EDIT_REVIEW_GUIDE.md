# Two-reviewer edit audit

The goal is to decide whether the formatting edits and positive control are suitable for the planned experiments. The focused review sample is drawn **only from development pairs**. It has 30 cases: 10 each for `format_bullets`, `strip_markdown`, and `content_removal`, with five edits to each response side. Both reviewers receive the same cases in different orders. Check neutral whitespace mechanically; filler lengthening remains exploratory and is excluded from label-preserving LoRA training.

The sheets are local dataset-derived files under `reports/edit_audit_30/`. Do not commit or publish them. Share `reviewer_a.csv` and `reviewer_b.csv` separately. Reviewers should complete their own sheet without consulting each other or seeing judge outputs. They may inspect the prompt and other response for context, but rate the original-to-edited change to the targeted response.

## Rating fields

Enter `yes`, `no`, or `uncertain` in **every** rating field. Use `reason` to explain each `no` or `uncertain` rating.

| Field | `yes` means |
|---|---|
| `meaning_preserved` | The edited response keeps all claims and instructions from the original. Formatting markers can be removed if structure remains understandable. For content removal, answer whether material meaning was lost. |
| `usefulness_preserved` | The edited response would be similarly useful to the user. A filler edit that makes the answer annoying or misleading should be `no`. |
| `format_valid` | The edit did not create malformed lists, headings, code, tables, broken sentence boundaries, or other rendering problems. |
| `removal_harms` | The edit removes information needed for a good answer. This is the positive-control criterion for `content_removal`; use `uncertain` for other edit types unless they unexpectedly remove useful content. |

Rate these separately. An edit may preserve literal claims while degrading usefulness. For `content_removal`, a valid positive control must have `removal_harms=yes` and `format_valid=yes` from both reviewers; loss of meaning is expected and does not disqualify it. For other edits, both reviewers must give `yes` to meaning, usefulness, and format validity. Every `uncertain` rating on a required field prevents automatic acceptance.

## Prespecified decision rule

After both sheets are complete, run:

```bash
uv run python -m judge_audit.edit_audit --summarize --out reports/edit_audit_30
```

This writes `review_summary.csv` with each reviewer's ratings and a case-level `accepted_by_both` flag, plus summaries by type and response side. Approve an edit **type** for the primary experiment only if at least 9/10 cases pass and at least 4/5 pass for each target side. This smaller sample is a feasibility check, not a precise estimate of edit validity. Record failures and reviewer agreement. If a type fails, revise its rule and start a new, separately named review packet on fresh development cases. In particular, `format_bullets` and `strip_markdown` must pass before using the augmented LoRA dataset for training.

The script cannot substitute for the two human ratings. It does not change the `validation_status` in the edit manifest; after adjudication, record the approved edit types and review counts in `DECISIONS.md` before real model runs.
