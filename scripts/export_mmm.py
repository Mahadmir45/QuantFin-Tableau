#!/usr/bin/env python3
"""Copy latest Analytics MMM pipeline tables for Tableau."""

from __future__ import annotations

import argparse
import shutil
import subprocess
import sys
from pathlib import Path

from _paths import DATA_RAW, ensure_dirs, quantfin_root

MMM_TABLES = [
    "decomposition.csv",
    "channel_roi.csv",
    "optimal_allocation.csv",
    "response_curves.csv",
    "scenario_analysis.csv",
    "parameter_summary.csv",
    "synthetic_data.csv",
]


def _latest_run_dir(analytics_root: Path) -> Path | None:
    outputs = analytics_root / "outputs"
    if not outputs.is_dir():
        return None
    runs = sorted(outputs.glob("run_*/tables"), key=lambda p: p.parent.name, reverse=True)
    return runs[0] if runs else None


def _run_pipeline(analytics_root: Path, scenario: str = "retail") -> Path:
    print("Running MMM pipeline (quick mode)...")
    subprocess.run(
        [sys.executable, "-m", "mmm_bayesian.cli", "--scenario", scenario, "--quick"],
        cwd=str(analytics_root),
        check=True,
    )
    latest = _latest_run_dir(analytics_root)
    if latest is None:
        raise RuntimeError("Pipeline finished but no output tables found")
    return latest


def export_mmm(
    output_dir: Path | None = None,
    run_if_missing: bool = True,
    scenario: str = "retail",
) -> dict[str, Path]:
    ensure_dirs()
    root = quantfin_root()
    analytics = root / "Analytics"
    out = output_dir or (DATA_RAW / "mmm")
    out.mkdir(parents=True, exist_ok=True)

    tables_dir = _latest_run_dir(analytics)
    if tables_dir is None and run_if_missing:
        try:
            tables_dir = _run_pipeline(analytics, scenario=scenario)
        except Exception as exc:
            print(f"Pipeline run failed ({exc}); generating sample tables from synthetic data.")
            from generate_mmm_sample import generate_mmm_tables

            generate_mmm_tables(out, scenario=scenario)
            return {name: out / name for name in MMM_TABLES if (out / name).exists()}

    if tables_dir is None or not any((tables_dir / n).exists() for n in MMM_TABLES if n != "synthetic_data.csv"):
        from generate_mmm_sample import generate_mmm_tables

        print("Generating MMM tables from synthetic data.")
        generate_mmm_tables(out, scenario=scenario)
        return {name: out / name for name in MMM_TABLES if (out / name).exists()}

    copied: dict[str, Path] = {}
    for name in MMM_TABLES:
        src = tables_dir / name
        if not src.exists():
            print(f"  skip (missing): {name}")
            continue
        dest = out / name
        shutil.copy2(src, dest)
        copied[name] = dest
        print(f"  copied {name} <- {src}")

    print(f"MMM tables written to {out} ({len(copied)} files)")
    return copied


def main() -> int:
    parser = argparse.ArgumentParser(description="Export MMM tables for Tableau")
    parser.add_argument("--output", type=Path, default=None)
    parser.add_argument("--no-run", action="store_true", help="Do not auto-run pipeline if missing")
    parser.add_argument("--scenario", default="retail", choices=["retail", "luxury", "dtc"])
    args = parser.parse_args()
    try:
        export_mmm(args.output, run_if_missing=not args.no_run, scenario=args.scenario)
        return 0
    except Exception as e:
        print(f"Error: {e}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
