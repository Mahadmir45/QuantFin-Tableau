#!/usr/bin/env python3
"""Build staged CSVs (same outputs as Tableau Prep flows) without Prep installed."""

from __future__ import annotations

import sys
from pathlib import Path

import pandas as pd

from _paths import DATA_SAMPLE, DATA_STAGED, ensure_dirs


def build_market_prices(sample_dir: Path, staged_dir: Path) -> Path:
    prices = pd.read_csv(sample_dir / "prices_long.csv")
    returns = pd.read_csv(sample_dir / "returns_long.csv")
    prices["date"] = pd.to_datetime(prices["date"])
    returns["date"] = pd.to_datetime(returns["date"])

    market = prices.merge(
        returns[["date", "ticker", "return_1d"]],
        on=["date", "ticker"],
        how="left",
    )
    market["trade_date"] = market["date"]
    market["return_7d"] = market.groupby("ticker")["close"].pct_change(7)
    market["return_30d"] = market.groupby("ticker")["close"].pct_change(30)
    market["date"] = market["date"].dt.strftime("%Y-%m-%d")

    out = staged_dir / "market_prices.csv"
    market.to_csv(out, index=False)
    return out


def build_topology(sample_dir: Path, staged_dir: Path) -> Path:
    equity = pd.read_csv(sample_dir / "topology_equity_curve.csv")
    signals = pd.read_csv(sample_dir / "topology_signals.csv")
    weights = pd.read_csv(sample_dir / "topology_weights.csv")

    for df in (equity, signals, weights):
        df["date"] = pd.to_datetime(df["date"])

    topo = equity.merge(signals, on="date", how="left")
    weights_active = weights[weights["weight"].abs() > 1e-6].copy()
    weights_active["trade_date"] = weights_active["date"].dt.strftime("%Y-%m-%d")
    topo["trade_date"] = topo["date"].dt.strftime("%Y-%m-%d")
    topo["date"] = topo["date"].dt.strftime("%Y-%m-%d")

    out = staged_dir / "topology.csv"
    topo.to_csv(out, index=False)
    weights_active.to_csv(staged_dir / "topology_weights_active.csv", index=False)
    return out


def build_mmm(sample_dir: Path, staged_dir: Path) -> Path:
    mmm_dir = sample_dir / "mmm"
    roi = pd.read_csv(mmm_dir / "channel_roi.csv")
    decomp = pd.read_csv(mmm_dir / "decomposition.csv")
    decomp["date"] = pd.to_datetime(decomp["date"])

    media_cols = [c for c in decomp.columns if c.startswith("media_")]
    channel_contrib = []
    for col in media_cols:
        channel = col.replace("media_", "")
        channel_contrib.append({
            "channel": channel,
            "avg_contribution": decomp[col].mean(),
            "total_contribution": decomp[col].sum(),
        })
    contrib = pd.DataFrame(channel_contrib)

    if "channel" not in roi.columns:
        roi = roi.reset_index().rename(columns={roi.columns[0]: "channel"})

    summary = roi.merge(contrib, on="channel", how="left")
    summary["week_date"] = decomp["date"].max().strftime("%Y-%m-%d")

    out = staged_dir / "mmm_channel_summary.csv"
    summary.to_csv(out, index=False)

    for f in mmm_dir.glob("*.csv"):
        dest = staged_dir / f"mmm_{f.name}"
        pd.read_csv(f).to_csv(dest, index=False)
    return out


def main() -> int:
    ensure_dirs()
    sample = DATA_SAMPLE
    staged = DATA_STAGED
    if not (sample / "prices_long.csv").exists():
        print("Missing data/sample/. Run: python scripts/export_all.py --sample", file=sys.stderr)
        return 1
    try:
        build_market_prices(sample, staged)
        if (sample / "topology_equity_curve.csv").exists():
            build_topology(sample, staged)
        if (sample / "mmm" / "channel_roi.csv").exists():
            build_mmm(sample, staged)
        print(f"Staged data written to {staged}")
        return 0
    except Exception as e:
        print(f"Error: {e}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
