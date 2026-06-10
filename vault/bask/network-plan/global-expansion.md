---
aliases:
- Global Expansion — 4,000 Sites Year 2
date: '2026-05-20'
description: Canada, Mexico, EU, UAE, Singapore, and Australia expansion strategy
  — entity structures, regulatory requirements, and sequencing.
tags:
- bask
- network-plan
title: Global Expansion — 4,000 Sites Year 2
---


## Year 2 Target: 4,000 Global Sites

Year 2 adds 2,000 international sites across five priority regions. The US infrastructure, playbook, and technology stack scale directly — with local adaptations for regulatory and land ownership requirements.

```mermaid
graph TD
    US["🇺🇸 US\n2,000 sites\n(Year 1)"]
    CA["🇨🇦 Canada\n400 sites"]
    MX["🇲🇽 Mexico\n300 sites (JV)"]
    EU["🇪🇺 EU (UK + Germany)\n500 sites"]
    UAE["🇦🇪 UAE + MENA\n200 sites"]
    AU["🇦🇺 Australia\n200 sites"]
    SG["🇸🇬 Singapore (hub)\nToken issuance only"]
    TOTAL["4,000 Global\nYear 2 Target"]

    US --> TOTAL
    CA --> TOTAL
    MX --> TOTAL
    EU --> TOTAL
    UAE --> TOTAL
    AU --> TOTAL
    SG --> TOTAL
```

## Canada — 400 Sites

### Why Canada First International

- CUSMA (USMCA successor) allows seamless cross-border operations
- Canadian EV mandate: all new passenger cars electric by 2035 (ZEV mandate)
- CCS2 charging standard — same contracts as US equipment
- US Scout Agent data pipes extend directly (NREL has Canadian irradiance data; Google Maps identical)
- No land ownership restrictions for foreign corporations

### Entity Structure

```
Boutwell Holdings LLC (Wyoming)
└── Bask Canada Holdings Inc. (Alberta or Ontario — no US ownership restrictions)
    └── Bask [SiteID] Land Corp. (Alberta — one corp per site)
        └── Ground lease to Bask Energy Canada Inc.
```

**Alberta vs. Ontario:**  
Alberta: No provincial income tax, lowest corporate tax in Canada (8% provincial), oil-industry culture means commercial land permitting is fast, solar irradiance in southern Alberta rivals Texas.  
Ontario: Largest EV market (Toronto + Hamilton corridor), highest truck volumes on Trans-Canada highway.

**Priority corridors:**
- Trans-Canada Highway 401: Windsor → Toronto → Montreal
- Trans-Canada Highway 1: Calgary → Banff → Vancouver
- Highway 400: Toronto → Barrie → Sudbury

### Regulatory Notes

- Federal: Canada Energy Regulator (CER) — same FERC equivalent; off-grid EV charging exempt
- Ontario: OEB (Ontario Energy Board) — off-grid exempt, confirms with outside counsel
- Alberta: AUC (Alberta Utilities Commission) — most favorable jurisdiction; off-grid fully exempt
- Tokens: CIRO (Canadian Investment Regulatory Organization) — comparable to SEC Reg D; "startup exemption" for accredited investors

## Mexico — 300 Sites (Joint Venture Structure)

### Why a JV Is Required

Mexican law (Constitution Article 27 and Ley de Inversión Extranjera) restricts foreign ownership of land in border zones (within 100km of borders and 50km of coastline). Most of Mexico's best highway exits near the US border require a local trust structure.

### Structure

```
Boutwell Holdings LLC (Wyoming)
└── 49% interest in Bask Mexico S.A. de C.V. (Mexican corporation)
    └── 51% owned by Mexican land partner (qualified local partner)
        └── Fideicomiso (Mexican trust) holds land — bank as trustee
            └── Ground lease to Bask Energy Mexico S.A. de C.V.
```

**Fideicomiso:** A Mexican bank trust that holds real property on behalf of foreign investors. Foreign individuals/corporations can be the beneficial owners; a Mexican bank (BBVA Mexico, Banorte) acts as trustee. Cost: ~$1,000–$2,000/year per trust.

