---
title: "ADR-0010: Solar Sizing Methodology"
date: 2026-05-20
status: "accepted"
deciders: ["Bask Tech LLC", "Bask Energy LLC"]
consulted: ["Engineering firm (pending)"]
informed: ["Bask Capital LLC"]
tags: ["solar", "energy", "sizing", "nrel", "pvwatts"]
mermaid: false
---

## Context and Problem Statement

Each site's solar array must recharge the battery storage within a defined period after a 5-day no-sun event, using site-specific solar irradiance data. The sizing methodology must be automatable by the Scout Agent and power_calc.py tool.

## Decision Outcome

**Recharge target: restore full battery charge within 5 peak sun days.**

### Sizing Formula

```
P_solar_kWp = E_battery_kWh / (PSH × recharge_days × η_inverter)
```

| Parameter | Default | Source |
|-----------|---------|--------|
| Peak Sun Hours (PSH) | Site-specific from NREL PVWatts API | NREL API (free) |
| Recharge days | 5 | Design standard |
| Inverter efficiency (η) | 0.96 | Industry standard |
| System losses | 14% | NEC code allowance |
| Panel degradation/year | 0.5% | Tier 1 panel warranty |

**US regional PSH defaults (when NREL API unavailable):**

| Region | PSH (avg) | States |
|--------|-----------|--------|
| Southwest | 7.0 | AZ, NV, NM, CA desert |
| Southeast | 5.5 | FL, GA, SC, TN |
| Midwest | 5.0 | IN, OH, IL, MO |
| Northwest | 4.5 | WA, OR, ID |
| Northeast | 4.0 | NY, MA, CT, PA |

**IND-001 (Indianapolis):** PSH = 4.8 (NREL PVWatts, lat 40.0°N, tilt 20°)

### Worked Example (IND-001 Phase 1)

```
Battery: 3 MCS × 500kW × 24h × 5days × 0.35 utilization / 0.80 DoD = 78,750 kWh
Solar:   78,750 / (4.8 × 5 × 0.96) = 3,411 kWp ≈ 3.4 MW solar
```

## Links

- Related ADR: [ADR-0005 — Battery Storage](../0005-battery-storage-sizing/)
- Site: [IND-001](../../sites/ind-001-indianapolis/)
- Tool: `tools/power_calc/power_calc.py`
