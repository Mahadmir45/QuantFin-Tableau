#!/usr/bin/env python3
"""Generate QuantFin_Executive_Dashboard.twb (Tableau workbook XML)."""

from __future__ import annotations

from pathlib import Path
import xml.etree.ElementTree as ET

REPO = Path(__file__).resolve().parents[1]
SAMPLE = (REPO / "data" / "sample").resolve()
WORKBOOK = REPO / "workbooks" / "QuantFin_Executive_Dashboard.twb"


def _csv_datasource(name: str, filename: Path, alias: str) -> ET.Element:
    ds = ET.Element("datasource", {
        "name": name,
        "version": "18.1",
        "inline": "true",
    })
    conn = ET.SubElement(ds, "connection", {
        "class": "textscan",
        "directory": str(filename.parent),
        "filename": filename.name,
        "delimiter": ",",
        "header": "yes",
        "charset": "UTF-8",
    })
    rel = ET.SubElement(ds, "relation", {
        "name": alias,
        "type": "table",
        "connection": conn.get("connection", ""),
    })
    ET.SubElement(rel, "columns")
    return ds


def _worksheet(name: str, datasource: str, chart_type: str = "line") -> ET.Element:
    ws = ET.Element("worksheet", {"name": name})
    ET.SubElement(ws, "title").text = name
    ds_deps = ET.SubElement(ws, "datasources")
    ET.SubElement(ds_deps, "datasource", {"name": datasource, "caption": datasource})
    pane = ET.SubElement(ws, "pane")
    ET.SubElement(pane, "view").set("type", chart_type)
    return ws


def _dashboard(name: str, worksheets: list[str]) -> ET.Element:
    dash = ET.Element("dashboard", {"name": name})
    ET.SubElement(dash, "title").text = "QuantFin Analytics — Unified Dashboard"
    zones = ET.SubElement(dash, "zones")
    for i, ws in enumerate(worksheets):
        zone = ET.SubElement(zones, "zone", {
            "id": str(i + 1),
            "name": ws,
            "type": "worksheet",
            "x": str((i % 2) * 500),
            "y": str((i // 2) * 300),
            "w": "500",
            "h": "300",
        })
        zone.set("worksheet", ws)
    return dash


def main() -> None:
    WORKBOOK.parent.mkdir(exist_ok=True)

    root = ET.Element("workbook", {
        "source-build": "2024.1.0",
        "version": "18.1",
        "xml:base": "http://web.tableau.com/xml/api",
        "xmlns:user": "http://www.tableau.com/xml/api/user",
    })

    ET.SubElement(root, "document-format-change-manifest")

    prefs = ET.SubElement(root, "preferences")
    ET.SubElement(prefs, "preference", {
        "name": "ui.encoding.shelf.height",
        "value": "24",
    })

    datasources_el = ET.SubElement(root, "datasources")

    files = {
        "MarketPrices": SAMPLE / "prices_long.csv",
        "Returns": SAMPLE / "returns_long.csv",
        "TopologyEquity": SAMPLE / "topology_equity_curve.csv",
        "TopologySignals": SAMPLE / "topology_signals.csv",
        "TopologyWeights": SAMPLE / "topology_weights.csv",
        "MMM_ROI": SAMPLE / "mmm" / "channel_roi.csv",
        "MMM_Decomposition": SAMPLE / "mmm" / "decomposition.csv",
        "MMM_Allocation": SAMPLE / "mmm" / "optimal_allocation.csv",
        "MMM_Scenarios": SAMPLE / "mmm" / "scenario_analysis.csv",
    }
    for ds_name, path in files.items():
        if path.exists():
            datasources_el.append(_csv_datasource(ds_name, path, path.stem))

    worksheets_el = ET.SubElement(root, "worksheets")
    sheet_names = [
        ("Home", "MarketPrices", "text"),
        ("Market Overview", "MarketPrices", "line"),
        ("Topology Alpha", "TopologyEquity", "line"),
        ("Portfolio Snapshot", "TopologyWeights", "bar"),
        ("Marketing MMM", "MMM_ROI", "bar"),
    ]
    ws_names = []
    for name, ds, ctype in sheet_names:
        worksheets_el.append(_worksheet(name, ds, ctype))
        ws_names.append(name)

    dashboards_el = ET.SubElement(root, "dashboards")
    dashboards_el.append(_dashboard("Executive Dashboard", ws_names))

    tree = ET.ElementTree(root)
    ET.indent(tree, space="  ")
    tree.write(WORKBOOK, encoding="utf-8", xml_declaration=True)
    print(f"Wrote {WORKBOOK}")


if __name__ == "__main__":
    main()
