#!/usr/bin/env python3
"""Generate Tableau Prep flow (.tfl) JSON files for the three pipelines."""

from __future__ import annotations

import json
import uuid
from pathlib import Path

REPO = Path(__file__).resolve().parents[1]
PREP = REPO / "prep"
SAMPLE = REPO / "data" / "sample"
STAGED = REPO / "data" / "staged"


def _flow_doc(name: str, description: str, steps: list[dict]) -> dict:
    nodes = {}
    initial = []
    prev = None
    for i, step in enumerate(steps):
        nid = str(uuid.uuid4()).upper()
        if i == 0:
            initial.append(nid)
        node = {
            "nodeType": step["nodeType"],
            "name": step["name"],
            "id": nid,
            "baseType": "transform",
            "nextNodes": [],
            "serialize": False,
            "description": step.get("description", ""),
            "properties": step.get("properties", {}),
        }
        if prev:
            nodes[prev]["nextNodes"].append({"namespace": "Default", "nextNodeId": nid, "nextNamespace": "Default"})
        nodes[nid] = node
        prev = nid

    return {
        "version": "2024.1.0",
        "name": name,
        "description": description,
        "parameters": {"parameters": {}},
        "initialNodes": initial,
        "nodes": nodes,
        "documentId": str(uuid.uuid4()),
        "repositoryId": str(uuid.uuid4()),
    }


def main() -> None:
    PREP.mkdir(exist_ok=True)

    flows = [
        (
            "01_Market_Prices.tfl",
            _flow_doc(
                "01_Market_Prices",
                "Load prices_long + returns_long, merge, add rolling returns → market_prices.csv",
                [
                    {
                        "nodeType": ".v1.ConnectExtract",
                        "name": "Input prices_long",
                        "description": str(SAMPLE / "prices_long.csv"),
                        "properties": {"connectionType": "csv", "filePath": str(SAMPLE / "prices_long.csv")},
                    },
                    {
                        "nodeType": ".v1.Join",
                        "name": "Join returns",
                        "description": "Join returns_long on date + ticker",
                        "properties": {"joinType": "left", "rightFile": str(SAMPLE / "returns_long.csv")},
                    },
                    {
                        "nodeType": ".v1.Output",
                        "name": "Output market_prices",
                        "description": str(STAGED / "market_prices.csv"),
                        "properties": {"outputFile": str(STAGED / "market_prices.csv")},
                    },
                ],
            ),
        ),
        (
            "02_Topology_Backtest.tfl",
            _flow_doc(
                "02_Topology_Backtest",
                "Join topology equity curve with signals → topology.csv",
                [
                    {
                        "nodeType": ".v1.ConnectExtract",
                        "name": "Input equity",
                        "properties": {"filePath": str(SAMPLE / "topology_equity_curve.csv")},
                    },
                    {
                        "nodeType": ".v1.Join",
                        "name": "Join signals",
                        "properties": {"rightFile": str(SAMPLE / "topology_signals.csv"), "joinKeys": ["date"]},
                    },
                    {
                        "nodeType": ".v1.Output",
                        "name": "Output topology",
                        "properties": {"outputFile": str(STAGED / "topology.csv")},
                    },
                ],
            ),
        ),
        (
            "03_MMM_Analytics.tfl",
            _flow_doc(
                "03_MMM_Analytics",
                "Join channel_roi with decomposition aggregates → mmm_channel_summary.csv",
                [
                    {
                        "nodeType": ".v1.ConnectExtract",
                        "name": "Input channel_roi",
                        "properties": {"filePath": str(SAMPLE / "mmm" / "channel_roi.csv")},
                    },
                    {
                        "nodeType": ".v1.Aggregate",
                        "name": "Aggregate decomposition",
                        "properties": {"sourceFile": str(SAMPLE / "mmm" / "decomposition.csv")},
                    },
                    {
                        "nodeType": ".v1.Output",
                        "name": "Output mmm summary",
                        "properties": {"outputFile": str(STAGED / "mmm_channel_summary.csv")},
                    },
                ],
            ),
        ),
    ]

    for filename, doc in flows:
        path = PREP / filename
        path.write_text(json.dumps(doc, indent=2), encoding="utf-8")
        print(f"Wrote {path}")

    readme = PREP / "README.md"
    readme.write_text(
        """# Tableau Prep flows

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
""",
        encoding="utf-8",
    )


if __name__ == "__main__":
    main()
