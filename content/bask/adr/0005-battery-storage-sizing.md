---
title: "ADR-0005: Battery Storage Sizing Methodology"
date: 2026-05-20
status: "accepted"
deciders: ["Bask Tech LLC", "Bask Energy LLC"]
consulted: ["Engineering firm (pending)"]
informed: ["Bask Capital LLC"]
tags: ["energy", "battery", "storage", "sizing", "off-grid"]
mermaid: false
---

## Context and Problem Statement

Bask sites are designed to operate fully off-grid (solar + battery). The battery must sustain full site operations for a defined period without any solar input. The sizing methodology determines CapEx, land requirements, and token pricing for every site.

## Decision Outcome

**5-day autonomy at average utilization** is the design standard.

### Sizing Formula

```
Daily energy (kWh) = P_peak_kW × 24h × utilization_factor

5-day storage (kWh) = Daily_energy × 5

Battery nameplate (kWh) = 5-day storage / DoD_factor
```

**Default parameters:**

| Parameter | Value | Rationale |
|-----------|-------|-----------|
| Utilization factor | 0.35 | Average highway EV hub; 95th percentile = 0.80 |
| Depth of Discharge (DoD) | 0.80 | LFP chemistry standard; preserves cycle life |
| Battery chemistry | LFP (Lithium Iron Phosphate) | Safer than NMC, better cycle life, lower fire risk |
| Battery system standard | UL 9540A | Required for >50 kWh commercial systems |
| Fire code | NFPA 855 | Required for energy storage system installation |

**Worked example (Flagship Node — 20 MCS × 500 kW):**

```
Peak load:           20 × 500 kW = 10,000 kW
Daily energy (35%):  10,000 × 24 × 0.35 = 84,000 kWh
5-day storage:       84,000 × 5 = 420,000 kWh
Nameplate (80% DoD): 420,000 / 0.80 = 525,000 kWh = 525 MWh
```

### Storage Technology Options

The design allows for multiple storage technologies. Default is LFP battery. Alternative technologies for future evaluation:

| Technology | Maturity | $/kWh (2026) | Best For |
|-----------|---------|-------------|---------|
| LFP Battery | Commercial | $250–$350 | All sites today |
| Gravity Storage | Early commercial | $100–$150 | Large sites, low OPEX |
| Pumped Hydro | Mature, site-specific | $50–$150 | Mega Hub with elevation |
| Compressed Air | Pilot stage | $80–$120 | Flat land, large footprint |
| Hydrogen LOHC | Pilot stage | $200–$400 | Long-duration, remote sites |

Decision on alternative storage technologies will be made per-site based on geography, available land, and capital cost at time of construction.

## Links

- Related ADR: [ADR-0010 — Solar Sizing](../0010-solar-sizing-methodology/)
- Spec: [Energy Calculations](../../specs/energy-calculations/)
- Tool: `tools/power_calc/power_calc.py`
