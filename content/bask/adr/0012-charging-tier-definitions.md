---
title: "ADR-0012: Charging Tier Definitions"
date: 2026-05-20
status: "accepted"
deciders: ["Bask Energy LLC"]
consulted: ["Equipment vendors (pending)"]
informed: ["Bask Capital LLC", "Marketing"]
tags: ["ev", "charging", "mcs", "tiers", "hardware"]
mermaid: false
---

## Context and Problem Statement

Bask sites offer multiple charging speed tiers to serve different customer segments (long-haul trucks, passenger EVs, overnight parking/truck rest). Each tier has different equipment costs, revenue rates, and customer profiles — which affects token pricing and site design.

## Decision Outcome

### Tier Definitions

| Tier | Name | Standard | Power | Target Customer | Stall Time | Price/kWh |
|------|------|----------|-------|-----------------|------------|-----------|
| 1 | MCS (Megawatt) | MCS / CCS2 | 350–1,500 kW | Class 6–8 trucks, fleet | 10–30 min | $0.55–$0.80 |
| 2 | Rapid DC | CCS1 / NACS | 50–350 kW | Passenger EV, light commercial | 15–45 min | $0.38–$0.55 |
| 3 | Level 2 AC | J1772 / NACS | 7–22 kW | Overnight parking, truck rest | 2–8 hrs | $0.22–$0.35 |
| 4 | Data Center | N/A | Continuous | Rack tenants (per kWh + rack fee) | Monthly | $0.08–$0.15/kWh + $300–$800/rack/mo |

### MCS Standard Notes

MCS (Megawatt Charging System) is the emerging standard for heavy-duty truck charging, developed by CharIN. As of 2026, MCS connectors deliver up to 3.75 MW. Bask deploys at 500 kW–1.5 MW per stall in Phase 1, upgradeable to full 3.75 MW via firmware and cable swap as truck fleets support higher rates.

### Connector Strategy

- MCS: MCS connector (backward compatible to CCS2)
- Rapid DC: Dual-head (CCS1 + NACS) for maximum vehicle compatibility
- Level 2: J1772 + NACS
- All chargers: networked, remotely managed, OTA firmware capable

## Links

- Related ADR: [ADR-0005 — Battery Sizing](../0005-battery-storage-sizing/)
- Spec: [Site Design](../../specs/site-design/)
