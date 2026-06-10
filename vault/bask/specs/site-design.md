---
aliases:
- Site Design Specification
date: '2026-05-20'
description: Equipment specifications, land layout, electrical architecture, and node
  size reference tables for all four Bask Node configurations.
tags:
- bask
- specs
title: Site Design Specification
---


## Electrical Architecture

Every Bask Node is fully off-grid by design, with an optional grid tie for emergency backup. The power flow from solar → battery → charger is identical regardless of node size — only the quantities scale.

```mermaid
graph LR
    SOL["Solar Array\n(Carport or Ground Mount)"]
    INV["String Inverters\n(DC → AC)"]
    BESS["Battery Energy Storage\n(LFP, 80% DoD)"]
    MV["MV Switchgear\n(12.47kV)"]
    TX["Step-Down Transformer\n(12.47kV → 480V)"]
    MCS["MCS Chargers\n(350–1,500kW each)"]
    RDC["Rapid DC Chargers\n(50–350kW each)"]
    L2["Level 2 Chargers\n(7–22kW each)"]
    DC["Data Center\n(constant load)"]
    GRID["Grid Tie\n(emergency backup only)"]

    SOL --> INV --> BESS
    BESS --> MV --> TX
    TX --> MCS & RDC & L2 & DC
    GRID -.->|Emergency only| MV
```

**Key principle:** Solar recharges the battery during daylight. Battery powers all loads 24/7. Grid tie is a passive backup — never the primary source. No grid purchases under normal operations.

## Equipment Specifications by Node Size

### MCS Chargers (Tier 1)

| Parameter | Specification |
|-----------|--------------|
| Standard | MCS (CharIN) / CCS2 (EU) |
| Power output | 350kW–1,500kW per unit (configurable) |
| Input voltage | 480VAC 3-phase |
| Target vehicle | Semi-trucks (Class 6–8), heavy equipment, fleet vehicles |
| Cable management | Automatic cable management system (ACM) — handles 200A+ cables |
| Vendor options | ABB Terra HP, BTC Power GEN3 MCS, Siemens SiCharge |
| Lead time | 60–90 weeks from PO |
| Unit cost | ~$600,000 installed (charger + electrical + civil allocation) |
| Warranty | 5 years parts, 2 years labor (OEM service contract recommended) |

### Rapid DC Chargers (Tier 2)

| Parameter | Specification |
|-----------|--------------|
| Standard | CCS1 (US) / CHAdeMO / NACS (Tesla) — multi-standard |
| Power output | 50kW–350kW per unit |
| Input voltage | 480VAC 3-phase |
| Target vehicle | Passenger EVs, light trucks, Class 3–5 commercial |
| Simultaneous outputs | 2 vehicles per charger unit (split power) |
| Vendor options | ABB Terra 360, Tritium RT175, Wallbox Supernova |
| Lead time | 20–30 weeks |
| Unit cost | ~$80,000 installed |
| Warranty | 3 years parts, 1 year labor |

### Level 2 Chargers (Tier 3)

| Parameter | Specification |
|-----------|--------------|
| Standard | J1772 / NACS |
| Power output | 7.2kW, 11kW, or 22kW per port |
| Input voltage | 208VAC or 240VAC single/three-phase |
| Target vehicle | Passenger EVs (overnight), truck cab APU power |
| Ports per unit | 2–4 ports per pedestal |
| Vendor options | ChargePoint CT4000, Blink IQ 200, Eaton Green Motion |
| Lead time | 8–12 weeks |
| Unit cost | ~$15,000 installed (including trenching + pedestal) |
| Warranty | 3 years parts |

### Battery Energy Storage System (BESS)

| Parameter | Specification |
|-----------|--------------|
| Chemistry | LFP (Lithium Iron Phosphate) — preferred for thermal safety |
| Depth of discharge | 80% usable (prevents degradation below 10% SoC) |
| Cycle life | 6,000+ cycles at 80% DoD (>15 years) |
| Enclosure | ISO-standard 20-foot container modules; stackable |
| BMS | Battery Management System per IEC 62619 |
| Safety standards | UL 9540A (required for systems >50kWh in most jurisdictions) |
| Fire suppression | NFPA 855-compliant aerosol or clean agent system |
| Operating temp | -20°C to 55°C |
| Vendor options | CATL, BYD, Fluence, Powin |
| Cost | $280/kWh nameplate (installed) |
| Warranty | 10 years, 80% capacity retention |

### Solar Array

| Parameter | Specification |
|-----------|--------------|
| Module type | Monocrystalline PERC or TOPCon, >21% efficiency |
| Mounting | Carport (dual-use: shades vehicles + generates power) or ground mount |
| Inverter | String inverters (SolarEdge, Enphase) with module-level monitoring |
| Racking | Aluminum ballasted frame; engineered for local wind/snow loads |
| Module vendor | First Solar Series 7, Qcells Q.PEAK, Canadian Solar |
| Inverter cost | $0.10–0.15/W |
| Module cost | $0.25–0.35/W |
| Installed cost | $0.90/Wp (fully installed, utility-scale procurement) |
| Warranty | 30-year linear power guarantee (modules); 10-year inverter |
| Performance monitoring | Per-module IV curve monitoring via SCADA |

### Data Center Pods

