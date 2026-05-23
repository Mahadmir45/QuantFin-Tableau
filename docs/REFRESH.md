# Data refresh checklist

Run weekly or after updating the QuantFin monorepo.

## 1. Update QuantFin

```bash
cd ../QuantFin
git pull
```

## 2. Re-export CSVs

```bash
cd ../QuantFin-Tableau
python scripts/export_all.py --sample
```

Optional flags:

- `--skip-mmm` — skip PyMC pipeline (use existing `Analytics/outputs/`)
- `--skip-topology` — skip backtest (reuse prior topology CSVs)
- `--no-run` on `export_mmm.py` — fail if no MMM output exists

## 3. Tableau Prep

1. Open `prep/01_Market_Prices.tfl` → Run → `data/staged/market_prices.csv`
2. Open `prep/02_Topology_Backtest.tfl` → Run → `data/staged/topology.csv`
3. Open `prep/03_MMM_Analytics.tfl` → Run → `data/staged/mmm_channel_summary.csv`

To publish `.hyper` extracts instead of CSV, change each flow output to `data/staged/*.hyper` (gitignored).

## 4. Tableau Desktop

1. Open `workbooks/QuantFin_Executive_Dashboard.twb`
2. **Data → Refresh All Extracts** (or refresh live CSV connections)
3. Verify date ranges on finance tabs (`trade_date`) vs MMM tab (`week_date`)

## 5. Commit (optional)

Only commit updated `data/sample/` if you want the public demo bundle refreshed:

```bash
git add data/sample/
git commit -m "Refresh sample data for Tableau demo"
git push
```

Do **not** commit `data/raw/` or `*.hyper` files.
