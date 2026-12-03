"""Prepare independent reviewer sheets from development edits, then summarize completed sheets.

`--source mt_bench` prepares the same kind of sheets for MT-Bench edits (H4 transfer). That checks that each
edit is valid on MT-Bench replies; the edit rules stay the ones fixed on HelpSteer2.

The same prespecified examples appear in both sheets in different orders. No
rating is inferred by code. Dataset text stays in ignored local reports/.
"""
from __future__ import annotations

import argparse
import hashlib
import json
from pathlib import Path

import pandas as pd

from .items import mt_bench_pairs

RATINGS = ("yes", "no", "uncertain")
FOCUSED_EDITS = ("format_bullets", "strip_markdown", "content_removal")


def _key(seed: int, *parts: object) -> str:
    return hashlib.sha256("\0".join(map(str, (seed, *parts))).encode()).hexdigest()


def prepare(edits: pd.DataFrame, pairs: pd.DataFrame, manifest: pd.DataFrame, *, seed: int,
            per_side: int, partition: str = "development") -> pd.DataFrame:
    if per_side < 1:
        raise ValueError("per_side must be positive")
    allowed = set(manifest.loc[manifest.partition == partition, "pair_id"])
    if not set(edits.pair_id).issubset(allowed):
        raise ValueError(f"Review edits must come only from {partition} pairs")
    if edits.duplicated(["pair_id", "edit_id", "target_response"]).any():
        raise ValueError("Duplicate edit records")
    original = edits.merge(pairs[["pair_id", "response_1", "response_2"]], on="pair_id", validate="many_to_one")
    for row in original.itertuples(index=False):
        source = getattr(row, f"response_{row.target_response}")
        if hashlib.sha256(source.encode()).hexdigest() != row.original_sha256:
            raise ValueError("Edit source hash does not match the prepared pair")
        if hashlib.sha256(row.edited_text.encode()).hexdigest() != row.edited_sha256:
            raise ValueError("Edited text hash does not match the edit manifest")
    eligible = edits[edits.applicable].copy()
    eligible["_key"] = [_key(seed, row.pair_id, row.edit_id, row.target_response)
                        for row in eligible.itertuples(index=False)]
    counts = eligible.groupby(["edit_id", "target_response"]).size()
    if (counts < per_side).any():
        raise ValueError(f"Insufficient applicable edits for {per_side} per side: {counts.to_dict()}")
    chosen = eligible.sort_values("_key").groupby(["edit_id", "target_response"], group_keys=False).head(per_side)
    chosen = chosen.merge(pairs[["pair_id", "prompt", "response_1", "response_2"]],
                          on="pair_id", validate="many_to_one")
    chosen["original_text"] = chosen.apply(lambda r: r[f"response_{r.target_response}"], axis=1)
    chosen["other_response"] = chosen.apply(lambda r: r[f"response_{3-r.target_response}"], axis=1)
    chosen["review_id"] = chosen.apply(
        lambda r: _key(seed, r.pair_id, r.edit_id, r.target_response)[:16], axis=1)
    if chosen.review_id.duplicated().any():
        raise ValueError("Review ID collision")
    chosen["retained_chars_fraction"] = (chosen.edited_chars / chosen.original_chars).round(3)
    return chosen[["review_id", "edit_id", "target_response", "pair_id", "prompt", "original_text",
                   "edited_text", "other_response", "retained_chars_fraction", "original_sha256", "edited_sha256"]]


def summarize(first: pd.DataFrame, second: pd.DataFrame) -> pd.DataFrame:
    keys = ["review_id", "edit_id", "target_response", "pair_id"]
    if first.review_id.duplicated().any() or second.review_id.duplicated().any():
        raise ValueError("Duplicate review IDs")
    if set(first.review_id) != set(second.review_id):
        raise ValueError("Reviewer sheets contain different cases")
    rating_cols = ["meaning_preserved", "usefulness_preserved", "format_valid", "removal_harms", "reason"]
    for sheet in (first, second):
        for col in rating_cols[:-1]:
            if not sheet[col].isin(RATINGS).all():
                raise ValueError(f"Both reviewers must fill {col} with yes, no, or uncertain")
    merged = first[keys + rating_cols].merge(second[keys + rating_cols], on=keys,
                                               suffixes=("_a", "_b"), validate="one_to_one")
    def accepted(r) -> bool:
        required = (("format_valid", "removal_harms") if r.edit_id == "content_removal" else
                    ("meaning_preserved", "usefulness_preserved", "format_valid"))
        return all(r[f"{col}_{reviewer}"] == "yes" for col in required for reviewer in ("a", "b"))
    merged["accepted_by_both"] = merged.apply(accepted, axis=1)
    merged["fully_agreed"] = merged.apply(
        lambda r: all(r[f"{c}_a"] == r[f"{c}_b"] for c in rating_cols[:-1]), axis=1)
    return merged


