---
aliases:
- FERC Jurisdiction and Off-Grid Operations
date: '2026-05-20'
tags:
- bask
- regulatory
title: FERC Jurisdiction and Off-Grid Operations
---


## Short Answer

**Fully off-grid Bask Nodes have zero FERC jurisdiction.** No wholesale sales, no interstate transmission, no hydro assets. The Federal Power Act simply does not reach a solar-battery-to-charger system that sells retail power to EV drivers on private land.

## FERC Jurisdiction Triggers

FERC jurisdiction under the Federal Power Act (16 U.S.C. § 791a et seq.) requires one of:

| Trigger | Bask Status |
|---------|------------|
| Wholesale sale of electricity in interstate commerce (FPA § 201) | Not triggered — Bask sells retail to end users, not wholesale to utilities |
| Transmission in interstate commerce (FPA § 201) | Not triggered — no transmission assets |
| Hydroelectric project (FPA § 23) | Not triggered — no hydro |
| Market-based rate authority (Order 888) | Not triggered — no wholesale market participation |

## The "Grid-Optional" Question

Some Bask sites may connect to the grid for emergency backup (no export).

**Rule:** Grid connection that only RECEIVES power (draw only, no export, no wholesale sales) does not trigger FERC jurisdiction. The site must be configured at the inverter level to prevent export at all times.

**Do not:** connect to the grid under a net metering or energy export agreement. This creates a wholesale sale and triggers FERC jurisdiction.

## State PUC Survey

| State | EV Charging Regulation | Key Law/Ruling |
|-------|----------------------|----------------|
| Indiana | Likely unregulated (off-grid, private land) | IC 8-1-2-1 definition of "public utility" does not appear to cover private off-grid chargers |
| Texas | Fully exempt (off-grid = outside ERCOT) | ERCOT has no jurisdiction over off-grid systems |
| California | Explicitly exempted for most EV charging | AB 2663 (2022) |
| Florida | Not regulated | FL PSC has not asserted jurisdiction over EV charging |
| Arizona | Not regulated | ACC does not regulate EV charging |
| Illinois | Monitor — ICC may assert jurisdiction | Confirm with counsel before Chicago-area sites |
| New York | Evolving — PSC proceeding underway | Confirm with counsel |

## Required Permits (All Sites)

| Permit | Issuing Authority | Notes |
|--------|------------------|-------|
| Building permit | County/city | Electrical, civil, structural |
| NFPA 855 compliance | Local Authority Having Jurisdiction (AHJ) | Required for all BESS >50 kWh |
| UL 9540A listing | Equipment manufacturer | Required; request certificates from BESS vendor |
| Conditional use permit | County zoning board | Energy storage + commercial EV charging |
| Environmental review | State DEP / EPA | Required if wetlands, floodplain, or listed species within 300 ft |
| Fire suppression system | Local fire marshal | Required for BESS above certain threshold (varies by AHJ) |
| MCS equipment certification | UL / CSA | All commercial chargers must be UL-listed |
| Grading / stormwater permit | County engineer | Impervious surface management |

## IND-001 Indiana-Specific Notes

- IURC (Indiana Utility Regulatory Commission) regulates entities that use public rights-of-way or serve the public indiscriminately as a public utility (IC 8-1-2-1)
- A private off-grid EV charger on private land in Boone County does not use public ROW and does not serve the public indiscriminately (it is a commercial service with pricing and access controls)
- Conclusion: IND-001 is NOT subject to IURC regulation
- **Action required:** Indiana outside counsel opinion confirming this analysis before construction begins

## Key Takeaway for Investors and Marketing

Bask's off-grid design is not just about energy independence — it is also a **regulatory arbitrage**. Grid-connected charging operators spend 3–5 years on FERC interconnection studies and ISO/RTO approval processes. Bask skips all of that, accelerating time-to-revenue by 2–4 years per site.
