---
title: "ADR-0021: First Site Selection — IND-001 Indianapolis"
date: 2026-05-20
status: "accepted"
deciders: ["Boutwell Family Trust", "Bask Energy LLC"]
consulted: ["Scout Agent (automated analysis)", "Real estate broker (pending)"]
informed: ["Bask Capital LLC", "Bask Data Centers LLC"]
tags: ["site", "indianapolis", "i-65", "ind-001", "first-site", "lilly-leap"]
mermaid: false
---

## Context and Problem Statement

The first Bask Node must demonstrate the full model: off-grid charging, land ownership by Boutwell Holdings, pre-sale funding, and mixed-use potential. It should be in a high-visibility, high-traffic location that validates the thesis for investors and generates strong early pre-sale demand.

## Decision Outcome

**IND-001: I-65 Corridor, Whitestown/Lebanon, Indiana (Boone County) — adjacent to existing truck stop at Exit 130–138.**

### Why Indianapolis / I-65 Corridor

| Factor | Details |
|--------|---------|
| Geographic position | Literal crossroads of America: I-65, I-70, I-74, I-69 all within 20 miles |
| Freight volume | I-65 carries ~15,000 trucks/day through Indianapolis corridor |
| Eli Lilly LEAP District | $9B pharmaceutical manufacturing campus under construction in Lebanon/Whitestown, IN. 10,000+ workers, hundreds of supply chain trucks daily. Exit 133–138 serves this district. |
| Data center growth | Microsoft, Amazon, Salesforce all expanding data center presence in central Indiana (low energy costs, fiber infrastructure, central US location) |
| Solar irradiance | PSH = 4.8 (NREL PVWatts, lat 40°N) — adequate for off-grid design |
| State regulatory environment | Indiana very business-friendly; IURC unlikely to regulate off-grid chargers |
| Land cost | $500K–$1.5M/acre (highway commercial) — lower than coastal markets |
| Existing anchor | Pilot Travel Center at I-65 Exit 130 (Whitestown) — proven truck traffic |

### Target Parcel

- **Location:** Parcel adjacent to I-65 Exit 130 or Exit 138, Boone County, Indiana
- **Size:** 15–20 acres (Flagship Node, pre-wired for Mega Hub expansion)
- **Zoning:** C-3 (Highway Commercial) or I-1 (Light Industrial) — both permit EV charging and BESS
- **Estimated land cost:** $10M–$20M for 15 acres at Exit 130 (Whitestown — higher growth premium)
- **Option deposit:** $100K to secure option; exercise at 5-unit funding milestone

### Phase 1 Configuration (IND-001)

| Component | Spec |
|-----------|------|
| MCS Chargers | 3 × 500kW |
| Rapid DC Chargers | 5 × 150kW |
| Level 2 Chargers | 10 × 22kW |
| Data Center Racks | 2 (Phase 1 proof-of-concept) |
| Battery Storage | ~79 MWh nameplate (LFP, 5-day autonomy at 35% util) |
| Solar Array | ~3.4 MW (NREL PSH 4.8, 5-day recharge) |
| Land | 15 acres (purchased by Bask IND-001 Land LLC / Boutwell Holdings) |
| Est. Phase 1 CapEx | ~$18M |
| Phase 1 Pre-Sale Target | 3 MCS stalls × $450K + 5 Rapid × $100K + 10 L2 × $20K = $1.85M + charge tokens |

### Lilly LEAP Commercial Opportunity

Proactive outreach to Lilly Endowment / LEAP district logistics coordinators for:
1. Fleet charging agreements (Lilly supply chain trucks)
2. Data center hosting (Lilly's computational needs for pharmaceutical R&D)
3. Corporate sponsorship of IND-001 naming rights ("Bask at LEAP")

### Future Phases at IND-001

| Phase | Trigger | Additions |
|-------|---------|-----------|
| 2 | Phase 1 operational + 90% utilization | Expand to 10 MCS, 10 Rapid, 20 L2, 10 DC racks |
| 3 | Phase 2 + 6 months | C-store, driver lounge, showers, food vendor |
| 4 | Phase 3 + 12 months | 50-room micro-hotel / truck driver lodging |
| 5 | Phase 4 + 12 months | Full AI colocation (Bask AI Services infrastructure) |

## Links

- Related ADR: [ADR-0016 — Mixed-Use Node](../0016-bask-node-mixed-use-plan/)
- Related ADR: [ADR-0014 — Land Model](../0014-land-ownership-model/)
- Site spec: [IND-001](../../sites/ind-001-indianapolis/)
