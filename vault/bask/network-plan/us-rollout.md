---
aliases:
- US Network Rollout — 2,000 Sites Year 1
date: '2026-05-20'
description: Six priority I-corridors, Scout Agent sweep strategy, and site activation
  sequencing for the full US network build-out.
tags:
- bask
- network-plan
title: US Network Rollout — 2,000 Sites Year 1
---


## The 2,000-Site Target

Bask's Year 1 objective is to hold purchase options on 2,000 US highway sites — controlling $10B in land for $125M in option deposits. Not all 2,000 will be built in Year 1; the option secures the location while pre-sales fund sequenced construction.

**Year 1 milestones:**
- Q1: Scout Agent sweeps all 55,000 US highway exits, scores, ranks top 5,000
- Q2: Option negotiations on top 2,000 sites by score; 500 options signed
- Q3: Pre-sales launched at top 50 sites; 1,500 total options signed
- Q4: 2,000 options signed; 100 sites under construction; first 5 sites open

## Six Priority Corridors

Sites are scored and optioned in priority order across six I-corridors chosen for truck volume, industrial growth, and EV adoption momentum.

```mermaid
graph LR
    I65["I-65 Corridor\nChicago → Nashville\n38 target sites"]
    I10["I-10 Corridor\nLA → Jacksonville\n52 target sites"]
    I40["I-40 Corridor\nBarstow → Raleigh\n44 target sites"]
    I80["I-80 Corridor\nSF → Chicago\n41 target sites"]
    I90["I-90 Corridor\nSeattle → Boston\n38 target sites"]
    I35["I-35 Corridor\nLaredo → KC\n29 target sites"]
    OTHER["Secondary corridors\n(I-70, I-75, I-95, etc.)\n1,758 target sites"]

    IND001["IND-001 ⭐\nI-65 Exit 130"]

    I65 --> IND001
```

### Corridor 1 — I-65: Chicago → Indianapolis → Louisville → Nashville → Birmingham

**Why first:** IND-001 is already in process. The Eli Lilly LEAP district north of Indianapolis is the single largest US industrial construction project in 2026. I-65 is the primary Chicago–Southeast freight artery.

| Priority Sites | Exit | Anchor | Est. Trucks/Day | Status |
|----------------|------|--------|-----------------|--------|
| IND-001 | Exit 130 (Whitestown, IN) | Pilot | 15,000 | Option negotiating |
| IND-002 | Exit 201 (Lafayette, IN) | Flying J | 12,000 | Scout complete |
| IND-003 | Exit 46 (Columbus, IN) | Love's | 10,000 | Scout complete |
| CHI-001 | Exit 312 (Mokena, IL) | Pilot | 18,000 | Scout queued |
| NSH-001 | Exit 74 (Murfreesboro, TN) | TA | 14,000 | Scout queued |
| BHM-001 | Exit 267 (Gardendale, AL) | Pilot | 11,000 | Scout queued |

**Total I-65 target:** 38 priority sites (exits with ≥ 10,000 trucks/day + Pilot/Flying J anchor within 0.5 miles).

### Corridor 2 — I-10: Los Angeles → Phoenix → San Antonio → Houston → New Orleans → Jacksonville

**Why second:** Highest combined truck volume of any US interstate. California solar advantage (6.5 PSH average — highest in the nation). Texas off-grid regulatory environment is the most favorable.

Target exits: Banning CA, Tucson AZ, El Paso TX, San Antonio TX, Houston TX (multiple), Baton Rouge LA, Mobile AL.

**Total I-10 target:** 52 priority sites.

### Corridor 3 — I-40: Barstow → Albuquerque → Oklahoma City → Memphis → Raleigh

**Why third:** Cross-continental freight route. Oklahoma City is a major logistics hub. Memphis is the #1 US freight transfer hub (FedEx, USPS, UPS main air hubs). Raleigh Research Triangle generates tech-sector fleet demand.

**Total I-40 target:** 44 priority sites.

### Corridor 4 — I-80: San Francisco → Salt Lake City → Cheyenne → Omaha → Chicago

**Why fourth:** Northern California to Midwest direct route. Wyoming's open highway exits have minimal zoning friction. Nebraska agricultural fleet demand growing with EV farm equipment.

**Total I-80 target:** 41 priority sites.

