"""Loaders for the two public feeds (files you download yourself).

CISA KEV  JSON: https://www.cisa.gov/known-exploited-vulnerabilities-catalog
FIRST EPSS CSV: https://www.first.org/epss/data_stats
"""
from __future__ import annotations

import csv
import json
from pathlib import Path


def load_kev_json(path: str | Path) -> set[str]:
    data = json.loads(Path(path).read_text(encoding="utf-8"))
    return {v["cveID"].upper() for v in data.get("vulnerabilities", []) if "cveID" in v}


def load_epss_csv(path: str | Path) -> dict[str, float]:
    """EPSS files start with a '#model_version...' comment line, then cve,epss,percentile."""
    out: dict[str, float] = {}
    with Path(path).open(newline="", encoding="utf-8") as fh:
        lines = (ln for ln in fh if not ln.startswith("#"))
        for row in csv.DictReader(lines):
            try:
                out[row["cve"].upper()] = float(row["epss"])
            except (KeyError, ValueError):
                continue
    return out
