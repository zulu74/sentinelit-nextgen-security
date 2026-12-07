# Architecture

Design documentation for the SentinelIT platform. These are the designs I built
to; implementation status lives on my own server and is not published in this repo.
Only the triage engine ([`src/`](../src/sentinelit_triage)) is code you can run here.

## SIEM event flow

```
 Event sources                 SIEM core                   Response
┌──────────────┐          ┌───────────────┐          ┌─────────────────┐
│ Honeypot     │          │ events store  │          │ Auto-block      │
│ HIDS / FIM   │────────▶ │ correlation   │────────▶ │ score >= 80     │──▶ nftables
│ WAF (CRS)    │          │ threat scores │          └─────────────────┘
│ Network      │          └───────┬───────┘
│ API / Agent  │                  ▼
└──────────────┘          ┌───────────────┐          ┌─────────────────┐
                          │ REST API      │────────▶ │ Dashboard       │
                          └───────┬───────┘          └─────────────────┘
                                  ▼
                          ┌───────────────┐
                          │ AI daily brief│──▶ email digest
                          └───────────────┘
```

Design decisions:
- **Score threshold for auto-block (80):** chosen to keep blocking rare and explainable; every block is logged with its inputs so it can be reviewed and reversed.
- **Honeypot as a signal source:** nothing legitimate talks to a honeypot, so a hit is a high-confidence event.

## Multi-tenant isolation

```
 Client A agent ─┐
 Client B agent ─┼──▶ Tenant API ──▶ per-tenant tables (events, threats, agents)
 Client C agent ─┘          │
                            ▼
                     Portal: each login sees only its own tenant_id
```

The core rule is that every query is scoped by `tenant_id` derived from the
authenticated session, never from a request parameter. This is the property to test first in any multi-tenant system.

## Risk-based prioritisation

Implemented and tested in this repo. See the [README](../README.md#the-working-code-sentinelit-triage).

## OT/ICS protocol scope

Protocols the monitoring design covers, with the attack classes each one is watched for:

| Protocol | Typical use | Attack classes considered |
|---|---|---|
| Modbus TCP | Universal | Coil manipulation, register tampering |
| OPC UA | Universal | Subscription hijacking, node browsing |
| DNP3 | Energy, water | Replay, unsolicited-response injection |
| EtherNet/IP | Rockwell | CIP service abuse, path traversal |
| PROFINET | Siemens | DCP flooding, RT frame manipulation |
| BACnet | Buildings | HVAC and access-control injection |
| S7comm | Siemens | PLC program download and stop commands |
| FINS | Omron | Memory-area reads, unauthorised uploads |
| MELSEC | Mitsubishi | Parameter tampering, forced outputs |
| IEC 61850 | Power | GOOSE injection, MMS attacks |
| CODESYS | PLC runtime | Runtime manipulation, code injection |
| HART-IP | Field instruments | Process-variable manipulation |

This is a scope list, not a coverage claim or a comparison with any vendor.
