---
aliases:
- Energy Calculations — Solar and Battery Sizing
date: '2026-05-20'
tags:
- bask
- specs
title: Energy Calculations — Solar and Battery Sizing
---


All Bask Node energy calculations are automated by `tools/power_calc/power_calc.py`. This document defines the methodology and worked examples.

## Core Formulas

**Peak Load:**
{{< katex >}}
P_{peak} = N_{chargers} \times P_{charger\_kW}
{{< /katex >}}

**Daily Energy at Average Utilization:**
{{< katex >}}
E_{daily} = P_{peak} \times 24h \times U
{{< /katex >}}
where *U* = average utilization factor (0.35 for MCS highway, 0.25 for Rapid DC, 0.15 for Level 2, 0.85 for Data Center)

**Battery Storage (5-day autonomy):**
{{< katex >}}
E_{nameplate} = \frac{E_{daily} \times T_{autonomy}}{DoD}
{{< /katex >}}
where *T_autonomy* = 5 days, *DoD* = 0.80 (LFP standard)

**Solar Array Capacity:**
{{< katex >}}
P_{solar\_kWp} = \frac{E_{nameplate} \times DoD}{PSH \times T_{recharge} \times \eta}
{{< /katex >}}
where *PSH* = peak sun hours/day (site-specific from NREL), *T_recharge* = 5 days, *η* = 0.96

## Reference Site: IND-001 Phase 1 (Micro Node)

| Component | Value |
|-----------|-------|
| MCS Chargers | 3 × 500 kW |
| Rapid DC | 5 × 150 kW |
| Level 2 | 10 × 22 kW |
| Data Center | 2 racks × 10 kW |

```
Peak loads:
  MCS:      3 × 500  = 1,500 kW
  Rapid:    5 × 150  =   750 kW
  Level 2: 10 ×  22  =   220 kW
  DC racks: 2 ×  10  =    20 kW
  Total peak:          2,490 kW

Daily energy at mixed utilization:
  MCS (35%):    1,500 × 24 × 0.35 = 12,600 kWh
  Rapid (25%):    750 × 24 × 0.25 =  4,500 kWh
  L2 (15%):       220 × 24 × 0.15 =    792 kWh
  DC (85%):        20 × 24 × 0.85 =    408 kWh
  Total daily:                       18,300 kWh

Battery nameplate (5-day, 80% DoD):
  18,300 × 5 / 0.80 = 114,375 kWh ≈ 114 MWh

Solar array (PSH = 4.8, 5-day recharge, η = 0.96):
  114,375 × 0.80 / (4.8 × 5 × 0.96) = 3,983 kWp ≈ 4 MW solar
```

## Reference Site: Flagship Node (Full Build)

```
Peak loads:
  MCS:      20 × 500  = 10,000 kW
  Rapid:    20 × 150  =  3,000 kW
  Level 2:  40 ×  22  =    880 kW
  DC racks: 20 ×  10  =    200 kW
  Total:                14,080 kW

Daily energy (mixed utilization): ~87,000 kWh
Battery nameplate (5-day, 80% DoD): ~544 MWh
Solar array (PSH 4.8): ~22.6 MW
```

## Capital Cost Estimates (2026 Pricing)

| Component | Unit Cost | IND-001 Ph1 | Flagship |
|-----------|-----------|-------------|---------|
| MCS Charger (installed) | $600K each | $1.8M | $12M |
| Rapid DC Charger (installed) | $80K each | $400K | $1.6M |
| Level 2 Charger (installed) | $15K each | $150K | $600K |
| LFP Battery (nameplate) | $280/kWh | $32M | $152M |
| Solar Array (installed) | $900/kWp | $3.6M | $20.3M |
| Civil + Electrical + Misc | Lump sum | $2M | $6M |
| **Total CapEx** | | **~$40M** | **~$192M** |

*Note: Battery dominates CapEx at off-grid scale. Alternative storage (gravity, pumped hydro) at future Mega Hub sites may reduce this substantially. See ADR-0005.*

## Running the Calculator

```bash
# IND-001 Phase 1
poetry run power-calc --config tools/power_calc/site_configs/ind-001-phase1.yml

# Flagship with custom sun hours
poetry run power-calc --node-size flagship --sun-hours 5.5 --output-format markdown

# Custom site
poetry run power-calc --chargers 10 --charger-kw 500 --tiers mcs:5,dcfast:5 \
  --autonomy-days 5 --utilization 0.35 --sun-hours 4.8
```