| Parameter | Specification |
|-----------|--------------|
| Format | Prefabricated edge MDC (micro data center) containers |
| Capacity | 5–20 racks per pod; 2kW–20kW per rack configurable |
| Power supply | Direct from site BESS; separate breaker panel per pod |
| Cooling | Direct Liquid Cooling (DLC) or precision CRAC units |
| Connectivity | Minimum 10Gbps fiber; redundant 4G/5G cellular |
| Uptime target | 99.98% (Tier 3 equivalent) |
| Vendor options | Eaton, Vertiv, Schneider Electric EcoStruxure |
| Cost per rack-year | $40K–$80K (land + power + cooling fully burdened) |

## Node Size Reference Tables

### Micro Node (2–5 acres)

| System | Quantity | Capacity |
|--------|----------|---------|
| MCS chargers | 3 | 1,050–4,500kW peak |
| Rapid DC chargers | 5 | 250–1,750kW peak |
| Level 2 chargers | 10 | 70–220kW peak |
| Data center racks | 2 | 4–40kW constant |
| BESS (5-day autonomy) | — | ~28 MWh nameplate |
| Solar array | — | ~6.1 MW |
| Land needed | 2–5 acres | — |
| Phase 1 CapEx | — | $4M |
| Y1 revenue target | — | $800K |

### Standard Node (5–10 acres)

| System | Quantity | Capacity |
|--------|----------|---------|
| MCS chargers | 10 | 3,500–15,000kW peak |
| Rapid DC chargers | 10 | 500–3,500kW peak |
| Level 2 chargers | 20 | 140–440kW peak |
| Data center racks | 10 | 20–200kW constant |
| BESS (5-day autonomy) | — | ~92 MWh nameplate |
| Solar array | — | ~20.2 MW |
| Land needed | 5–10 acres | — |
| Phase 1 CapEx | — | $12M |
| Y1 revenue target | — | $4M |

### Flagship Node (15–25 acres)

| System | Quantity | Capacity |
|--------|----------|---------|
| MCS chargers | 20 | 7,000–30,000kW peak |
| Rapid DC chargers | 20 | 1,000–7,000kW peak |
| Level 2 chargers | 40 | 280–880kW peak |
| Data center racks | 20 | 40–400kW constant |
| BESS (5-day autonomy) | — | ~184 MWh nameplate |
| Solar array | — | ~40.4 MW |
| Land needed | 15–25 acres | — |
| Phase 1 CapEx | — | $28M |
| Y1 revenue target | — | $12M |

### Mega Hub (50+ acres)

| System | Quantity | Capacity |
|--------|----------|---------|
| MCS chargers | 50 | 17,500–75,000kW peak |
| Rapid DC chargers | 50 | 2,500–17,500kW peak |
| Level 2 chargers | 100 | 700–2,200kW peak |
| Data center racks | 100 | 200–2,000kW constant |
| BESS (5-day autonomy) | — | ~460 MWh nameplate |
| Solar array | — | ~101 MW |
| Land needed | 50+ acres | — |
| Phase 1 CapEx | — | $90M |
| Y1 revenue target | — | $40M+ |

## Site Layout Principles

**Separation distances (NFPA 855 / local fire code):**
- BESS containers: minimum 10 feet separation from each other; 50 feet from occupied structures
- MCS canopy: 20 feet clearance minimum for heavy vehicle turning radius
- Solar array ground mount: 5-foot perimeter fence; 3-foot aisle between arrays
- Data center pod: 25 feet from BESS; 50 feet from property line

**Traffic flow (critical for MCS truck chargers):**
- Pull-through stalls only: semi-trucks cannot back up safely in tight spaces
- Stall depth: 75 feet minimum (allows cab + 53-foot trailer)
- Lane width: 20 feet minimum (two-way), 14 feet minimum (one-way pull-through)
- Turning radius: 50-foot minimum at entry/exit from highway service road

**ADA compliance:**
- Level 2 chargers: one accessible stall per 10 stalls (ADA 2010 Standards §4.1.3)
- Rapid DC chargers: one accessible stall per 25 stalls
- MCS chargers: ADA guidance pending (semi-truck standards not yet codified)

## Grid Interconnect (Optional)

If the site has a grid connection, it operates in "grid-optional" mode:

| Mode | Condition | Action |
|------|-----------|--------|
| Normal | BESS > 20% SoC | All loads on BESS/solar only |
| Advisory | BESS 10–20% SoC | Reduce non-essential load (Level 2 last-served) |
| Emergency | BESS < 10% SoC | Purchase from grid at spot rate |
| Export | BESS > 95% SoC + solar generating | Option to export surplus (if utility permits) |

**Note:** Off-grid sites (no grid connection) operate Normal and Advisory modes only. Level 2 chargers are the first to be curtailed in Advisory mode; MCS (truck fleet) chargers are curtailed last.

## SCADA Integration

All site equipment integrates to the Bask Operations Monitor via SCADA:

| Protocol | Equipment |
|----------|-----------|
| OCPP 2.0.1 | All EV chargers (MCS, Rapid, Level 2) |
| Modbus TCP | BESS BMS |
| SunSpec Modbus | Solar inverters |
| BACnet | Building HVAC (data center cooling) |
| SNMP | Network equipment |
| REST API | Data center PDUs |

The Ops Agent aggregates all protocols into the unified `SiteMetrics` dataclass and alerts on anomalies within the 5-minute telemetry polling cycle.
