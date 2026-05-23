# Data dictionary

## Market (`prices_long.csv`, `returns_long.csv`)

| Column | Type | Description |
|--------|------|-------------|
| `date` | date | Trading day (YYYY-MM-DD) |
| `ticker` | string | Symbol (25 stocks + SPY in prices) |
| `close` | float | Adjusted close price |
| `return_1d` | float | Daily return (returns file only) |

## Topology

### `topology_equity_curve.csv`

| Column | Description |
|--------|-------------|
| `date` | Signal / rebalance date |
| `equity` | Portfolio equity ($) |
| `cumulative_return` | Return since backtest start |

### `topology_weights.csv`

| Column | Description |
|--------|-------------|
| `date` | Date |
| `ticker` | Holding |
| `weight` | Portfolio weight (0–1) |

### `topology_signals.csv`

| Column | Description |
|--------|-------------|
| `date` | Date |
| `regime` | Market regime label |
| `exposure` | Gross exposure scaler |
| `betti_std` | Persistence feature (topology) |
| `vix` | VIX level used for regime |

### `topology_metrics.json`

Keys: `sharpe_ratio`, `max_drawdown`, `total_return`, `annual_return`, `annual_volatility`, `calmar_ratio`, `avg_turnover`, `avg_exposure`.

## MMM (`data/sample/mmm/`)

| File | Grain | Key columns |
|------|-------|-------------|
| `decomposition.csv` | weekly × channel | `date`, `media_*`, `actual`, `predicted` |
| `channel_roi.csv` | channel | `channel`, `roi_mean`, `roi_lower`, `roi_upper` |
| `optimal_allocation.csv` | channel | `channel`, `current_spend`, `optimal_spend` |
| `response_curves.csv` | spend level × channel | `channel`, `spend`, `response` |
| `scenario_analysis.csv` | scenario | budget / revenue scenarios |
| `synthetic_data.csv` | weekly | raw spend + revenue inputs |
| `parameter_summary.csv` | parameter | MCMC posterior summaries |

Use **`week_date`** in Tableau for MMM (weekly). Use **`trade_date`** for daily finance data to avoid blending errors.
