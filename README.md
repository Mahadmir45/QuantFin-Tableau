# QuantFin-Tableau

Unified **Tableau + Tableau Prep** dashboards for the [QuantFin](https://github.com/Mahadmir45/QuantFin) monorepo: equity markets, Topology Alpha strategy, and Bayesian Marketing Mix Modeling (MMM).

## Prerequisites

- [Tableau Desktop](https://www.tableau.com/) 2024.1+ (tested with 2024.x)
- [Tableau Prep Builder](https://www.tableau.com/products/prep)
- Python 3.10+
- Local clone of **both** repos:

```bash
cd ~/Desktop/quantprojs
git clone https://github.com/Mahadmir45/QuantFin.git
git clone https://github.com/Mahadmir45/QuantFin-Tableau.git
```

## Quick start

### 1. Export data from QuantFin

```bash
cd QuantFin-Tableau
pip install -r requirements.txt
pip install -e ../QuantFin/Analytics          # for MMM auto-run
pip install -e ../QuantFin/Quant_Portfolio/quantfin_portfolio  # for topology

export QUANTFIN_ROOT=../QuantFin   # optional if repos are siblings
python scripts/export_all.py --sample
```

This writes:

- `data/raw/` — full exports (gitignored)
- `data/sample/` — last 90 days + MMM tables (committed for offline use)

### 2. Run Tableau Prep flows

Open each flow in **Tableau Prep Builder** and run (output → `data/staged/`):

| Flow | Input | Output |
|------|-------|--------|
| `prep/01_Market_Prices.tfl` | `data/sample/prices_long.csv`, `returns_long.csv` | `data/staged/market_prices.csv` |
| `prep/02_Topology_Backtest.tfl` | `topology_*.csv` | `data/staged/topology.csv` |
| `prep/03_MMM_Analytics.tfl` | `data/sample/mmm/*.csv` | `data/staged/mmm_channel_summary.csv` |

See [docs/REFRESH.md](docs/REFRESH.md) for the full refresh checklist.

### 3. Open the dashboard

```
workbooks/QuantFin_Executive_Dashboard.twb
```

Default connections point at `data/sample/`. After Prep, repoint to `data/staged/` or refresh extracts.

## Dashboard tabs

1. **Home** — SPY return, topology Sharpe / max drawdown, top MMM channel ROI
2. **Market Overview** — price lines, returns by ticker
3. **Topology Alpha** — equity curve, regime / VIX / Betti, weights over time
4. **Portfolio Snapshot** — latest weights, drawdown
5. **Marketing MMM** — decomposition, ROI, budget allocation, scenarios

## Project layout

```
QuantFin-Tableau/
├── scripts/          # Python exporters (read QuantFin monorepo)
├── prep/             # Tableau Prep flows (.tfl)
├── workbooks/        # Tableau workbook (.twb)
├── data/sample/      # Demo CSVs (version controlled)
├── data/raw/         # Live exports (gitignored)
└── docs/             # Data dictionary & refresh guide
```

## Linked QuantFin projects

| Track | Monorepo path |
|-------|----------------|
| Market CSVs | `historical_prices.csv`, `historical_returns.csv` |
| Topology Alpha | `Quant_Portfolio/quantfin_portfolio/` |
| Bayesian MMM | `Analytics/mmm_bayesian/` |

## Environment

| Variable | Default | Description |
|----------|---------|-------------|
| `QUANTFIN_ROOT` | `../QuantFin` | Path to QuantFin monorepo |

## License

Same as QuantFin — for portfolio / research use.
