"""The prioritisation model.

Three signals, applied in a fixed order (first match wins):

    P0  CVE is in CISA KEV                -> actively exploited, fix today
    P1  EPSS >= 0.70                      -> very likely exploited within 30 days
    P2  CVSS >= 9.0 and EPSS >= 0.30      -> critical severity, real likelihood
    P3  CVSS >= 7.0 and EPSS >= 0.10      -> high severity, notable likelihood
    P4  CVSS >= 7.0                       -> high theoretical severity only
    P5  CVSS  > 0                         -> low severity, patch in normal cycle
    P6  no usable score                   -> informational

The thresholds are a design choice, not a standard. They are plain constants
so they can be argued with and changed.
"""
from __future__ import annotations

from dataclasses import dataclass
from enum import IntEnum

EPSS_P1 = 0.70
EPSS_P2 = 0.30
EPSS_P3 = 0.10
CVSS_CRITICAL = 9.0
CVSS_HIGH = 7.0


class Priority(IntEnum):
    P0 = 0
    P1 = 1
    P2 = 2
    P3 = 3
    P4 = 4
    P5 = 5
    P6 = 6

    @property
    def risk_score(self) -> int:
        return {0: 100, 1: 90, 2: 80, 3: 65, 4: 40, 5: 20, 6: 5}[int(self)]

    @property
    def action(self) -> str:
        return {
            0: "fix today (actively exploited)",
            1: "fix this week (very likely exploited)",
            2: "fix this sprint",
            3: "schedule soon",
            4: "schedule; low real-world evidence",
            5: "next maintenance cycle",
            6: "no action; informational",
        }[int(self)]


@dataclass(frozen=True)
class Finding:
    cve: str
    cvss: float | None = None
    epss: float | None = None
    in_kev: bool = False
    asset: str = ""


def _valid(x: float | None, lo: float, hi: float) -> float | None:
    if x is None:
        return None
    try:
        x = float(x)
    except (TypeError, ValueError):
        return None
    return x if lo <= x <= hi else None


def prioritise(f: Finding) -> Priority:
    """Return the priority for one finding. Out-of-range scores count as missing."""
    cvss = _valid(f.cvss, 0.0, 10.0)
    epss = _valid(f.epss, 0.0, 1.0)

    if f.in_kev:
        return Priority.P0
    if epss is not None and epss >= EPSS_P1:
        return Priority.P1
    if cvss is not None and cvss >= CVSS_CRITICAL and epss is not None and epss >= EPSS_P2:
        return Priority.P2
    if cvss is not None and cvss >= CVSS_HIGH:
        if epss is not None and epss >= EPSS_P3:
            return Priority.P3
        return Priority.P4
    if cvss is not None and cvss > 0:
        return Priority.P5
    return Priority.P6


def rank(findings: list[Finding]) -> list[tuple[Finding, Priority]]:
    """Sort by priority, then EPSS, then CVSS (highest first), then CVE id."""
    scored = [(f, prioritise(f)) for f in findings]
    return sorted(
        scored,
        key=lambda t: (int(t[1]), -(t[0].epss or 0.0), -(t[0].cvss or 0.0), t[0].cve),
    )
