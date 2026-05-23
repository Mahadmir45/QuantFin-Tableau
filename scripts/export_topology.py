#!/usr/bin/env python3
"""Export Topology Alpha backtest CSVs for Tableau."""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd

from _paths import DATA_RAW, ensure_dirs, quantfin_root

STOCKS = [
    "AAPL", "MSFT", "GOOG", "AMZN", "NVDA", "META", "TSLA", "JPM", "BAC", "GS",
    "JNJ", "PFE", "LLY", "XOM", "CVX", "PG", "KO", "PEP", "MCD", "SBUX",
    "BA", "CAT", "DUK", "DD", "WMT",
]


def _load_prices(root: Path) -> pd.DataFrame:
    path = root / "historical_prices.csv"
    df = pd.read_csv(path, index_col=0, parse_dates=True)
    df.index = pd.to_datetime(df.index)
    available = [s for s in STOCKS if s in df.columns]
    return df[available].dropna(how="all").copy()


def _load_vix(prices: pd.DataFrame, root: Path) -> pd.Series:
    try:
        import yfinance as yf

        start = prices.index.min().strftime("%Y-%m-%d")
        end = (prices.index.max() + pd.Timedelta(days=1)).strftime("%Y-%m-%d")
        vix = yf.download("^VIX", start=start, end=end, progress=False)["Close"]
        if isinstance(vix, pd.DataFrame):
            vix = vix.squeeze()
        vix = vix.reindex(prices.index).ffill().bfill()
        return vix.fillna(20.0)
    except Exception:
        rng = np.random.default_rng(42)
        noise = rng.normal(0, 0.5, len(prices)).cumsum()
        return pd.Series(20 + noise, index=prices.index).clip(10, 60)


def export_topology(output_dir: Path | None = None) -> dict[str, Path]:
    ensure_dirs()
    root = quantfin_root()
    out = output_dir or DATA_RAW
    out.mkdir(parents=True, exist_ok=True)

    portfolio_root = root / "Quant_Portfolio" / "quantfin_portfolio"
    if str(portfolio_root) not in sys.path:
        sys.path.insert(0, str(portfolio_root))

    from quantfin.strategies.topology import TopologyAlphaStrategy

    prices = _load_prices(root)
    vix = _load_vix(prices, root)

    strategy = TopologyAlphaStrategy(
        stocks=list(prices.columns),
        window_size=60,
        vix_threshold=35,
        betti_threshold_low=30,
        betti_threshold_high=45,
        diffusion_time=0.5,
        use_ml=False,
    )

    results = strategy.backtest(prices, vix=vix)
    signals = results["signals"].reset_index().rename(columns={"date": "date"})
    signals["date"] = pd.to_datetime(signals["date"]).dt.strftime("%Y-%m-%d")

    equity = results["equity_curve"].reset_index()
    equity.columns = ["date", "equity"]
    equity["date"] = pd.to_datetime(equity["date"]).dt.strftime("%Y-%m-%d")
    equity["cumulative_return"] = equity["equity"] / equity["equity"].iloc[0] - 1

    weights = results["weights"].reset_index()
    weights = weights.rename(columns={"date": "date"})
    weights["date"] = pd.to_datetime(weights["date"]).dt.strftime("%Y-%m-%d")
    weights_long = weights.melt(id_vars=["date"], var_name="ticker", value_name="weight")
    weights_long = weights_long[weights_long["weight"].abs() > 1e-8]

    signal_cols = ["date", "regime", "exposure", "betti_std", "vix"]
    signals_out = signals[[c for c in signal_cols if c in signals.columns]]

    paths = {
        "topology_equity_curve": out / "topology_equity_curve.csv",
        "topology_weights": out / "topology_weights.csv",
        "topology_signals": out / "topology_signals.csv",
        "topology_metrics": out / "topology_metrics.json",
    }
    equity.to_csv(paths["topology_equity_curve"], index=False)
    weights_long.to_csv(paths["topology_weights"], index=False)
    signals_out.to_csv(paths["topology_signals"], index=False)

    metrics = {k: float(v) if isinstance(v, (np.floating, float)) else v for k, v in results["metrics"].items()}
    paths["topology_metrics"].write_text(json.dumps(metrics, indent=2), encoding="utf-8")

    print(f"Wrote topology exports to {out}")
    for name, p in paths.items():
        print(f"  {name}: {p}")
    return paths


def main() -> int:
    parser = argparse.ArgumentParser(description="Export topology backtest for Tableau")
    parser.add_argument("--output", type=Path, default=None)
    args = parser.parse_args()
    try:
        export_topology(args.output)
        return 0
    except Exception as e:
        print(f"Error: {e}", file=sys.stderr)
        import traceback
        traceback.print_exc()
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
