---
title: "IND-001 — Indianapolis I-65 Corridor"
date: 2026-05-20
site_id: "IND-001"
status: "prospecting"
node_size: "flagship"
location: "Whitestown / Lebanon, Boone County, Indiana"
phase: 1
mermaid: true
---

## Site Summary

| Field | Value |
|-------|-------|
| Site ID | IND-001 |
| Location | I-65 Exit 130–138, Boone County, Indiana |
| Target Parcel | Adjacent to Pilot Travel Center, Exit 130 (Whitestown) |
| Node Size | Flagship (15–20 acres; pre-wired for Mega Hub expansion) |
| Status | Prospecting — Scout Agent survey pending |
| ADR | [ADR-0021](../../adr/0021-first-site-ind-001/) |

## Why This Location

**Geographic crossroads:** I-65 is the primary freight artery connecting Chicago → Indianapolis → Louisville → Nashville → Birmingham. Indianapolis sits at the center of I-65, I-70, I-74, and I-69 — trucks going anywhere in the eastern US pass through here.

**Eli Lilly LEAP District:** Lilly's $9B+ pharmaceutical manufacturing campus under construction in Lebanon/Whitestown (LEAP = Lebanon Employment Advancement Park). Expected 10,000+ direct jobs plus hundreds of supply-chain trucks daily by 2026–2028. I-65 Exit 133–138 directly serves this district. A Bask Node here is the natural refueling point for all LEAP-bound freight.

**Data center corridor:** Microsoft, Amazon, and Salesforce have all made significant data center investments in central Indiana in 2023–2025. Low energy costs, central US fiber routes, and available land make Boone County a tier-1 data center destination.

**Solar viability:** NREL PVWatts shows 4.8 peak sun hours/day (lat 40°N, 20° panel tilt) — adequate for off-grid design with moderate battery sizing.

**Regulatory:** Indiana IURC unlikely to regulate off-grid private EV chargers. Boone County is business-friendly; conditional use permits for commercial/industrial energy storage are routinely approved.

## Phase 1 Configuration

```mermaid
graph LR
    SOLAR["Solar Array\n4 MW"] --> BESS["Battery Storage\n114 MWh LFP"]
    BESS --> MCS["MCS Bay\n3 × 500kW"]
    BESS --> RAPID["Rapid DC Bay\n5 × 150kW"]
    BESS --> L2["Level 2 Bay\n10 × 22kW"]
    BESS --> DC["Data Center\n2 racks × 10kW"]
```

| Component | Phase 1 Spec |
|-----------|-------------|
| MCS Chargers | 3 × 500kW (MCS connector + CCS2 backward compat) |
| Rapid DC | 5 × 150kW (dual-head: CCS1 + NACS) |
| Level 2 | 10 × 22kW (J1772 + NACS) |
| Data Center | 2 proof-of-concept racks (10kW each) |
| Battery | 114 MWh nameplate LFP (5-day autonomy) |
| Solar | 4 MW (NREL PSH 4.8, 5-day recharge) |
| Land | 15 acres (purchased by Bask IND-001 Land LLC) |

## Power Calculations

```
Daily energy demand:
  MCS (35%):  1,500 kW × 24h × 0.35 = 12,600 kWh
  Rapid (25%):  750 kW × 24h × 0.25 =  4,500 kWh
  L2 (15%):     220 kW × 24h × 0.15 =    792 kWh
  DC (85%):      20 kW × 24h × 0.85 =    408 kWh
  Total:                               18,300 kWh/day

Battery (5-day, 80% DoD): 18,300 × 5 / 0.80 = 114,375 kWh ≈ 114 MWh

Solar (PSH 4.8, 5-day recharge, 96% eff):
  114,375 × 0.80 / (4.8 × 5 × 0.96) = 3,983 kWp ≈ 4 MW
```

## Financial Summary — Phase 1

| Metric | Value |
|--------|-------|
| Land cost (est.) | $12M (15 acres × $800K/acre avg, Exit 130 Whitestown) |
| Phase 1 CapEx | ~$40M (equipment + civil + solar + battery) |
| Pre-sale target (Phase 1) | $1.85M stall sales + Charge Token sales |
| Land option deposit | $100K (triggers Phase 1 design) |
| Funding milestone to close land | 5 stalls sold (~$1.35M) |
| Construction start milestone | 10 stalls sold (~$2.7M) |
| Annual gross revenue (Phase 1) | ~$2.8M (projected, 35% utilization) |
| Annual net to unit holders (30%) | ~$840K distributed across Phase 1 stalls |

## Lilly LEAP Commercial Opportunities

1. **Fleet charging agreements:** Approach Lilly logistics coordinators for preferred rate agreements for supply-chain truck fleets serving LEAP. Lock in utilization before opening.
2. **Data center hosting:** LEAP R&D computing needs; Lilly cloud partners may need edge compute proximity.
3. **Corporate naming rights:** "Bask at LEAP" or "Bask Lilly Logistics Hub" — sponsorship value for Lilly's sustainability reporting.
4. **Employee charging:** 10,000 LEAP workers will drive EVs; Level 2 overnight parking serves shift workers.

## Expansion Phases

| Phase | Trigger | Scale-Up |
|-------|---------|---------|
| 2 | Phase 1 at 80% avg utilization for 90 days | Expand to 10 MCS + 10 Rapid + 20 L2 + 10 DC racks |
| 3 | Phase 2 operational + 6 months | C-store, driver showers, food vendor, truck parking |
| 4 | Traffic proven + 12 months | 50-room micro-hotel / extended stay for LEAP workers |
| 5 | Year 3 | AI colocation pods (Bask AI Services LLC) |

## Next Actions

- [ ] Scout Agent: Pull NREL irradiance data for lat 40.05°N, long 86.35°W
- [ ] Scout Agent: Query Boone County GIS for parcel boundaries at Exit 130 and 138
- [ ] Scout Agent: Confirm C-3 / I-1 zoning at target parcels
- [ ] Real estate broker: Identify parcel owner at Exit 130 adjacent to Pilot
- [ ] Outside counsel (Indiana): IURC off-grid charger opinion letter
- [ ] Lilly LEAP: Initial outreach to sustainability / logistics team
- [ ] Bask Capital: IND-001 pre-sale campaign design (Hormozi funnel)
