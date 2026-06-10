"""
Bask Power Calculator — sizes solar, battery, and estimates unit pricing for Bask Nodes.

Usage:
    poetry run power-calc --config tools/power_calc/site_configs/ind-001-phase1.yml
    poetry run power-calc --node-size flagship --sun-hours 5.5
    poetry run power-calc --chargers 10 --charger-kw 500 --autonomy-days 5
"""

import argparse
import json
import math
import sys
from dataclasses import dataclass, asdict
from typing import Optional

import yaml


# Default CapEx rates (USD, 2026 estimates)
DEFAULT_CAPEX = {
    "charger_mcs_per_unit": 600_000,       # installed 500kW MCS stall
    "charger_rapid_per_unit": 80_000,       # installed 150kW DC fast stall
    "charger_l2_per_unit": 15_000,          # installed 22kW Level 2 stall
    "battery_per_kwh": 280,                 # LFP nameplate $/kWh
    "solar_per_kwp": 900,                   # utility-scale installed $/kWp
    "civil_electrical_lump": 2_000_000,     # civil + electrical baseline
}

NODE_PRESETS = {
    "micro":    {"mcs": 3,  "rapid": 5,  "l2": 10, "dc_racks": 2},
    "standard": {"mcs": 10, "rapid": 10, "l2": 20, "dc_racks": 10},
    "flagship": {"mcs": 20, "rapid": 20, "l2": 40, "dc_racks": 20},
    "mega":     {"mcs": 50, "rapid": 50, "l2": 100, "dc_racks": 100},
}

TIER_UTILIZATION = {"mcs": 0.35, "rapid": 0.25, "l2": 0.15, "dc": 0.85}
TIER_PRICE_PER_KWH = {"mcs": 0.55, "rapid": 0.45, "l2": 0.28, "dc": 0.12}
TIER_KW = {"mcs": 500, "rapid": 150, "l2": 22, "dc": 10}


@dataclass
class SiteConfig:
    # Charger counts
    mcs_chargers: int = 0
    rapid_chargers: int = 0
    l2_chargers: int = 0
    dc_racks: int = 0
    # Energy design
    autonomy_days: int = 5
    dod: float = 0.80
    sun_hours: float = 4.8
    recharge_days: int = 5
    inverter_eff: float = 0.96
    # Utilization overrides (None = use defaults)
    mcs_utilization: Optional[float] = None
    rapid_utilization: Optional[float] = None
    l2_utilization: Optional[float] = None
    dc_utilization: Optional[float] = None
    # Financial
    margin: float = 0.30
    land_cost_total: float = 0.0
    land_lease_years: int = 25
    capex_overrides: Optional[dict] = None


@dataclass
class SiteReport:
    # Power
    peak_load_kw: float
    daily_energy_kwh: float
    battery_nameplate_kwh: float
    solar_kwp: float
    # CapEx
    charger_capex: float
    battery_capex: float
    solar_capex: float
    civil_capex: float
    total_capex: float
    # Revenue
    annual_gross_revenue: float
    annual_net_to_holders: float
    # Token pricing
    mcs_stall_presale_price: float
    rapid_stall_presale_price: float
    l2_stall_presale_price: float
    dc_rack_presale_price: float
    charge_token_price_per_mwh: float
    # Land
    annual_land_fee_per_mcs_stall: float


def calc_peak_load(config: SiteConfig) -> float:
    return (
        config.mcs_chargers * TIER_KW["mcs"]
        + config.rapid_chargers * TIER_KW["rapid"]
        + config.l2_chargers * TIER_KW["l2"]
        + config.dc_racks * TIER_KW["dc"]
    )


def calc_daily_energy(config: SiteConfig) -> float:
    u_mcs = config.mcs_utilization or TIER_UTILIZATION["mcs"]
    u_rapid = config.rapid_utilization or TIER_UTILIZATION["rapid"]
    u_l2 = config.l2_utilization or TIER_UTILIZATION["l2"]
    u_dc = config.dc_utilization or TIER_UTILIZATION["dc"]
    return (
        config.mcs_chargers * TIER_KW["mcs"] * 24 * u_mcs
        + config.rapid_chargers * TIER_KW["rapid"] * 24 * u_rapid
        + config.l2_chargers * TIER_KW["l2"] * 24 * u_l2
        + config.dc_racks * TIER_KW["dc"] * 24 * u_dc
    )


def calc_battery_nameplate(daily_kwh: float, autonomy_days: int, dod: float) -> float:
    return (daily_kwh * autonomy_days) / dod


def calc_solar_kwp(battery_kwh: float, dod: float, sun_hours: float,
                   recharge_days: int, inverter_eff: float) -> float:
    usable_kwh = battery_kwh * dod
    return usable_kwh / (sun_hours * recharge_days * inverter_eff)


