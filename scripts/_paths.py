"""Shared paths for QuantFin-Tableau export scripts."""

from __future__ import annotations

import os
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[1]
DATA_RAW = REPO_ROOT / "data" / "raw"
DATA_SAMPLE = REPO_ROOT / "data" / "sample"
DATA_STAGED = REPO_ROOT / "data" / "staged"


def quantfin_root() -> Path:
    """Resolve QuantFin monorepo root (env QUANTFIN_ROOT or sibling ../QuantFin)."""
    env = os.environ.get("QUANTFIN_ROOT")
    if env:
        return Path(env).expanduser().resolve()
    sibling = REPO_ROOT.parent / "QuantFin"
    if sibling.is_dir():
        return sibling.resolve()
    raise FileNotFoundError(
        "QuantFin monorepo not found. Set QUANTFIN_ROOT to your QuantFin clone path."
    )


def ensure_dirs() -> None:
    for d in (DATA_RAW, DATA_SAMPLE, DATA_STAGED, DATA_RAW / "mmm"):
        d.mkdir(parents=True, exist_ok=True)
