"""Verify a completed LoRA training artifact before a resumable run skips it."""
from __future__ import annotations

import argparse
import json
from pathlib import Path

from .provenance import code_state, file_hashes, tree_hash


def main() -> None:
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--training", required=True)
    p.add_argument("--revision", required=True)
    a = p.parse_args()
    path = Path(a.training)
    record = json.loads(path.read_text())
    args = record["args"]
    if args["revision"] != a.revision:
        raise ValueError("Training model revision differs from pinned revision")
    if record.get("input_hashes") != file_hashes([args["train"], args["dev"], args.get("approval"),
                                                  Path(args["preflight"]) / "preflight.json" if args.get("preflight") else None]):
        raise ValueError("Training inputs differ from their recorded hashes")
    if record.get("code_state", {}).get("source_sha256") != code_state()["source_sha256"]:
        raise ValueError("Training source differs from its recorded hash")
    if record.get("adapter_sha256") != tree_hash(path.parent / "adapter"):
        raise ValueError("Adapter differs from its recorded hash")
    print(f"Verified completed training: {path}")


if __name__ == "__main__":
    main()