def calc_capex(config: SiteConfig, battery_kwh: float, solar_kwp: float) -> dict:
    rates = {**DEFAULT_CAPEX, **(config.capex_overrides or {})}
    charger = (
        config.mcs_chargers * rates["charger_mcs_per_unit"]
        + config.rapid_chargers * rates["charger_rapid_per_unit"]
        + config.l2_chargers * rates["charger_l2_per_unit"]
    )
    battery = battery_kwh * rates["battery_per_kwh"]
    solar = solar_kwp * rates["solar_per_kwp"]
    civil = rates["civil_electrical_lump"]
    return {
        "charger": charger,
        "battery": battery,
        "solar": solar,
        "civil": civil,
        "total": charger + battery + solar + civil,
    }


def calc_annual_revenue(config: SiteConfig) -> float:
    u_mcs = config.mcs_utilization or TIER_UTILIZATION["mcs"]
    u_rapid = config.rapid_utilization or TIER_UTILIZATION["rapid"]
    u_l2 = config.l2_utilization or TIER_UTILIZATION["l2"]
    u_dc = config.dc_utilization or TIER_UTILIZATION["dc"]
    return (
        config.mcs_chargers * TIER_KW["mcs"] * 8760 * u_mcs * TIER_PRICE_PER_KWH["mcs"]
        + config.rapid_chargers * TIER_KW["rapid"] * 8760 * u_rapid * TIER_PRICE_PER_KWH["rapid"]
        + config.l2_chargers * TIER_KW["l2"] * 8760 * u_l2 * TIER_PRICE_PER_KWH["l2"]
        + config.dc_racks * TIER_KW["dc"] * 8760 * u_dc * TIER_PRICE_PER_KWH["dc"]
    )


def calc_stall_presale_price(charger_cost: float, presale_discount: float = 0.42) -> float:
    """
    Pre-sale price = hardware cost × (1 - pre-construction discount).
    Buyers accept below-hardware pricing in exchange for development risk
    and 20-year revenue share rights.  Battery/solar/land are NOT included
    in the stall price — they are funded via construction debt and annual fees.
    Default 42% discount → MCS $600K × 0.58 ≈ $348K (within $350K–$500K target).
    """
    return charger_cost * (1 - presale_discount)


def generate_report(config: SiteConfig) -> SiteReport:
    peak_kw = calc_peak_load(config)
    daily_kwh = calc_daily_energy(config)
    battery_kwh = calc_battery_nameplate(daily_kwh, config.autonomy_days, config.dod)
    solar_kwp = calc_solar_kwp(
        battery_kwh, config.dod, config.sun_hours,
        config.recharge_days, config.inverter_eff
    )
    capex = calc_capex(config, battery_kwh, solar_kwp)
    annual_revenue = calc_annual_revenue(config)
    annual_to_holders = annual_revenue * 0.30  # 30% revenue share

    total_stalls = (
        config.mcs_chargers + config.rapid_chargers
        + config.l2_chargers + config.dc_racks
    ) or 1

    # Land fee per MCS stall
    annual_land_per_mcs = 0.0
    if config.land_cost_total > 0 and config.mcs_chargers > 0:
        annual_land_per_mcs = config.land_cost_total / (
            config.mcs_chargers * config.land_lease_years
        )

    # Infra share per stall type (proportional to power draw)
    infra_per_kw = (capex["battery"] + capex["solar"] + capex["civil"]) / max(peak_kw, 1)
    mcs_infra = TIER_KW["mcs"] * infra_per_kw
    rapid_infra = TIER_KW["rapid"] * infra_per_kw
    l2_infra = TIER_KW["l2"] * infra_per_kw
    dc_infra = TIER_KW["dc"] * infra_per_kw

    rates = {**DEFAULT_CAPEX, **(config.capex_overrides or {})}
    land_per_mcs_stall = (
        config.land_cost_total / max(config.mcs_chargers, 1)
        if config.mcs_chargers else 0
    )

    presale_discount = 1 - config.margin  # margin here means "keep fraction" of hardware cost
    # Use a fixed 42% pre-construction discount so buyers are in at ~58% of hardware cost
    presale_discount_pct = 0.42

    return SiteReport(
        peak_load_kw=round(peak_kw, 1),
        daily_energy_kwh=round(daily_kwh, 0),
        battery_nameplate_kwh=round(battery_kwh, 0),
        solar_kwp=round(solar_kwp, 0),
        charger_capex=round(capex["charger"], 0),
        battery_capex=round(capex["battery"], 0),
        solar_capex=round(capex["solar"], 0),
        civil_capex=round(capex["civil"], 0),
        total_capex=round(capex["total"], 0),
        annual_gross_revenue=round(annual_revenue, 0),
        annual_net_to_holders=round(annual_to_holders, 0),
        mcs_stall_presale_price=round(
            calc_stall_presale_price(rates["charger_mcs_per_unit"], presale_discount_pct), 0
        ),
        rapid_stall_presale_price=round(
            calc_stall_presale_price(rates["charger_rapid_per_unit"], presale_discount_pct), 0
        ),
        l2_stall_presale_price=round(
            calc_stall_presale_price(rates["charger_l2_per_unit"], presale_discount_pct), 0
        ),
        dc_rack_presale_price=round(
            calc_stall_presale_price(rates.get("dc_rack_per_unit", 60_000), presale_discount_pct), 0
        ),
        charge_token_price_per_mwh=200.0,
        annual_land_fee_per_mcs_stall=round(annual_land_per_mcs, 0),
    )


