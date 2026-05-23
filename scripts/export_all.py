#!/usr/bin/env python3
"""Run all QuantFin-Tableau data exporters."""

from __future__ import annotations

import argparse
import shutil
import sys
from pathlib import Path

from _paths import DATA_RAW, DATA_SAMPLE, ensure_dirs, quantfin_root
from export_mmm import export_mmm
from export_prices import export_prices
from export_topology import export_topology


def _trim_sample(raw_dir: Path, sample_dir: Path, days: int = 90) -> None:
    """Copy raw exports to sample/ with last N days of daily data."""
    sample_dir.mkdir(parents=True, exist_ok=True)
    (sample_dir / "mmm").mkdir(exist_ok=True)

    import pandas as pd

    for name in ["prices_long.csv", "returns_long.csv", "spy_benchmark.csv"]:
        src = raw_dir / name
        if not src.exists():
            continue
        df = pd.read_csv(src)
        df["date"] = pd.to_datetime(df["date"])
        cutoff = df["date"].max() - pd.Timedelta(days=days)
        df = df[df["date"] >= cutoff]
        df["date"] = df["date"].dt.strftime("%Y-%m-%d")
        df.to_csv(sample_dir / name, index=False)

    for name in [
        "topology_equity_curve.csv",
        "topology_weights.csv",
        "topology_signals.csv",
    ]:
        src = raw_dir / name
        if not src.exists():
            continue
        df = pd.read_csv(src)
        df["date"] = pd.to_datetime(df["date"])
        cutoff = df["date"].max() - pd.Timedelta(days=days)
        df = df[df["date"] >= cutoff]
        df["date"] = df["date"].dt.strftime("%Y-%m-%d")
        df.to_csv(sample_dir / name, index=False)

    metrics_src = raw_dir / "topology_metrics.json"
    if metrics_src.exists():
        shutil.copy2(metrics_src, sample_dir / "topology_metrics.json")

    mmm_raw = raw_dir / "mmm"
    if mmm_raw.is_dir():
        for f in mmm_raw.glob("*.csv"):
            shutil.copy2(f, sample_dir / "mmm" / f.name)


def main() -> int:
    parser = argparse.ArgumentParser(description="Export all QuantFin data for Tableau")
    parser.add_argument("--skip-mmm", action="store_true", help="Skip MMM export/run")
    parser.add_argument("--skip-topology", action="store_true", help="Skip topology backtest")
    parser.add_argument("--sample", action="store_true", help="Also build trimmed data/sample/")
    parser.add_argument("--mmm-scenario", default="retail")
    args = parser.parse_args()

    try:
        root = quantfin_root()
        print(f"QuantFin root: {root}")
        ensure_dirs()

        export_prices()
        if not args.skip_topology:
            export_topology()
        if not args.skip_mmm:
            export_mmm(scenario=args.mmm_scenario)

        if args.sample:
            _trim_sample(DATA_RAW, DATA_SAMPLE)
            print(f"Sample data written to {DATA_SAMPLE}")

        print("All exports complete.")
        return 0
    except Exception as e:
        print(f"Error: {e}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
