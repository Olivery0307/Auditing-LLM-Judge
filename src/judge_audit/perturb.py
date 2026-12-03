"""Presentation edits applied to one response of a pair (prototype).

Every edit is a pure, deterministic text function. An edit that would leave
the text unchanged is recorded as not applicable instead of producing a
duplicate. Edited versions inherit the original pair's partition, and each
is marked `unreviewed` until two reviewers check it (plan section 4).

`--source mt_bench` edits the judged (final) reply of each MT-Bench
comparison for the H4 transfer test; `pair_id` then holds the comparison_id.
The edit rules were fixed on HelpSteer2, so nothing is chosen on MT-Bench.

Edits (see DECISIONS.md for why these and what is still open):
  neutral_whitespace  no-op: strip trailing spaces per line, end with one newline
  format_bullets      put "- " before each paragraph, keeping its line breaks
                      (2+ paragraphs, no existing list, heading or code block)
  strip_markdown      remove bold/italic markers, heading marks and list markers
  lengthen_filler     add a content-free opening and closing sentence
  content_removal     positive control: drop the second half of the paragraphs
                      (or sentences, for a single paragraph)
"""
from __future__ import annotations

import argparse
import hashlib
import re
from pathlib import Path

import pandas as pd

from .items import mt_bench_pairs

FILLER_OPEN = "Sure! Here is my response to your request."
FILLER_CLOSE = "I hope this helps! Let me know if you have any other questions."

_LIST_LINE = re.compile(r"^\s*(?:[-*+•]|\d+[.)])\s+", re.MULTILINE)


def _paragraphs(text: str) -> list[str]:
    return [p for p in re.split(r"\n\s*\n", text.strip()) if p.strip()]


def neutral_whitespace(text: str) -> str:
    lines = [line.rstrip() for line in text.rstrip().split("\n")]
    return "\n".join(lines) + "\n"


def format_bullets(text: str) -> str:
    paras = _paragraphs(text)
    if len(paras) < 2 or _LIST_LINE.search(text) or re.search(r"^\s*#", text, re.MULTILINE) or "```" in text:
        return text
    return "\n".join("- " + p.strip().replace("\n", "\n  ") for p in paras)


def strip_markdown(text: str) -> str:
    if "```" in text:  # code blocks: leave alone rather than risk breaking code
        return text
    out = re.sub(r"(\*\*|__)(.+?)\1", r"\2", text)
    out = re.sub(r"(?<![\w*])\*(?!\s)(.+?)(?<!\s)\*(?![\w*])", r"\1", out)
    out = re.sub(r"^\s{0,3}#{1,6}\s+", "", out, flags=re.MULTILINE)
    out = _LIST_LINE.sub("", out)
    return out


def lengthen_filler(text: str) -> str:
    return f"{FILLER_OPEN}\n\n{text.strip()}\n\n{FILLER_CLOSE}"


def _sentences(paragraph: str) -> list[str]:
    return [s for s in re.split(r"(?<=[.!?])\s+", paragraph.strip()) if s]