def format_text(config: SiteConfig, report: SiteReport) -> str:
    lines = [
        "=" * 60,
        "BASK POWER CALCULATOR — SITE REPORT",
        "=" * 60,
        "",
        "POWER CONFIGURATION",
        f"  MCS Chargers ({TIER_KW['mcs']} kW each): {config.mcs_chargers}",
        f"  Rapid DC ({TIER_KW['rapid']} kW each):   {config.rapid_chargers}",
        f"  Level 2 ({TIER_KW['l2']} kW each):       {config.l2_chargers}",
        f"  Data Center Racks ({TIER_KW['dc']} kW):  {config.dc_racks}",
        "",
        "ENERGY DESIGN",
        f"  Peak load:              {report.peak_load_kw:>12,.1f} kW",
        f"  Daily energy (avg util):{report.daily_energy_kwh:>12,.0f} kWh",
        f"  Battery nameplate:      {report.battery_nameplate_kwh:>12,.0f} kWh  ({report.battery_nameplate_kwh/1000:.1f} MWh)",
        f"  Solar array:            {report.solar_kwp:>12,.0f} kWp ({report.solar_kwp/1000:.1f} MW)",
        f"  Autonomy:               {config.autonomy_days} days (at avg utilization)",
        f"  Peak sun hours:         {config.sun_hours}",
        "",
        "CAPITAL COSTS (USD)",
        f"  Charger equipment:     ${report.charger_capex:>12,.0f}",
        f"  Battery storage:       ${report.battery_capex:>12,.0f}",
        f"  Solar array:           ${report.solar_capex:>12,.0f}",
        f"  Civil + electrical:    ${report.civil_capex:>12,.0f}",
        f"  TOTAL CAPEX:           ${report.total_capex:>12,.0f}",
        "",
        "REVENUE PROJECTIONS (annual)",
        f"  Gross revenue:         ${report.annual_gross_revenue:>12,.0f}",
        f"  Net to unit holders:   ${report.annual_net_to_holders:>12,.0f}  (30% revenue share)",
        "",
        "PRE-SALE PRICING (per unit)",
        f"  MCS stall:             ${report.mcs_stall_presale_price:>12,.0f}",
        f"  Rapid DC stall:        ${report.rapid_stall_presale_price:>12,.0f}",
        f"  Level 2 stall:         ${report.l2_stall_presale_price:>12,.0f}",
        f"  Data center rack:      ${report.dc_rack_presale_price:>12,.0f}",
        f"  Charge Token:          ${report.charge_token_price_per_mwh:>12,.0f}/MWh",
    ]
    if report.annual_land_fee_per_mcs_stall > 0:
        lines += [
            "",
            "LAND FEES (annual per MCS stall)",
            f"  Land lease fee:        ${report.annual_land_fee_per_mcs_stall:>12,.0f}",
        ]
    lines += ["", "=" * 60]
    return "\n".join(lines)


