# Two-reviewer edit audit

The goal is to decide whether each automated text transformation is suitable for the planned experiments. The review sample was drawn **only from development pairs** before any primary model outcomes were examined. It has 100 cases: 20 per edit type, with 10 edits to response 1 and 10 to response 2. Both reviewers receive exactly the same cases in different orders.

The sheets are local dataset-derived files under `reports/edit_audit/`. Do not commit or publish them. Share `reviewer_a.csv` and `reviewer_b.csv` separately. Reviewers should complete their own sheet without consulting each other or seeing judge outputs. They may inspect the prompt and other response for context, but rate the original-to-edited change to the targeted response.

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
uv run python -m judge_audit.edit_audit --summarize --out reports/edit_audit
```

This writes `review_summary.csv` with each reviewer's ratings and a case-level `accepted_by_both` flag. Approve an edit **type** for the primary experiment only if at least 18/20 cases pass and at least 9/10 pass for each target side. Record the failures and reviewer agreement. If a type fails, revise its rule and start a new, separately named review packet on fresh development cases; do not select only the passing cases from the primary audit. In particular, `format_bullets` and `strip_markdown` must pass before using the current augmented LoRA dataset for training. `lengthen_filler` is a style and verbosity stress test and is excluded from LoRA regardless of its review result.

The script cannot substitute for the two human ratings. It does not change the `validation_status` in the edit manifest; after adjudication, record the approved edit types and review counts in `DECISIONS.md` before real model runs.