### Corridor 5 — I-90: Seattle → Billings → Minneapolis → Chicago → Cleveland → Boston

**Why fifth:** Washington State mandates EV truck adoption by 2030 — I-90 is the primary WA→ID→MT freight corridor. Minnesota clean energy incentives. Massachusetts CLCPA mandates.

**Total I-90 target:** 38 priority sites.

### Corridor 6 — I-35: Laredo → San Antonio → Austin → Dallas → Oklahoma City → Kansas City

**Why sixth:** US-Mexico trade corridor (USMCA freight). Texas has no state income tax and favorable off-grid regulations. Dallas–Fort Worth metro is the #2 US freight market by volume.

**Total I-35 target:** 29 priority sites.

## Scout Agent Sweep Process

The Scout Agent runs a 30-day automated sweep of all 55,000 US interstate exits:

```
Day 1–7:   Pull all highway exit coordinates from FHWA database
           Geocode each exit to county/state/parcel data
           Run NREL PVWatts for solar irradiance at each exit GPS

Day 8–14:  Pull FHWA freight analysis for truck volume on each corridor
           Identify Pilot/Flying J/TA/Love's anchor within 1 mile of each exit
           Run ATTOM API for adjacent parcel ownership + assessed value

Day 15–21: Score all exits 0–100 per parcel scoring matrix
           Filter: score ≥ 65 → escalate to Stage 1 pipeline
           Filter: truck volume < 8,000/day → park (may requalify later)

Day 22–28: Generate ranked shortlist of top 2,000 exits
           Assign local broker contact in each market
           Draft auto-LOI for top 200 (immediate option negotiation)

Day 29–30: Management review of top 50 sites
           IND-001 type review for each: validate score, confirm parcel identity
           Approve top 50 for immediate broker engagement
```

**Output:** A continuously updated pipeline database of all 5,000 qualifying exits, ranked by score, with live status tracking from Stage 0 (scout) through Stage 6 (operational).

## Site Activation Sequencing

Sites are not built in corridor order — they are built in funding milestone order. Sites where pre-sales hit Milestone 2 (5 units sold) first get their land purchased first.

```mermaid
graph TD
    S0["Stage 0: Scout Score ≥ 65\n(Scout Agent automated)"]
    S1["Stage 1: Option Negotiating\n(Broker + Bask Energy)"]
    S2["Stage 2: 1 unit sold\nOption deposit paid"]
    S3["Stage 3: 5 units sold\nLand purchased"]
    S4["Stage 4: 10 units sold\nPermitting begins"]
    S5["Stage 5: 15 units sold\nConstruction financing"]
    S6["Stage 6: 18 months\nSite opens"]

    S0 --> S1 --> S2 --> S3 --> S4 --> S5 --> S6
```

**Priority override:** Sites with fleet pre-commitments (trucking company signs multi-stall agreements before public sale) jump the queue. One major fleet operator pre-committing 10 MCS stalls across 5 sites triggers construction at all 5 simultaneously.

## Site Type Mix at 2,000 Sites

| Site Type | Share | Description |
|-----------|-------|-------------|
| Highway (Priority 6 corridors) | 50% | 1,000 sites: Pilot/Flying J adjacent |
| Urban/Metro | 25% | 500 sites: Industrial parks, distribution hubs, port areas |
| Industrial/Fleet Depot | 15% | 300 sites: Direct fleet agreements (Amazon, FedEx, Walmart logistics) |
| Suburban/Retail | 10% | 200 sites: Shopping center adjacencies, regional malls |

**Note:** Urban and fleet depot sites do NOT require Pilot/Flying J adjacency — they have their own proven traffic (warehouse workers, fleet vehicles). The scoring matrix adjusts weighting: anchor proximity drops from 20% to 5%; fleet commitment weight increases to 35%.

## Year 1 Financial Summary

| Item | Amount |
|------|--------|
| Option deposits (2,000 sites × $62,500 avg) | $125M |
| Land purchases (500 sites exercised × $5M avg) | $2.5B |
| Construction starts (100 sites × $15M avg) | $1.5B |
| Pre-sale revenue to fund above | $700M–$1.2B |
| Boutwell Holdings revolving credit line | $1.5B |
| Annual option maintenance fees ($52 × 2,000) | $104K |

The $125M in option deposits is the critical capital raise — funded through the global Bask Capital Reg D offering in the first 90 days.
