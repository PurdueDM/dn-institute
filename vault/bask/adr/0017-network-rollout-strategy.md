---
aliases:
- 'ADR-0017: Network Rollout Strategy'
- ADR-0017
date: '2026-05-20'
deciders:
- Boutwell Family Trust
- Bask Capital LLC
status: accepted
tags:
- network
- rollout
- 2000-sites
- corridors
- global
- bask
- adr
title: 'ADR-0017: Network Rollout Strategy'
---


## Context and Problem Statement

The Bask network derives value from density — the more sites, the more useful Flex Points become (more places to redeem), and the stronger the moat against competitors. The rollout strategy must balance speed (2,000 US sites in Year 1) against capital constraints (land must be bought before building).

## Decision Outcome

**Land-option-first at scale; build sequentially starting from highest-traffic corridors.**

### Year 1 — 2,000 US Sites

Goal: Option-to-purchase signed on 2,000 parcels. 500 sites operational. 1,000 sold.

**Priority corridors (by truck freight volume):**

| Rank | Corridor | Sites | Rationale |
|------|----------|-------|-----------|
| 1 | I-65: Chicago → Indianapolis → Nashville → Birmingham | 200 | First site IND-001; Lilly LEAP; dense freight |
| 2 | I-10: Los Angeles → Phoenix → San Antonio → Houston → Jacksonville | 300 | Longest corridor; highest truck density |
| 3 | I-40: Barstow → Albuquerque → OKC → Memphis → Raleigh | 250 | Transcontinental freight backbone |
| 4 | I-80: San Francisco → Salt Lake City → Omaha → Chicago | 200 | Northern transcontinental |
| 5 | I-90: Seattle → Billings → Minneapolis → Chicago → Boston | 200 | Northern tier |
| 6 | I-35: Laredo → San Antonio → Dallas → OKC → Kansas City | 150 | NAFTA corridor |
| 7 | Top 50 metro urban rapid charging | 700 | Passenger EV density |

**Scout Agent runs 30-day automated sweep** of all US highway exits within 1 mile of existing truck stops. Output: ranked list of 2,000 parcels by composite score (traffic, solar, zoning, land cost, anchor proximity).

### Year 2 — 4,000 Global Sites

| Region | Sites | Notes |
|--------|-------|-------|
| US expansion | +1,000 | Deepen existing corridors |
| Canada | 300 | Same EVM, similar regulations; province-by-province PUC |
| Mexico | 200 | JV structure (Boutwell holds IP + ops; Mexican partner holds land per USMCA) |
| UK | 150 | CCS2/Type 2 standard; FCA crypto framework |
| EU (Germany, France, NL, Spain) | 250 | MiCA utility token whitepaper; CCS2 standard |
| UAE/Dubai | 100 | VARA license; MENA hub; 0% corporate tax in DIFC |
| Australia | 100 | NEM off-grid exemptions favorable; strong solar irradiance |
| Singapore | 50 | MAS DPT exemption; Asia-Pacific token distribution hub |

### Capital Strategy

- Land options funded by: Bask Charge Token pre-sales + Bask Capital LLC Reg D fundraise
- Site construction funded by: Power Share stall pre-sales + construction debt (60% LTV)
- No single lender exposure >5 sites — distributed financing protects against lender pullout
- Target construction lenders: CDFI funds (clean energy mandate), state green banks, private credit

## Links

- Related ADR: [[ADR-0014: Land Ownership Model — The McDonald's Method|ADR-0014 — Land Model]]
- Related ADR: [[ADR-0019: Global Token Offering Structure|ADR-0019 — Global Offering]]
- Related: [Network Plan](../../network-plan/)
