#!/usr/bin/env python3
"""Generate MMM-shaped sample CSVs from Analytics synthetic data (no PyMC)."""

from __future__ import annotations

import sys
from pathlib import Path

import numpy as np
import pandas as pd

from _paths import DATA_RAW, ensure_dirs, quantfin_root


def generate_mmm_tables(output_dir: Path, scenario: str = "retail") -> dict[str, Path]:
    root = quantfin_root()
    analytics = root / "Analytics"
    if str(analytics) not in sys.path:
        sys.path.insert(0, str(analytics))

    from mmm_bayesian.data.synthetic import generate_synthetic_data, SCENARIOS

    df, ground_truth = generate_synthetic_data(scenario)
    output_dir.mkdir(parents=True, exist_ok=True)

    channels = [ch.name for ch in SCENARIOS[scenario].channels]
    ch_truth = ground_truth.get("channels", {})

    rng = np.random.default_rng(42)
    decomp = df[["date"]].copy()
    decomp["actual"] = df["revenue"]
    total_media = np.zeros(len(df))
    for ch in channels:
        spend_col = f"spend_{ch}"
        beta = ch_truth.get(ch, {}).get("true_beta", 0.1)
        contrib = df[spend_col] * beta * rng.uniform(0.8, 1.2)
        decomp[f"media_{ch}"] = contrib
        total_media += contrib
    decomp["baseline"] = decomp["actual"] - total_media
    decomp["predicted"] = decomp["actual"] + rng.normal(0, decomp["actual"].std() * 0.02, len(df))

    roi_rows = []
    for ch in channels:
        spend = df[f"spend_{ch}"].sum()
        contrib = decomp[f"media_{ch}"].sum()
        roi_mean = contrib / max(spend, 1)
        roi_rows.append({
            "channel": ch,
            "roi_mean": roi_mean,
            "roi_lower": roi_mean * 0.85,
            "roi_upper": roi_mean * 1.15,
            "total_spend": spend,
            "total_contribution": contrib,
        })
    roi_df = pd.DataFrame(roi_rows)

    current = {ch: df[f"spend_{ch}"].sum() for ch in channels}
    optimal_df = pd.DataFrame({
        "channel": channels,
        "current_spend": [current[c] for c in channels],
        "optimal_spend": [current[c] * rng.uniform(0.9, 1.2) for c in channels],
    })

    response_rows = []
    for ch in channels:
        for spend in np.linspace(0, df[f"spend_{ch}"].max() * 1.5, 20):
            response_rows.append({
                "channel": ch,
                "spend": spend,
                "response": spend ** 0.6 * ch_truth.get(ch, {}).get("true_beta", 0.1) * 1000,
            })
    response_df = pd.DataFrame(response_rows)

    scenarios = ["-20% budget", "baseline", "+20% budget"]
    scenario_rows = []
    base_rev = df["revenue"].sum()
    for label in scenarios:
        factor = 0.8 if "-20%" in label else (1.2 if "+20%" in label else 1.0)
        scenario_rows.append({
            "scenario": label,
            "total_budget": sum(current.values()) * factor,
            "expected_revenue": base_rev * (0.9 + 0.15 * factor),
        })
    scenario_df = pd.DataFrame(scenario_rows)

    param_df = pd.DataFrame([
        {"parameter": f"beta_{ch}", "mean": ch_truth.get(ch, {}).get("true_beta", 0.1), "sd": 0.02}
        for ch in channels
    ])

    paths = {
        "synthetic_data.csv": output_dir / "synthetic_data.csv",
        "decomposition.csv": output_dir / "decomposition.csv",
        "channel_roi.csv": output_dir / "channel_roi.csv",
        "optimal_allocation.csv": output_dir / "optimal_allocation.csv",
        "response_curves.csv": output_dir / "response_curves.csv",
        "scenario_analysis.csv": output_dir / "scenario_analysis.csv",
        "parameter_summary.csv": output_dir / "parameter_summary.csv",
    }
    df.to_csv(paths["synthetic_data.csv"], index=False)
    decomp.to_csv(paths["decomposition.csv"], index=False)
    roi_df.to_csv(paths["channel_roi.csv"], index=False)
    optimal_df.to_csv(paths["optimal_allocation.csv"], index=False)
    response_df.to_csv(paths["response_curves.csv"], index=False)
    scenario_df.to_csv(paths["scenario_analysis.csv"], index=False)
    param_df.to_csv(paths["parameter_summary.csv"], index=False)
    return paths


def main() -> int:
    ensure_dirs()
    out = DATA_RAW / "mmm"
    try:
        generate_mmm_tables(out)
        print(f"Generated MMM sample tables in {out}")
        return 0
    except Exception as e:
        print(f"Error: {e}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
