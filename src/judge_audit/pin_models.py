"""Resolve and save immutable model revisions once for the entire GPU run."""
from __future__ import annotations

import argparse
import json
import re
from pathlib import Path

from .provenance import atomic_json, resolve_revision

MODELS = ("Qwen/Qwen2.5-0.5B-Instruct", "Qwen/Qwen2.5-1.5B-Instruct",
          "Qwen/Qwen2.5-7B-Instruct", "Qwen/Qwen2.5-14B-Instruct")


def main() -> None:
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--out", required=True)
    a = p.parse_args()
    out = Path(a.out)
    if out.exists():
        pins = json.loads(out.read_text())
        if set(pins) != set(MODELS):
            p.error("Existing revision file has the wrong model roster")
        for model, revision in pins.items():
            if not re.fullmatch(r"[0-9a-f]{40}", revision):
                p.error(f"Invalid pinned revision for {model}")
        print(f"Using pinned revisions in {out}")
        return
    pins = {model: resolve_revision(model, None) for model in MODELS}
    atomic_json(out, pins)
    print(f"Pinned {len(pins)} model revisions in {out}")


if __name__ == "__main__":
    main()