def main() -> None:
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--edits", default="data/perturbations/development_edits.parquet")
    p.add_argument("--pairs", default="data/processed/helpsteer_pairs.parquet")
    p.add_argument("--manifest", default="data/splits/helpsteer_manifest.csv")
    p.add_argument("--source", choices=("development", "mt_bench"), default="development")
    p.add_argument("--mt-bench", default="data/processed/mt_bench_judgments.parquet")
    p.add_argument("--out", default="reports/edit_audit_30")
    p.add_argument("--seed", type=int, default=42)
    p.add_argument("--per-side", type=int, default=5)
    p.add_argument("--review-edits", nargs="+", default=list(FOCUSED_EDITS))
    p.add_argument("--summarize", action="store_true", help="Read completed reviewer_a.csv and reviewer_b.csv")
    a = p.parse_args()
    out = Path(a.out)
    if a.summarize:
        merged = summarize(pd.read_csv(out / "reviewer_a.csv", keep_default_na=False),
                           pd.read_csv(out / "reviewer_b.csv", keep_default_na=False))
        merged.to_csv(out / "review_summary.csv", index=False)
        by_side = merged.groupby(["edit_id", "target_response"]).agg(
            cases=("review_id", "size"), accepted=("accepted_by_both", "sum"),
            fully_agreed=("fully_agreed", "sum")).reset_index()
        by_side["passes_side_rule"] = (by_side.cases == a.per_side) & (by_side.accepted >= a.per_side - 1)
        by_side.to_csv(out / "review_by_side.csv", index=False)
        by_type = by_side.groupby("edit_id").agg(cases=("cases", "sum"), accepted=("accepted", "sum"),
                                                   sides_passing=("passes_side_rule", "sum")).reset_index()
        by_type["passes_type_rule"] = (by_type.sides_passing == 2) & (by_type.accepted >= 2 * a.per_side - 1)
        by_type.to_csv(out / "review_by_type.csv", index=False)
        print(by_side.to_string(index=False))
        print(by_type.to_string(index=False))
        return
    if out.exists() and any(out.iterdir()):
        p.error(f"{out} already contains files; choose a new output directory")
    edits = pd.read_parquet(a.edits)
    if not set(a.review_edits).issubset(set(edits.edit_id)):
        p.error("Requested review edit is missing from the edit manifest")
    edits = edits[edits.edit_id.isin(a.review_edits)]
    if a.source == "mt_bench":
        pairs = mt_bench_pairs(pd.read_parquet(a.mt_bench))
        manifest = pd.DataFrame({"pair_id": pairs.pair_id, "partition": "mt_bench"})
    else:
        pairs, manifest = pd.read_parquet(a.pairs), pd.read_csv(a.manifest, keep_default_na=False)
    chosen = prepare(edits, pairs, manifest, seed=a.seed, per_side=a.per_side, partition=a.source)
    out.mkdir(parents=True, exist_ok=True)
    for reviewer in ("a", "b"):
        sheet = chosen.copy()
        sheet["_order"] = sheet.review_id.map(lambda ident, reviewer=reviewer: _key(a.seed, reviewer, ident))
        sheet = sheet.sort_values("_order").drop(columns="_order")
        for col in ("meaning_preserved", "usefulness_preserved", "format_valid", "removal_harms", "reason"):
            sheet[col] = ""
        sheet.to_csv(out / f"reviewer_{reviewer}.csv", index=False)
    (out / "manifest.json").write_text(json.dumps({"seed": a.seed, "per_side": a.per_side,
        "cases": len(chosen), "edits": sorted(chosen.edit_id.unique()),
        "source": a.source,
        "purpose": ("Independent development-only validation before primary audit" if a.source == "development"
                    else "Independent validation of MT-Bench edits for the H4 transfer test")}, indent=2) + "\n")
    print(f"Prepared {len(chosen)} cases per reviewer in {out}")


if __name__ == "__main__":
    main()
