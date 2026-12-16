"""Command line: python -m sentinelit_triage findings.json --kev kev.json --epss epss.csv"""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

from .feeds import load_epss_csv, load_kev_json
from .model import Finding, rank
from .report import render_html


def build_findings(raw: list[dict], kev: set[str], epss: dict[str, float]) -> list[Finding]:
    out = []
    for item in raw:
        cve = str(item["cve"]).upper()
        out.append(
            Finding(
                cve=cve,
                cvss=item.get("cvss"),
                epss=item.get("epss", epss.get(cve)),
                in_kev=cve in kev or bool(item.get("in_kev", False)),
                asset=str(item.get("asset", "")),
            )
        )
    return out


def main(argv: list[str] | None = None) -> int:
    p = argparse.ArgumentParser(prog="sentinelit_triage", description=__doc__)
    p.add_argument("findings", help='JSON list: [{"cve": "CVE-...", "cvss": 9.8, "asset": "web-01"}]')
    p.add_argument("--kev", help="CISA KEV JSON file")
    p.add_argument("--epss", help="FIRST EPSS CSV file")
    p.add_argument("--json", action="store_true", help="machine-readable output")
    p.add_argument("--html", metavar="FILE", help="also write a self-contained HTML report to FILE")
    p.add_argument("--title", default="Vulnerability triage report", help="title for the HTML report")
    p.add_argument("--note", default="", help="short note shown at the top of the HTML report")
    p.add_argument("--theme", choices=["auto", "dark"], default="auto",
                   help="HTML theme: follow the reader's setting (auto) or always dark")
    p.add_argument("--back-link", metavar="URL", default="",
                   help="add a back link at the top of the HTML report")
    p.add_argument("--back-label", default="Back", help="text of the back link")
    a = p.parse_args(argv)

    kev = load_kev_json(a.kev) if a.kev else set()
    epss = load_epss_csv(a.epss) if a.epss else {}
    raw = json.loads(Path(a.findings).read_text(encoding="utf-8"))
    ranked = rank(build_findings(raw, kev, epss))

    if a.html:
        Path(a.html).write_text(
            render_html(
                ranked, title=a.title, source_note=a.note, theme=a.theme,
                back_href=a.back_link, back_label=a.back_label,
            ),
            encoding="utf-8",
        )

    if a.json:
        json.dump(
            [
                {"cve": f.cve, "asset": f.asset, "cvss": f.cvss, "epss": f.epss,
                 "in_kev": f.in_kev, "priority": pr.name, "risk_score": pr.risk_score,
                 "action": pr.action}
                for f, pr in ranked
            ],
            sys.stdout, indent=2,
        )
        print()
        return 0

    print(f"{'PRI':<4} {'CVE':<16} {'CVSS':>5} {'EPSS':>6} {'KEV':<4} ACTION")
    for f, pr in ranked:
        cv = "-" if f.cvss is None else f"{f.cvss:.1f}"
        ep = "-" if f.epss is None else f"{f.epss:.2f}"
        print(f"{pr.name:<4} {f.cve:<16} {cv:>5} {ep:>6} {'yes' if f.in_kev else '':<4} {pr.action}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
