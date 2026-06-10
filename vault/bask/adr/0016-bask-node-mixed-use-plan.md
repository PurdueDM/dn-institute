---
aliases:
- 'ADR-0016: Bask Node Mixed-Use Master Plan'
- ADR-0016
date: '2026-05-20'
deciders:
- Boutwell Family Trust
- Bask Energy LLC
status: accepted
tags:
- node
- mixed-use
- phased
- resort
- data-center
- c-store
- bask
- adr
title: 'ADR-0016: Bask Node Mixed-Use Master Plan'
---


## Context and Problem Statement

A single-use EV charging site leaves revenue on the table. Sites acquire prime highway land and draw thousands of vehicles per day. That traffic and infrastructure can support multiple revenue streams — data centers, convenience retail, hospitality, AI colocation — that compound the return on land investment.

## Decision Outcome

**Every Bask site is designed as a "Bask Node" with phased multi-revenue build-out.** Land is purchased at final build-out size from day 1; infrastructure is pre-wired for all future phases.

### Node Build-Out Phases

```mermaid
graph LR
    P1["Phase 1\nEV Charging\n(open at launch)"]
    P2["Phase 2\nData Center Pods\n(add when EV proves traffic)"]
    P3["Phase 3\nC-Store + Driver Lounge\n(add at 6 months)"]
    P4["Phase 4\nMicro-Resort / Hotel\n(add at Year 1)"]
    P5["Phase 5\nAI Colocation\n(Bask AI Services infra)"]

    P1 --> P2 --> P3 --> P4 --> P5
```

### Node Size Configurations

| Node | Acres | MCS | Rapid DC | Level 2 | DC Racks | Est. CapEx | Rev Target/yr |
|------|-------|-----|----------|---------|----------|-----------|--------------|
| Micro | 2 | 3 | 5 | 10 | 2 | $4M | $800K |
| Standard | 5 | 10 | 10 | 20 | 10 | $12M | $4M |
| Flagship | 15 | 20 | 20 | 40 | 20 | $28M | $12M |
| Mega Hub | 50+ | 50 | 50 | 100 | 100 | $90M | $40M+ |

### Pre-Wiring Rule

**Every node is pre-wired for all future phases at initial construction.** Cost premium: ~8% of civil CapEx. This eliminates future trenching, permitting delays, and utility shutdowns. Conduit is stubbed out to future phase footprints; switchgear has expansion bays reserved; battery and solar inverter has headroom for Phase 2+ loads.

### Revenue Stacking

At a Flagship Node fully built out:
- EV charging: $12M/year
- Data center hosting: $3M/year (20 racks × $12,500/month avg)
- C-store + food: $1.5M/year (franchise or operated)
- Hotel (50 rooms): $2M/year
- AI colocation: $1M/year (Bask AI Services)
- **Total: ~$19.5M/year** on 15 acres — vs. $12M for EV only

## Links

- Related ADR: [[ADR-0017: Network Rollout Strategy|ADR-0017 — Network Rollout]]
- Related ADR: [[ADR-0014: Land Ownership Model — The McDonald's Method|ADR-0014 — Land Model]]
- Site: [IND-001](../../sites/ind-001-indianapolis/)
