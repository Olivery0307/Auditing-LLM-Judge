"""Check two completed review sheets and record the exact approval evidence used by a run."""
from __future__ import annotations

import argparse
import json
from pathlib import Path

import pandas as pd

from .edit_audit import summarize
from .provenance import atomic_json, file_hashes, sha256


def check_review(review_dir: Path, edits_path: Path, types: list[str], per_side: int) -> dict:
    first, second = (pd.read_csv(review_dir / f"reviewer_{name}.csv", keep_default_na=False)
                     for name in ("a", "b"))
    if (first[["review_id", "edit_id", "target_response", "pair_id", "original_sha256", "edited_sha256"]]
            .sort_values("review_id").reset_index(drop=True) !=
            second[["review_id", "edit_id", "target_response", "pair_id", "original_sha256", "edited_sha256"]]
            .sort_values("review_id").reset_index(drop=True)).any().any():
        raise ValueError("Reviewer sheets do not describe identical edit cases")
    edits = pd.read_parquet(edits_path)
    keys = ["pair_id", "edit_id", "target_response"]
    for sheet in (first, second):
        if any(sha256_text(row.original_text) != row.original_sha256 or
               sha256_text(row.edited_text) != row.edited_sha256 for row in sheet.itertuples(index=False)):
            raise ValueError("Review sheet text does not match its hashes")
    cases = first.merge(edits[keys + ["original_sha256", "edited_sha256"]], on=keys,
                        suffixes=("", "_source"), validate="one_to_one")
    if len(cases) != len(first) or (cases.original_sha256 != cases.original_sha256_source).any() or \
            (cases.edited_sha256 != cases.edited_sha256_source).any():
        raise ValueError("Review cases do not match the source edit manifest")
    merged = summarize(first, second)
    counts = merged.groupby(["edit_id", "target_response"]).accepted_by_both.agg(["sum", "size"])
    for edit_id in types:
        for side in (1, 2):
            if (edit_id, side) not in counts.index:
                raise ValueError(f"No reviewed {edit_id} cases for response {side}")
            accepted, total = counts.loc[(edit_id, side), ["sum", "size"]]
            if total != per_side or accepted < max(1, per_side - 1):
                raise ValueError(f"{edit_id}, response {side}: {accepted}/{total} accepted; side rule fails")
        total = merged[merged.edit_id == edit_id].accepted_by_both
        if int(total.sum()) < 2 * per_side - 1:
            raise ValueError(f"{edit_id}: type rule fails")
    return {"approved_types": types, "per_side": per_side,
            "counts": {f"{kind}:side{side}": {"accepted": int(row["sum"]), "cases": int(row["size"])}
                       for (kind, side), row in counts.iterrows()},
            "review_files": file_hashes([review_dir / "reviewer_a.csv", review_dir / "reviewer_b.csv"]),
            "edits_file": str(edits_path.resolve()), "edits_sha256": sha256(edits_path)}


def sha256_text(value: str) -> str:
    import hashlib
    return hashlib.sha256(value.encode()).hexdigest()


def main() -> None:
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--review-dir", required=True)
    p.add_argument("--edits", required=True)
    p.add_argument("--types", nargs="+", required=True)
    p.add_argument("--per-side", type=int, default=5)
    p.add_argument("--out", required=True)
    a = p.parse_args()
    evidence = check_review(Path(a.review_dir), Path(a.edits), a.types, a.per_side)
    out = Path(a.out)
    if out.exists():
        if json.loads(out.read_text()) != evidence:
            raise ValueError(f"Review evidence changed since {out} was written")
        print(f"Verified review approval: {out}")
    else:
        atomic_json(out, evidence)
        print(f"Recorded review approval: {out}")


if __name__ == "__main__":
    main()
