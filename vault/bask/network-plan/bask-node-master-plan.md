---
aliases:
- Bask Node Master Plan
date: '2026-05-20'
description: Micro, Standard, Flagship, and Mega Hub node specifications — equipment,
  land, power, and phased mixed-use build-out.
tags:
- bask
- network-plan
title: Bask Node Master Plan
---


## Four Node Sizes

Every Bask Node begins with a designated size that determines land acquisition target and Phase 1 build scope. The node size is set by the Scout Agent based on parcel availability, projected truck volume, and pre-sale demand signals.

| Node | Acres | MCS Stalls | Rapid DC | Level 2 | DC Racks | Phase 1 CapEx | Y1 Revenue Target |
|------|-------|-----------|---------|---------|----------|--------------|------------------|
| Micro | 2–5 | 3 | 5 | 10 | 2 | $4M | $800K |
| Standard | 5–10 | 10 | 10 | 20 | 10 | $12M | $4M |
| Flagship | 15–25 | 20 | 20 | 40 | 20 | $28M | $12M |
| Mega Hub | 50+ | 50 | 50 | 100 | 100 | $90M | $40M+ |

**Land purchased at one size up from Phase 1 configuration** — a Micro site's land parcel is sized for Standard; a Standard site's parcel is sized for Flagship. This prevents expansion from being blocked by adjacent development.

## Phased Mixed-Use Build-Out

Each node expands through five phases as revenue proves demand. All civil infrastructure (conduit, utility routing, data fiber) is installed Phase 1 — retrofit of electrical and mechanical systems is then minimal.

```mermaid
graph LR
    P1["Phase 1\nEV Charging Hub\n(opens Day 1)"]
    P2["Phase 2\nData Center Pods\n(when EV revenue proven)"]
    P3["Phase 3\nDriver Amenities\n(C-store, lounge, showers)"]
    P4["Phase 4\nBask Resort\n(10–50 rooms)"]
    P5["Phase 5\nAI Colocation\n(Bask AI Services infra)"]

    P1 --> P2 --> P3 --> P4 --> P5
```

### Phase 1 — EV Charging Hub

**Trigger:** 5 pre-sale units sold at the site → land purchased → build begins.

What opens:
- MCS chargers (primary revenue driver): 350kW–1,500kW per stall
- Rapid DC chargers: 50–350kW, passenger EV focus
- Level 2 chargers: 7–22kW, overnight parking and truck cab power
- Battery storage: Sized for 5-day autonomy without solar input
- Solar array: Sized to recharge battery daily at average sun hours
- BESS control room: Protected enclosure with SCADA interface
- Electrical room: MV transformers, disconnect switches, metering
- Covered canopy: Weather protection for drivers during charging

**Pre-wired for future phases:** All underground conduit runs stub out to Phase 2 data center footprint and Phase 3 amenity building pad. Running 4" conduit underground during Phase 1 civil costs ~$50K — saves $400K in Phase 2 trenching.

### Phase 2 — Data Center Pods

**Trigger:** EV charging revenue confirmed for 6+ consecutive months; 3+ data center rack units pre-sold.

What adds:
- Prefabricated data center pods: 5–20 racks per pod (Edge MDC units from vendors like Eaton or Vertiv)
- Generator backup: Tier 3 uptime (99.98%); BESS primary + diesel genset backup
- HVAC: Precision cooling for rack density; waste heat recaptured for building HVAC
- Fiber interconnect: Dark fiber to nearest carrier hotel; minimum 10Gbps, target 100Gbps
- Remote hands station: Camera + KVM access for remote troubleshooting

**Why at a charging site:** The battery and solar infrastructure is already built. Data center power draw is constant and predictable — ideal for BESS/solar system sizing. Fleet charging is intermittent. The combined load profile is smoother than either alone, maximizing BESS utilization.

### Phase 3 — Driver Amenities

**Trigger:** 12+ months of positive EV revenue; local market demand signals (truck driver survey, Pilot/Flying J traffic count).

