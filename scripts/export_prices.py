#!/usr/bin/env python3
"""Export wide historical prices/returns to long-format CSV for Tableau."""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

import pandas as pd

from _paths import DATA_RAW, ensure_dirs, quantfin_root


STOCKS = [
    "AAPL", "MSFT", "GOOG", "AMZN", "NVDA", "META", "TSLA", "JPM", "BAC", "GS",
    "JNJ", "PFE", "LLY", "XOM", "CVX", "PG", "KO", "PEP", "MCD", "SBUX",
    "BA", "CAT", "DUK", "DD", "WMT",
]
BENCHMARK = "SPY"


def _wide_to_long(df: pd.DataFrame, value_name: str) -> pd.DataFrame:
    df = df.copy()
    date_col = df.columns[0]
    df[date_col] = pd.to_datetime(df[date_col])
    df = df.rename(columns={date_col: "date"})
    tickers = [c for c in df.columns if c != "date"]
    long = df.melt(id_vars=["date"], value_vars=tickers, var_name="ticker", value_name=value_name)
    long = long.dropna(subset=[value_name])
    long["date"] = long["date"].dt.strftime("%Y-%m-%d")
    return long.sort_values(["date", "ticker"]).reset_index(drop=True)


def export_prices(output_dir: Path | None = None) -> dict[str, Path]:
    ensure_dirs()
    root = quantfin_root()
    out = output_dir or DATA_RAW
    out.mkdir(parents=True, exist_ok=True)

    prices_path = root / "historical_prices.csv"
    returns_path = root / "historical_returns.csv"

    if not prices_path.exists():
        raise FileNotFoundError(f"Missing {prices_path}")

    prices_wide = pd.read_csv(prices_path)
    prices_long = _wide_to_long(prices_wide, "close")
    prices_out = out / "prices_long.csv"
    prices_long.to_csv(prices_out, index=False)

    if returns_path.exists():
        returns_wide = pd.read_csv(returns_path)
        returns_long = _wide_to_long(returns_wide, "close")
        returns_long = returns_long.rename(columns={"close": "price"})
        returns_long["return_1d"] = returns_long.groupby("ticker")["price"].pct_change()
    else:
        prices_long["date"] = pd.to_datetime(prices_long["date"])
        returns_long = prices_long.copy()
        returns_long["return_1d"] = returns_long.groupby("ticker")["close"].pct_change()
        returns_long = returns_long.rename(columns={"close": "price"})
        returns_long["date"] = returns_long["date"].dt.strftime("%Y-%m-%d")

    returns_out = out / "returns_long.csv"
    returns_long.to_csv(returns_out, index=False)

    spy = prices_long[prices_long["ticker"] == BENCHMARK].copy()
    spy_out = out / "spy_benchmark.csv"
    spy.to_csv(spy_out, index=False)

    print(f"Wrote {prices_out} ({len(prices_long)} rows)")
    print(f"Wrote {returns_out} ({len(returns_long)} rows)")
    print(f"Wrote {spy_out} ({len(spy)} rows)")
    return {"prices_long": prices_out, "returns_long": returns_out, "spy_benchmark": spy_out}


def main() -> int:
    parser = argparse.ArgumentParser(description="Export market prices for Tableau")
    parser.add_argument("--output", type=Path, default=None, help="Output directory")
    args = parser.parse_args()
    try:
        export_prices(args.output)
        return 0
    except Exception as e:
        print(f"Error: {e}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
