"""Render ranked findings as one self-contained static HTML page.

No JavaScript, no external requests, no dependencies: the page can be opened from disk,
published on GitHub Pages, or attached to an email. Every value that comes from the input
is HTML-escaped.
"""
from __future__ import annotations

from collections import Counter
from datetime import UTC, datetime
from html import escape

from .model import Finding, Priority

_CSS = """
:root{color-scheme:light dark;--bg:#fff;--fg:#14181f;--mut:#5b6573;--line:#d9dee5;--card:#f5f7fa;
--p0:#b3261e;--p1:#c2501b;--p2:#a86a00;--p3:#6b6f00;--p4:#37607a;--p5:#4b5563;--p6:#6b7280}
@media (prefers-color-scheme:dark){:root{--bg:#0f1319;--fg:#e8ecf2;--mut:#9aa5b4;--line:#27303c;
--card:#171d26;--p0:#ff8a80;--p1:#ffa070;--p2:#ffc062;--p3:#d6d86a;--p4:#8fc1e0;--p5:#b4bcc8;--p6:#9aa5b4}}
*{box-sizing:border-box}body{margin:0;background:var(--bg);color:var(--fg);
font:16px/1.5 system-ui,-apple-system,Segoe UI,Roboto,sans-serif}
main{max-width:980px;margin:0 auto;padding:24px 16px 48px}
h1{font-size:1.6rem;margin:0 0 4px}.sub{color:var(--mut);margin:0 0 20px}
.note{background:var(--card);border:1px solid var(--line);border-radius:8px;padding:12px 14px;margin:0 0 20px}
.tiles{display:flex;flex-wrap:wrap;gap:8px;margin:0 0 20px}
.tile{background:var(--card);border:1px solid var(--line);border-radius:8px;padding:8px 12px;min-width:84px}
.tile b{display:block;font-size:1.3rem}.tile span{color:var(--mut);font-size:.8rem}
.tablewrap{overflow-x:auto}table{border-collapse:collapse;width:100%}
th,td{text-align:left;padding:8px 10px;border-bottom:1px solid var(--line);white-space:nowrap}
td.act{white-space:normal}th{color:var(--mut);font-weight:600;font-size:.85rem}
td.n,th.n{text-align:right;font-variant-numeric:tabular-nums}
.pri{font-weight:700}footer{color:var(--mut);font-size:.85rem;margin-top:24px}
a{color:inherit}
.back{display:inline-block;margin:0 0 16px;color:var(--mut);text-decoration:none;font-size:.9rem}
.back:hover,.back:focus-visible{text-decoration:underline}
"""

# Forced dark theme, used when the report is shown inside a dark site.
_DARK = """
:root{color-scheme:dark;--bg:#04060a;--fg:#e8ecf2;--mut:#9aa5b4;--line:#27303c;--card:#0d121a;
--p0:#ff8a80;--p1:#ffa070;--p2:#ffc062;--p3:#d6d86a;--p4:#8fc1e0;--p5:#b4bcc8;--p6:#9aa5b4}
"""


def _fmt(x: float | None, places: int) -> str:
    return "-" if x is None else f"{x:.{places}f}"


def render_html(
    ranked: list[tuple[Finding, Priority]],
    *,
    title: str = "Vulnerability triage report",
    source_note: str = "",
    generated_at: datetime | None = None,
    theme: str = "auto",
    back_href: str = "",
    back_label: str = "Back",
) -> str:
    """Return a complete HTML document for the ranked findings."""
    when = (generated_at or datetime.now(UTC)).strftime("%Y-%m-%d %H:%M UTC")
    counts = Counter(pr.name for _, pr in ranked)

    tiles = "".join(
        f'<div class="tile"><b style="color:var(--{p.lower()})">{counts.get(p, 0)}</b><span>{p}</span></div>'
        for p in (f"P{i}" for i in range(7))
    )

    rows = []
    for f, pr in ranked:
        color = f"var(--{pr.name.lower()})"
        rows.append(
            "<tr>"
            f'<td class="pri" style="color:{color}">{escape(pr.name)}</td>'
            f"<td>{escape(f.cve)}</td>"
            f"<td>{escape(f.asset)}</td>"
            f'<td class="n">{_fmt(f.cvss, 1)}</td>'
            f'<td class="n">{_fmt(f.epss, 3)}</td>'
            f"<td>{'yes' if f.in_kev else ''}</td>"
            f'<td class="act">{escape(pr.action)}</td>'
            "</tr>"
        )

    css = _CSS + (_DARK if theme == "dark" else "")
    back = ""
    if back_href:
        back = f'<a class="back" href="{escape(back_href, quote=True)}">&larr; {escape(back_label)}</a>'
    note = f'<p class="note">{escape(source_note)}</p>' if source_note else ""
    return (
        "<!doctype html>\n"
        '<html lang="en"><head><meta charset="utf-8">'
        '<meta name="viewport" content="width=device-width,initial-scale=1">'
        f"<title>{escape(title)}</title><style>{css}</style></head><body><main>"
        f"{back}<h1>{escape(title)}</h1>"
        f'<p class="sub">Generated {escape(when)} &middot; {len(ranked)} findings</p>'
        f"{note}"
        f'<div class="tiles">{tiles}</div>'
        '<div class="tablewrap"><table><thead><tr>'
        '<th>Priority</th><th>CVE</th><th>Asset</th><th class="n">CVSS</th>'
        '<th class="n">EPSS</th><th>KEV</th><th>Action</th>'
        f"</tr></thead><tbody>{''.join(rows)}</tbody></table></div>"
        "<footer>Priorities come from a simple rule order (CISA KEV, then EPSS, then CVSS). "
        "The thresholds are a design choice, not a standard. See the "
        '<a href="https://github.com/zulu74/sentinelit-nextgen-security">project README</a>.'
        "</footer></main></body></html>\n"
    )