What adds:
- C-store: 3,000–5,000 sq ft; branded Bask convenience store or franchise (7-Eleven, Casey's)
- Driver lounge: TV, seating, phone charging, WiFi (40 Mbps minimum guaranteed)
- Showers and restrooms: 8–16 shower rooms for CDL drivers (premium amenity — major truck stop differentiator)
- Food service: Fast food franchise or Bask-branded café (Bask Brew)
- Maintenance bay: Minor truck maintenance (tire inflation, fluid check, wiper replacement)
- Scales: Certified truck weigh scale (revenue from scale fees + attracts traffic)

**Revenue addition per Phase 3 node:**
- C-store: $1.2M–$2.5M/year (industry average for well-trafficked highway C-stores)
- Food: $400K–$800K/year
- Showers: $100K–$200K/year
- Scale fees: $40K–$80K/year

### Phase 4 — Bask Resort

**Trigger:** Flagship and Mega Hub only; 24+ months of Phase 1–3 revenue; hotel demand analysis confirms >65% avg occupancy.

What adds (Bask Resorts LLC entity):
- Hotel structure: 10–50 rooms (modular construction — Bask partners with modular hotel manufacturers)
- Target guest: CDL truck drivers (mandatory 10-hour rest breaks), LEAP district workers, highway travelers
- Room rate: $90–$140/night (below Marriott, above budget motels — capture the "tired + need a charger" guest)
- Pool, fitness center, conference room (for fleet operator meetings)

**Why resorts at charging sites:**
- Truck drivers on mandatory rest stops need somewhere to sleep within walking distance of their charging rig
- Current market: Most truck stops have no connected hotel. Days Inn next door charges $130/night but offers nothing for EV truck drivers.
- Bask Resort: $110/night, 100 feet from your charging stall, includes breakfast, 100% Bask-branded experience

**Revenue addition per Phase 4 node (Flagship, 20 rooms):**
- Room revenue: $110/night × 20 rooms × 65% occupancy × 365 = $521K/year
- Bask Resorts LLC: Pays ground lease to Bask [SiteID] Land LLC → doubles land income on hotel footprint

### Phase 5 — AI Colocation

**Trigger:** Mega Hub only; dedicated power allocation for Bask AI Services LLC infrastructure; separate colocation agreement.

What adds:
- Bask AI Services GPU pods: 8–64 GPU nodes per location (for agent compute)
- Sovereign AI infrastructure: Bask runs its own AI fleet on its own power, on its own land — zero cloud dependency
- Third-party colocation: Lease rack space to AI companies that want low-latency access to EV charging data
- **Strategic value:** Every Bask Node becomes a training data source (with anonymization) for charging behavior models — proprietary dataset that grows in value over time

## IND-001 Phased Build-Out

IND-001 (Flagship designation) phases:

| Phase | Year | Config | Est. Revenue |
|-------|------|--------|-------------|
| 1 | 2026 | 3 MCS + 5 Rapid + 10 L2 + 2 DC racks | $1.2M |
| 2 | 2027 | +5 DC pods (20 racks) | +$800K |
| 3 | 2028 | +C-store + Driver lounge + Showers | +$2.5M |
| 4 | 2029 | +Bask Resort (20 rooms) | +$500K |
| Full Flagship | 2030 | 20 MCS + 20 Rapid + 40 L2 + 20 DC racks | $12M+ |

**LEAP District synergy:** Phase 3 driver lounge doubles as a conference space for Lilly logistics partners. Bask sells annual fleet charging contracts to Lilly's CDL operators — guaranteed revenue committed before construction.

## Universal Design Standards

All nodes are built to identical structural and electrical specifications regardless of size, so equipment and operations teams are interchangeable:

| Standard | Specification |
|----------|--------------|
| Electrical | 12.47kV MV service entrance; 480V/277V distribution |
| Conduit | 4" HDPE underground; all runs labeled in SCADA database |
| Battery enclosure | ISO 20-foot container standard; stackable; UL 9540A |
| Solar mounting | Ballasted carport or ground mount; wind zone 3 minimum |
| Networking | Fiber backbone; redundant 4G/5G cellular failover |
| OCPP | OCPP 2.0.1 for all charger management |
| Signage | MUTCD-compliant highway signage; Bask brand standards |

**One playbook:** The operations team at any Bask Node can support any other node because every node is physically identical at the infrastructure level. This is the same standardization principle as McDonald's kitchen equipment — any trained crew can run any location.