**Mexican partner criteria:**
- Must hold 51% of Bask Mexico S.A. de C.V.
- Boutwell Holdings provides all capital and operational expertise
- Partner contributes land relationships and regulatory navigation
- Profit sharing: 49% of distributions to Boutwell; 51% retained in Bask Mexico for operations and partner share
- Bask AI Services LLC bills Bask Mexico at market rate (transfer pricing under Mexican tax law)

### Priority Corridors

- Autopista Mexico–Monterrey (MEX-57D): Mexico City → Querétaro → Monterrey
- Autopista Monterrey–Nuevo Laredo (MEX-85D): USMCA freight corridor
- Autopista Guadalajara–Manzanillo: Pacific port access

### Regulatory Notes

- CRE (Comisión Reguladora de Energía): Off-grid EV charging — classified as private end-user, not public utility. CRE jurisdiction requires grid interconnection and wholesale sales.
- CFE (Comisión Federal de Electricidad): Self-supply mode (autoabasto) allows large off-grid solar + storage; permits required for >500kW installations.

## European Union — 500 Sites (UK + Germany + Netherlands + France)

### Charging Standard

EU uses **CCS2 / Type 2** (IEC 62196). Bask's MCS tier in Europe requires CCS2 adapters; core charging hardware is the same. MCS (Megawatt Charging System) is a global CharIN standard — CCS2 compatible.

### Entity Structure

```
Bask Power Tokens International Ltd (Cayman Islands)
└── Bask Europe Holdings BV (Netherlands — EU holding company)
    ├── Bask Energy UK Ltd (England & Wales)
    ├── Bask Energy Germany GmbH (Hamburg)
    └── Bask Energy France SAS (Paris — later phase)
```

**Why Netherlands as EU holding:**
- Participation exemption: dividends from EU subsidiaries flow tax-free to Bask Europe BV
- Extensive treaty network with US (prevents double taxation on Cayman-to-Wyoming distributions)
- ASSC (Dutch financial regulator) — MiCA implementation is straightforward

### Regulatory Notes

**MiCA (Markets in Crypto-Assets Regulation):**
- In force: December 2024
- Utility tokens (Bask Charge Token): Category 3 — whitepaper required, filed with one EU member state NCA
- White paper filed with: Lithuania (FSPA) or Malta (MFSA) — both have established crypto-asset frameworks
- Revenue-share tokens (Power Share): likely classified as financial instrument → MiFID II → use Reg S structure, sell only to non-EU persons from Cayman SPV

**UK (post-Brexit):**
- FCA (Financial Conduct Authority): Crypto asset promotions rules apply; utility tokens with FCA-registered promoter
- UK regulatory sandbox (FCA): Apply for sandbox designation for novel RWA structures
- UK Charged: EV charging infrastructure grant scheme (OZEV) — may apply to Bask's UK charger deployment

**Zoning:**
- EU: Planning Permission Permit (varies by country) — Germany has Federal Immission Control Act (BImSchG) for energy installations >150kW; Netherlands: Wet milieubeheer
- Priority: Germany (Autobahn HGV traffic matches I-65 volumes); UK (M6 motorway truck volume)

### Priority Sites

| Country | Corridor | Anchor |
|---------|----------|--------|
| Germany | A3: Frankfurt → Cologne → Düsseldorf | TANK & Rast |
| Germany | A8: Munich → Stuttgart → Karlsruhe | SHELL/ARAL |
| UK | M6: London → Birmingham → Manchester | Roadchef/Moto |
| Netherlands | A15: Rotterdam Port → Nijmegen | Argos |

## UAE + MENA — 200 Sites

### Why UAE First in MENA

- Dubai VARA (Virtual Asset Regulatory Authority): Most crypto-friendly jurisdiction globally
- UAE Vision 2030: 50% EV fleet target by 2050; government actively funding EV infrastructure
- Zero federal corporate tax (since June 2023, 9% on profits >375K AED, exemptions for free zones)
- DIFC (Dubai International Financial Centre): English-law jurisdiction, independent courts

### Entity Structure

```
Bask Power Tokens International Ltd (Cayman Islands)
└── Bask MENA Holdings (DIFC — Dubai)
    ├── Bask Energy UAE LLC (Abu Dhabi — operates chargers)
    └── Bask Capital ME Ltd (DIFC — token operations, licensed by VARA)
```

### Regulatory Notes

