"""Content-addressed run contracts. No model imports or network access on the fake path."""
from __future__ import annotations

import hashlib
import json
import re
import subprocess
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]


def sha256(path: str | Path) -> str:
    h = hashlib.sha256()
    with Path(path).open("rb") as f:
        for block in iter(lambda: f.read(1 << 20), b""):
            h.update(block)
    return h.hexdigest()


def digest(value) -> str:
    return hashlib.sha256(json.dumps(value, sort_keys=True, separators=(",", ":")).encode()).hexdigest()


def file_hashes(paths) -> dict:
    return {str(Path(p).resolve()): sha256(p) for p in paths if p is not None}


def tree_hash(path: str | Path) -> str:
    root = Path(path)
    files = sorted(p for p in root.rglob("*") if p.is_file())
    if not files:
        raise ValueError(f"No files in {root}")
    return digest({str(p.relative_to(root)): sha256(p) for p in files})


def code_state() -> dict:
    paths = sorted((ROOT / "src/judge_audit").glob("*.py"))
    paths += [ROOT / p for p in ("scripts/run_all.sh", "uv.lock", "pyproject.toml")]
    def git(*args):
        return subprocess.run(["git", *args], cwd=ROOT, capture_output=True, text=True, check=True).stdout.strip()
    try:
        commit, dirty = git("rev-parse", "HEAD"), bool(git("status", "--porcelain"))
    except (OSError, subprocess.CalledProcessError):
        commit, dirty = "unknown", True
    return {"commit": commit, "dirty": dirty,
            "source_sha256": digest({str(p.relative_to(ROOT)): sha256(p) for p in paths})}


def contract(settings: dict, paths=()) -> dict:
    return {"schema": 1, "settings": settings, "inputs": file_hashes(paths),
            "source_sha256": code_state()["source_sha256"]}


def atomic_json(path: str | Path, value: dict) -> None:
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp = path.with_name(path.name + ".tmp")
    tmp.write_text(json.dumps(value, indent=2, sort_keys=True) + "\n")
    tmp.replace(path)


def completed(meta_path: Path, expected: dict, outputs: list[Path], *, resume: bool) -> bool:
    """Skip only a complete, identical contract with intact output bytes; never delete artifacts."""
    if not meta_path.exists():
        if any(p.exists() for p in outputs):
            raise ValueError(f"Incomplete output at {meta_path}; preserve it and choose a new output path")
        return False
    saved = json.loads(meta_path.read_text())
    if not resume:
        raise FileExistsError(f"{meta_path} exists; use --resume for an identical run or a new directory")
    if saved.get("contract") != expected:
        raise ValueError(f"Run contract mismatch at {meta_path}; settings, code or inputs changed")
    actual = {str(p.resolve()): tree_hash(p) if p.is_dir() else sha256(p) for p in outputs}
    if saved.get("outputs") != actual:
        raise ValueError(f"Output hash mismatch at {meta_path}")
    print(f"Verified complete: {meta_path}")
    return True


def output_hashes(paths) -> dict:
    return {str(Path(p).resolve()): tree_hash(p) if Path(p).is_dir() else sha256(p) for p in paths}


def resolve_revision(model: str, revision: str | None) -> str:
    revision = revision or None
    if Path(model).exists():
        raise ValueError("Use a repository model ID and a pinned revision for reproducible GPU runs")
    if revision and re.fullmatch(r"[0-9a-f]{40}", revision):
        return revision
    from huggingface_hub import HfApi
    resolved = HfApi().model_info(model, revision=revision).sha
    if not resolved or not re.fullmatch(r"[0-9a-f]{40}", resolved):
        raise ValueError(f"Could not resolve an immutable revision for {model}")
    return resolved


def verify_frozen(pairs: str | Path, manifest: str | Path, ranking: str | Path | None = None) -> None:
    frozen = json.loads((ROOT / "configs/helpsteer_manifest.frozen.json").read_text())
    for path, key in ((pairs, "pairs_sha256"), (manifest, "manifest_sha256")):
        if sha256(path) != frozen[key]:
            raise ValueError(f"{path} differs from the committed frozen {key}")
    if ranking:
        expected = json.loads((ROOT / "configs/h1h3_ranking.frozen.json").read_text())["ranking_sha256"]
        if sha256(ranking) != expected:
            raise ValueError("Ranking differs from the committed frozen hash")


def gpu_info() -> dict:
    import torch
    if not torch.cuda.is_available():
        return {"gpu": None}
    props = torch.cuda.get_device_properties(torch.cuda.current_device())
    return {"gpu": props.name, "gpu_total_memory_bytes": props.total_memory,
            "cuda_version": torch.version.cuda, "peak_device_memory_bytes": torch.cuda.max_memory_allocated()}
