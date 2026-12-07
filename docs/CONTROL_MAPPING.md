# Control mapping

How platform features map to the controls of common frameworks. This is a
**design mapping to show how I think about controls**. It is not an audit, a
certification or a compliance score, and no certificate is held for any framework below.

Why no percentages: a compliance percentage is only meaningful when an
independent assessor has tested evidence for each control. A script that
checks that its own features exist produces a coverage list, not a score.

## ISO/IEC 27001:2022 Annex A themes

| Theme | Platform feature that supports it |
|---|---|
| Organisational | Written policies, asset inventory, supplier review |
| People | Training and access hygiene |
| Physical | Provided by the cloud host |
| Technological | WAF, firewall zones, logging, file-integrity monitoring, vulnerability triage, backups, cryptography |

## NIS2 Article 21(2) measures

| Ref | Measure | Supporting feature or gap |
|---|---|---|
| (a) | Risk analysis and security policies | Risk-based triage ([README](../README.md)) |
| (b) | Incident handling | SIEM correlation, auto-block, audit trail |
| (c) | Business continuity | Backups; restore never rehearsed at scale (**gap**) |
| (d) | Supply-chain security | Dependency scanning |
| (e) | Security in acquisition and maintenance | Patch prioritisation |
| (f) | Cryptography policy | TLS everywhere; see [secure-ingest-vault](https://github.com/zulu74/secure-ingest-vault) |
| (g) | HR security and access control | Role-based access |
| (h) | Multi-factor authentication | Passkeys demonstrated in secure-ingest-vault; not on every surface (**gap**) |
| (i) | Vulnerability handling | 6-layer scan pipeline |
| (j) | Cybersecurity training | None formal (**gap**) |

## Cyber Essentials (UK NCSC) five controls

Firewalls, secure configuration, user access control, malware protection and
security update management: each maps to a platform component. Cyber Essentials
certification requires an assessment by an accredited body; none has been done.