**VARA License:**
- Virtual Asset Service Provider (VASP) license: ~$40K, 3–6 months
- Required for: token issuance, trading platform, custody
- Bask Marketplace qualifies as "virtual asset exchange" under VARA framework

**DEWA (Dubai Electricity & Water Authority):**
- Manages Dubai's EV charging network (Green Charger initiative)
- Opportunity: Bask partners with DEWA for Bask-branded chargers on DEWA network, while Boutwell retains off-grid units on owned land
- Abu Dhabi: EWEC (Emirates Water and Electricity Company) — separate from DEWA; similar partnership opportunity

**Saudi Arabia:**
- Vision 2030 includes NEOM (new city) and Red Sea tourism megaprojects
- REDF (Real Estate Development Fund) offering co-investment in highway commercial land
- Aramco fleet electrification: 50,000 vehicle fleet being converted — Bask fleet agreements opportunity
- Entry: Year 3 target after UAE established

## Australia — 200 Sites

### Why Australia

- NEM (National Electricity Market) off-grid exemptions are the most favorable of any OECD country
- Australia is the world's #3 solar resource nation (after Yemen and UAE)
- Queensland, Western Australia, South Australia: 6–7 PSH average — best in the network
- EV adoption accelerating: Australian Government 2030 EV target, fringe benefits tax exemption for EVs

### Entity Structure

```
Boutwell Holdings LLC (Wyoming)
└── Bask Australia Pty Ltd (ACN registered, Victoria or Queensland)
    └── Ground lease to Bask Energy Australia Pty Ltd
```

**Foreign investment:** FIRB (Foreign Investment Review Board) review required for land purchases >$275M by foreign persons. Individual sites (<$275M threshold) do not trigger review. Confirm with Australian solicitor.

### Priority Sites

- Pacific Highway (A1): Sydney → Brisbane (1,000km, Australia's busiest truck route)
- Hume Highway (M31): Sydney → Melbourne (878km freight corridor)
- Bruce Highway (A1): Brisbane → Cairns (1,700km Queensland corridor)

### Regulatory Notes

- AEMC (Australian Energy Market Commission): Off-grid EV charging exempt from NER (National Electricity Rules)
- ARENA (Australian Renewable Energy Agency): Grants for off-grid charging deployments >250kW
- Solar incentives: Small Technology Certificates (STCs) for solar installations; Large-scale Generation Certificates (LGCs) for solar arrays >100kW — additional revenue stream

## Singapore — Token Hub

Singapore is not a charging site target (dense urban, no highway exits). Its role is as the Asia-Pacific token issuance and distribution hub.

**Bask Asia-Pacific Pte. Ltd. (Singapore private limited company):**
- Issues tokens to Asian investors under MAS DPT (Digital Payment Token) exemption
- Serves as treasury management for Asia-Pacific pre-sale proceeds
- Manages Japan, South Korea, and Philippines token distribution (Year 3 targets)

## Global Rollout Sequence

| Quarter | Regions Live |
|---------|-------------|
| Y1 Q1 | US (Scout Agent sweep, option negotiations begin) |
| Y1 Q4 | US (first sites open) + Canada (entity formation, Scout sweep) |
| Y2 Q1 | Canada (options begin) + Mexico JV (partner identified) |
| Y2 Q2 | EU entity formation + MiCA whitepaper filed |
| Y2 Q3 | UAE (VARA license applied) + Australia (Scout sweep) |
| Y2 Q4 | All 5 international regions have active option pipelines |
| Y3 Q1 | Saudi Arabia + Japan feasibility analysis |

## Global Token Offering Timeline

| Jurisdiction | Product | Regulator | Timeline |
|-------------|---------|-----------|---------|
| US | Power Share (Reg D 506c) | SEC | Day 1 |
| Non-US (Cayman) | Power Share (Reg S) | None (offshore) | Day 1 |
| EU | Charge Token (MiCA utility) | Lithuania FSPA | Month 3 |
| Singapore | Charge Token (DPT exempt) | MAS | Month 6 |
| UAE | Charge Token + Marketplace | VARA | Month 9 |
| Canada | Power Share (Startup Exempt) | CIRO | Month 6 |
| UK | Charge Token (FCA sandbox) | FCA | Month 12 |
