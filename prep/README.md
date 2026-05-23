# Tableau Prep flows

Open each `.tfl` file in **Tableau Prep Builder**. If Prep cannot parse the generated JSON,
rebuild the flow manually using these steps (or run `python scripts/build_staged.py` for identical CSV output).

## 01_Market_Prices.tfl

1. Input: `data/sample/prices_long.csv`
2. Join: `data/sample/returns_long.csv` on `date`, `ticker`
3. Calculated fields: `return_7d`, `return_30d`, `trade_date` = `date`
4. Output: `data/staged/market_prices.csv`

## 02_Topology_Backtest.tfl

1. Input: `topology_equity_curve.csv`, `topology_signals.csv`
2. Join on `date`
3. Output: `data/staged/topology.csv`
4. Filter weights: `topology_weights.csv` where `weight > 0` → `topology_weights_active.csv`

## 03_MMM_Analytics.tfl

1. Input: `data/sample/mmm/channel_roi.csv`
2. Aggregate `decomposition.csv` by channel (media_* columns)
3. Join → `data/staged/mmm_channel_summary.csv`
4. Copy other mmm/*.csv to `data/staged/mmm_*.csv` (optional)