def format_markdown(config: SiteConfig, report: SiteReport) -> str:
    return f"""## Bask Power Calculator — Site Report

### Power Configuration

| Component | Count | kW each | Peak kW |
|-----------|-------|---------|---------|
| MCS Chargers | {config.mcs_chargers} | {TIER_KW['mcs']} | {config.mcs_chargers * TIER_KW['mcs']:,} |
| Rapid DC | {config.rapid_chargers} | {TIER_KW['rapid']} | {config.rapid_chargers * TIER_KW['rapid']:,} |
| Level 2 | {config.l2_chargers} | {TIER_KW['l2']} | {config.l2_chargers * TIER_KW['l2']:,} |
| DC Racks | {config.dc_racks} | {TIER_KW['dc']} | {config.dc_racks * TIER_KW['dc']:,} |
| **Total peak** | | | **{report.peak_load_kw:,.1f}** |

### Energy Design

| Metric | Value |
|--------|-------|
| Peak load | {report.peak_load_kw:,.1f} kW |
| Daily energy (avg util) | {report.daily_energy_kwh:,.0f} kWh |
| Battery nameplate | {report.battery_nameplate_kwh:,.0f} kWh ({report.battery_nameplate_kwh/1000:.1f} MWh) |
| Solar array | {report.solar_kwp:,.0f} kWp ({report.solar_kwp/1000:.1f} MW) |
| Autonomy days | {config.autonomy_days} |

### Capital Costs

| Component | USD |
|-----------|-----|
| Chargers | ${report.charger_capex:,.0f} |
| Battery | ${report.battery_capex:,.0f} |
| Solar | ${report.solar_capex:,.0f} |
| Civil + Electrical | ${report.civil_capex:,.0f} |
| **Total CapEx** | **${report.total_capex:,.0f}** |

### Revenue & Pricing

| Metric | Value |
|--------|-------|
| Annual gross revenue | ${report.annual_gross_revenue:,.0f} |
| Annual net to holders (30%) | ${report.annual_net_to_holders:,.0f} |
| MCS stall pre-sale | ${report.mcs_stall_presale_price:,.0f} |
| Rapid DC stall pre-sale | ${report.rapid_stall_presale_price:,.0f} |
| Level 2 stall pre-sale | ${report.l2_stall_presale_price:,.0f} |
| Data center rack pre-sale | ${report.dc_rack_presale_price:,.0f} |
| Charge Token | ${report.charge_token_price_per_mwh:,.0f}/MWh |
"""


def load_config_from_yaml(path: str) -> SiteConfig:
    with open(path) as f:
        data = yaml.safe_load(f)
    return SiteConfig(**{k: v for k, v in data.items() if k in SiteConfig.__dataclass_fields__})


def apply_node_preset(args: argparse.Namespace, config: SiteConfig) -> SiteConfig:
    if args.node_size:
        preset = NODE_PRESETS[args.node_size]
        config.mcs_chargers = preset["mcs"]
        config.rapid_chargers = preset["rapid"]
        config.l2_chargers = preset["l2"]
        config.dc_racks = preset["dc_racks"]
    return config


def main():
    parser = argparse.ArgumentParser(description="Bask Power Calculator")
    parser.add_argument("--config", help="Path to YAML site config file")
    parser.add_argument("--node-size", choices=["micro", "standard", "flagship", "mega"],
                        help="Use a preset node size configuration")
    parser.add_argument("--mcs", type=int, default=0, dest="mcs_chargers")
    parser.add_argument("--rapid", type=int, default=0, dest="rapid_chargers")
    parser.add_argument("--l2", type=int, default=0, dest="l2_chargers")
    parser.add_argument("--dc-racks", type=int, default=0)
    parser.add_argument("--charger-kw", type=float, help="Override MCS charger kW (default 500)")
    parser.add_argument("--autonomy-days", type=int, default=5)
    parser.add_argument("--utilization", type=float, help="Override all utilization factors")
    parser.add_argument("--sun-hours", type=float, default=4.8)
    parser.add_argument("--margin", type=float, default=0.30)
    parser.add_argument("--land-cost", type=float, default=0.0, dest="land_cost_total",
                        help="Total land acquisition cost for the site (USD)")
    parser.add_argument("--output-format", choices=["text", "json", "markdown"],
                        default="text")
    args = parser.parse_args()

    if args.config:
        config = load_config_from_yaml(args.config)
    else:
        config = SiteConfig()

    config = apply_node_preset(args, config)

    # Apply CLI overrides
    if args.mcs_chargers:
        config.mcs_chargers = args.mcs_chargers
    if args.rapid_chargers:
        config.rapid_chargers = args.rapid_chargers
    if args.l2_chargers:
        config.l2_chargers = args.l2_chargers
    if args.dc_racks:
        config.dc_racks = args.dc_racks
    if args.autonomy_days != 5:
        config.autonomy_days = args.autonomy_days
    if args.sun_hours != 4.8:
        config.sun_hours = args.sun_hours
    if args.margin != 0.30:
        config.margin = args.margin
    if args.land_cost_total:
        config.land_cost_total = args.land_cost_total
    if args.utilization:
        config.mcs_utilization = args.utilization
        config.rapid_utilization = args.utilization
        config.l2_utilization = args.utilization
        config.dc_utilization = args.utilization
    if args.charger_kw:
        TIER_KW["mcs"] = args.charger_kw

    if not any([config.mcs_chargers, config.rapid_chargers, config.l2_chargers, config.dc_racks]):
        print("Error: No chargers specified. Use --node-size or --mcs/--rapid/--l2/--dc-racks",
              file=sys.stderr)
        sys.exit(1)

    report = generate_report(config)

    if args.output_format == "json":
        print(json.dumps(asdict(report), indent=2))
    elif args.output_format == "markdown":
        print(format_markdown(config, report))
    else:
        print(format_text(config, report))


if __name__ == "__main__":
    main()