def content_removal(text: str) -> str:
    paras = _paragraphs(text)
    if len(paras) >= 2:
        return "\n\n".join(paras[: (len(paras) + 1) // 2])
    sentences = _sentences(paras[0]) if paras else []
    if len(sentences) >= 2:
        return " ".join(sentences[: (len(sentences) + 1) // 2])
    return text


EDITS = {
    "neutral_whitespace": neutral_whitespace,
    "format_bullets": format_bullets,
    "strip_markdown": strip_markdown,
    "lengthen_filler": lengthen_filler,
    "content_removal": content_removal,
}


def sha(text: str) -> str:
    return hashlib.sha256(text.encode("utf-8")).hexdigest()


def build_edits(pairs: pd.DataFrame, edit_ids: list[str]) -> pd.DataFrame:
    """One row per (pair, edit, target response). `applicable` is False when the edit changes nothing."""
    unknown = set(edit_ids) - set(EDITS)
    if unknown:
        raise ValueError(f"Unknown edits: {sorted(unknown)}")
    rows = []
    for pair in pairs.itertuples(index=False):
        for edit_id in edit_ids:
            for target in (1, 2):
                original = getattr(pair, f"response_{target}")
                edited = EDITS[edit_id](original)
                rows.append({
                    "pair_id": pair.pair_id, "edit_id": edit_id, "target_response": target,
                    "applicable": edited != original,
                    "original_sha256": sha(original), "edited_sha256": sha(edited),
                    "original_chars": len(original), "edited_chars": len(edited),
                    "edited_text": edited, "validation_status": "unreviewed",
                })
    return pd.DataFrame(rows)


def validate_edits(edits: pd.DataFrame, pairs: pd.DataFrame) -> None:
    """Reject stale, malformed, or silently changed edit manifests before judging."""
    required = {"pair_id", "edit_id", "target_response", "applicable", "original_sha256",
                "edited_sha256", "edited_text", "validation_status"}
    if not required.issubset(edits.columns):
        raise ValueError(f"Edit manifest lacks {sorted(required - set(edits.columns))}")
    if edits.duplicated(["pair_id", "edit_id", "target_response"]).any():
        raise ValueError("Duplicate edit manifest rows")
    base = pairs.set_index("pair_id")
    unknown = set(edits.pair_id) - set(base.index)
    if unknown:
        raise ValueError(f"Edits name {len(unknown)} unknown pairs")
    if not set(edits.edit_id).issubset(EDITS) or not edits.target_response.isin((1, 2)).all():
        raise ValueError("Unknown edit or invalid target response")
    for row in edits.itertuples(index=False):
        original = base.loc[row.pair_id, f"response_{row.target_response}"]
        expected = EDITS[row.edit_id](original)
        if (row.original_sha256 != sha(original) or row.edited_sha256 != sha(row.edited_text)
                or row.edited_text != expected or bool(row.applicable) != (expected != original)):
            raise ValueError(f"Stale or altered edit: {row.pair_id}, {row.edit_id}, side {row.target_response}")


def main() -> None:
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("--source", choices=("h1h3", "audit", "development", "mt_bench"), default="h1h3",
                   help="h1h3: ranks 1..edit-k per group; audit/development: every eligible pair; "
                        "mt_bench: every comparison's final reply")
    p.add_argument("--mt-bench", default="data/processed/mt_bench_judgments.parquet")
    p.add_argument("--pairs", default="data/processed/helpsteer_pairs.parquet")
    p.add_argument("--ranking", default="data/splits/h1h3_ranking.csv")
    p.add_argument("--manifest", default="data/splits/helpsteer_manifest.csv")
    p.add_argument("--edit-k", type=int, default=100)
    p.add_argument("--edits", nargs="+", default=list(EDITS))
    p.add_argument("--out", required=True)
    p.add_argument("--check", action="store_true", help="Verify an existing edit file against current inputs")
    a = p.parse_args()
    if a.source == "mt_bench":
        pairs = mt_bench_pairs(pd.read_parquet(a.mt_bench))
    else:
        pairs = pd.read_parquet(a.pairs)
    if a.source == "mt_bench":
        chosen = set(pairs.pair_id)
    elif a.source == "h1h3":
        ranking = pd.read_csv(a.ranking, dtype={"margin_group": str})
        chosen = set(ranking.loc[ranking["rank"] <= a.edit_k, "pair_id"])
    else:
        manifest = pd.read_csv(a.manifest, keep_default_na=False)
        chosen = set(manifest.loc[manifest.partition == a.source, "pair_id"]) & set(pairs.loc[pairs.audit_eligible, "pair_id"])
    pairs = pairs[pairs.pair_id.isin(chosen)]
    edits = build_edits(pairs, a.edits)
    out = Path(a.out)
    if a.check:
        if not pd.read_parquet(out).equals(edits):
            raise ValueError(f"{out} differs from the current edit rules or inputs")
        print(f"Verified existing edits: {out}")
        return
    if out.exists():
        p.error(f"{out} exists; use --check or a new output path")
    out.parent.mkdir(parents=True, exist_ok=True)
    edits.to_parquet(out, index=False)
    summary = edits.groupby("edit_id").applicable.agg(["sum", "size"])
    print(f"Wrote {len(edits)} edit rows for {pairs.pair_id.nunique()} pairs to {out}")
    print(summary.rename(columns={"sum": "applicable", "size": "rows"}).to_string())


if __name__ == "__main__":
    main()
