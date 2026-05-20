---
title: "ADR-0018: FERC Jurisdiction and Off-Grid Operations"
date: 2026-05-20
status: "accepted"
deciders: ["Bask Energy LLC", "Outside Counsel (pending confirmation)"]
consulted: ["Outside Counsel (pending)"]
informed: ["Bask Capital LLC", "All operating entities"]
tags: ["ferc", "regulatory", "off-grid", "puc", "energy", "permits"]
mermaid: false
---

## Context and Problem Statement

Bask sites are designed as fully off-grid (solar + battery → EV chargers, no grid connection). The question is whether operating off-grid EV charging eliminates FERC jurisdiction, and what other federal/state permits apply.

## Decision Outcome

**Fully off-grid operations = no FERC jurisdiction. Confirmed by statutory analysis — pending outside counsel sign-off.**

### FERC Jurisdiction Triggers (Federal Power Act)

FERC has jurisdiction over:
1. **Wholesale sales of electricity in interstate commerce** (FPA Section 201) — Bask sells to end-users at retail, not to utilities at wholesale → **No trigger**
2. **Transmission of electricity in interstate commerce** (FPA Section 201) — Off-grid sites have no transmission assets → **No trigger**
3. **Hydroelectric licensing** (FPA Section 23) — No hydro assets → **No trigger**

**Conclusion: Off-grid Bask Node has ZERO FERC jurisdiction.**

### "Grid-Optional" Sites (Emergency Backup Only)

Some sites may have a grid interconnection for emergency backup power. Rules:
- If the site ONLY receives power from the grid (no export, no wholesale sales) → still no FERC jurisdiction
- If the site exports power to the grid → wholesale sale → FERC jurisdiction triggered
- **Rule: Bask sites are configured "receive only" on any grid connection. No export. No FERC.**

### State PUC Analysis

Even without FERC involvement, states may regulate EV charging as a "sale of electricity."

| State | EV Charging Status | Applicable Law |
|-------|--------------------|----------------|
| Indiana | Not explicitly regulated | IURC (IC 8-1-2-1): off-grid charger likely not a "public utility" |
| California | Exempted for most EV charging (AB 2663, 2022) | Most favorable state |
| Texas | Off-grid = fully outside ERCOT jurisdiction | Best state for off-grid EV |
| Florida | Not regulated as utility | Favorable |
| Arizona | Not regulated as utility | Favorable |
| Illinois | Case-by-case; ICC may assert jurisdiction | Confirm before Chicago-area sites |

**Indiana (IND-001):** IC 8-1-2-1 defines "public utility" as any entity that uses public rights-of-way or serves the public indiscriminately. An off-grid private charger on private land likely does not meet this definition. Indiana outside counsel must confirm before construction.

### Required Permits (Non-FERC)

| Permit | Authority | Requirement |
|--------|-----------|-------------|
| Local building permit | County/city | Electrical, civil, structural |
| NFPA 855 compliance | Local AHJ | Battery storage >50 kWh |
| UL 9540A listing | Manufacturer cert | Battery system |
| Conditional use permit | County zoning | Energy storage, commercial use |
| Environmental review | State DEP/DNR | If wetlands, floodplain, or protected species present |
| Fire suppression design | Local fire marshal | Required for BESS above certain size |
| MCS equipment certification | UL/CSA | Required for commercial charger installation |

### Positive Consequences

- Off-grid design eliminates the most complex regulatory burden (FERC, NERC, ISO/RTO)
- No grid interconnection study required (typically 3–5 years for large grid connects)
- Fully off-grid simplifies permitting and accelerates construction timeline

### Negative Consequences / Trade-offs

- No grid backup means site is truly dependent on solar + battery — 5-day autonomy design is critical
- Off-grid design increases CapEx vs. grid-tied
- Some states (IL, NY) may still attempt to regulate off-grid chargers — monitor and engage

## Links

- Related ADR: [ADR-0005 — Battery Sizing](../0005-battery-storage-sizing/)
- Related ADR: [ADR-0010 — Solar Sizing](../0010-solar-sizing-methodology/)
- Related: [Regulatory](../../regulatory/ferc-off-grid/)
