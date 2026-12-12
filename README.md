# SentinelIT NextGen: Security Platform Reference

[![CI](https://github.com/zulu74/sentinelit-nextgen-security/actions/workflows/ci.yml/badge.svg)](https://github.com/zulu74/sentinelit-nextgen-security/actions/workflows/ci.yml)
![Python](https://img.shields.io/badge/python-3.11%2B-blue)
![Dependencies](https://img.shields.io/badge/runtime%20dependencies-0-brightgreen)
[![Licence: MIT](https://img.shields.io/badge/licence-MIT-lightgrey)](LICENSE)
[![Live report](https://img.shields.io/badge/live%20report-GitHub%20Pages-blue)](https://zulu74.github.io/sentinelit-nextgen-security/)

A solo-built security platform project: SIEM, vulnerability scanning, multi-tenant
SOC portal and OT/ICS monitoring. **Honest status:** it is a personal engineering
project (its website is currently offline). It has **no customers and no
certifications**. It exists to show how I design, build and reason about security systems.

This repository holds the part I can publish and prove with tests, plus the design documents for the rest.

**See it running:** [the live triage report](https://zulu74.github.io/sentinelit-nextgen-security/) is rebuilt every night with the real CISA KEV and FIRST EPSS data, applied to a made-up inventory.

## The working code: `sentinelit-triage`

Vulnerability scanners return thousands of findings, and CVSS alone says little
about which ones attackers actually use. This tool ranks findings with three public signals:

| Signal | Source | Question it answers |
|---|---|---|
| KEV | [CISA Known Exploited Vulnerabilities](https://www.cisa.gov/known-exploited-vulnerabilities-catalog) | Is it being exploited now? |
| EPSS | [FIRST.org](https://www.first.org/epss/) | How likely is exploitation in the next 30 days? |
| CVSS | NVD / vendors | How bad if it is exploited? |

| Priority | Rule (first match wins) | Action |
|---|---|---|
| P0 | In CISA KEV | Fix today |
| P1 | EPSS ≥ 0.70 | Fix this week |
| P2 | CVSS ≥ 9.0 and EPSS ≥ 0.30 | Fix this sprint |
| P3 | CVSS ≥ 7.0 and EPSS ≥ 0.10 | Schedule soon |
| P4 | CVSS ≥ 7.0 | Schedule, low real-world evidence |
| P5 | CVSS > 0 | Next maintenance cycle |
| P6 | No usable score | Informational |

A CVSS 9.8 with a 0.1% EPSS ranks below a CVSS 6.5 with a 94% EPSS. The thresholds
are my design choice, not a standard; they are constants in [`model.py`](src/sentinelit_triage/model.py).

```console
$ python -m sentinelit_triage examples/findings.json --kev examples/kev_sample.json --epss examples/epss_sample.csv
PRI  CVE               CVSS   EPSS KEV  ACTION
P0   CVE-2021-44228    10.0      - yes  fix today (actively exploited)
P1   CVE-2099-0002      6.5   0.94      fix this week (very likely exploited)
P3   CVE-2099-0003      7.5   0.15      schedule soon
P4   CVE-2099-0001      9.8   0.00      schedule; low real-world evidence
P6   CVE-2099-0004        -      -      no action; informational
```

The sample feeds in `examples/` are tiny and illustrative. Download the real KEV and EPSS files from the links above.

```bash
pip install -e ".[dev]"
pytest -q          # 25 tests, 98% coverage, zero runtime dependencies
```

Design points worth reading: out-of-range or missing scores are treated as missing
(never as zero risk), KEV overrides every other signal, and missing EPSS degrades to
severity-only (P4) rather than being guessed.

### HTML report and the nightly live page

`--html report.html` also writes a single self-contained page (no JavaScript, no external
requests, every input value escaped), so the result can be opened from disk or emailed:

```bash
python -m sentinelit_triage examples/inventory.json --kev kev.json --epss epss.csv --html report.html
```

The workflow `.github/workflows/pages.yml` runs this every night against the made-up
inventory in `examples/inventory.json`, using the real, current CISA KEV catalogue and FIRST EPSS
scores, and publishes the page with GitHub Pages. The assets are invented; the exploitation
data is real. To turn it on once: repository **Settings, Pages, Source: GitHub Actions**.

## Design documents (not code in this repo)

| Document | Contents |
|---|---|
| [docs/ARCHITECTURE.md](docs/ARCHITECTURE.md) | SIEM event flow, multi-tenant isolation, OT protocol scope |
| [docs/SCANNER.md](docs/SCANNER.md) | The 6-layer scan pipeline and where triage fits |
| [docs/CONTROL_MAPPING.md](docs/CONTROL_MAPPING.md) | How platform features map to ISO 27001, NIS2 and Cyber Essentials controls (a mapping, not an audit) |

The server-side services described there (SIEM API, tenant API, scanner, agent) run
on my own Azure VM and are not published here yet.

## What this is not

- Not a certified or audited product
- Not in commercial use, and no uptime or breach-free claims are made
- Not compared against commercial vendors

## About

Built by **James Zulu**, a self-taught cloud-security and DevSecOps engineer in Johannesburg.
More of my work: [secure-ingest-vault](https://github.com/zulu74/secure-ingest-vault) (post-quantum hybrid encryption, passkeys),
[secure-cloud-landing-zone](https://github.com/zulu74/secure-cloud-landing-zone),
[breach-replay-aws](https://github.com/zulu74/breach-replay-aws),
[nexus-workspace](https://github.com/zulu74/nexus-workspace).

Contact: jameszulu1574@gmail.com · Business: zuluzuluinvestments@gmail.com
