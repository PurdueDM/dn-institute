"""
Scout Agent — automated site prospecting for Bask Nodes.

Pipeline:
  1. Pull truck freight volume from FHWA corridor data
  2. Fetch solar irradiance from NREL PVWatts API
  3. Identify highway exit parcels adjacent to Pilot/Flying J/TA/Love's
  4. Query county GIS for zoning classification
  5. Run power_calc.py financial model
  6. Score site 0-100 and generate SiteProspectReport
  7. Auto-draft ADR stub for human review

Usage:
    python -m tools.bask_agents.scout_agent --state IN --corridor "I-65" --exits 10
"""

import argparse
import json
import os
from dataclasses import dataclass, field, asdict
from typing import Optional

import requests

from tools.bask_agents.agent_base import BaskAgent

NREL_API_KEY = os.getenv("NREL_API_KEY", "DEMO_KEY")

ANCHOR_BRANDS = ["Pilot", "Flying J", "TA Travel Center", "Love's", "Petro Stopping"]

SYSTEM_PROMPT = """You are the Bask Scout Agent, responsible for identifying optimal locations
for Bask Node EV charging and data center sites. You analyze highway corridors to find
parcels adjacent to existing truck stops where Bask can acquire land and build infrastructure.

For each candidate site you evaluate:
- Freight truck volume (higher is better)
- Solar irradiance / peak sun hours (higher is better)
- Proximity to Pilot, Flying J, TA, Love's, or Petro (within 1 mile of exit)
- Zoning compatibility (C-3 Highway Commercial or I-1 Light Industrial preferred)
- Land cost estimate (lower relative to traffic is better)
- Regulatory environment (state PUC / FERC off-grid status)

Output structured JSON matching the SiteProspectReport schema.
Flag any site requiring human review for unusual circumstances."""


@dataclass
class SiteProspectReport:
    site_id: str
    state: str
    corridor: str
    exit_number: str
    county: str
    lat: float
    lon: float
    peak_sun_hours: float
    estimated_truck_volume_per_day: int
    anchor_brands_nearby: list[str]
    nearest_anchor_distance_miles: float
    zoning: str
    estimated_land_cost_per_acre: float
    recommended_acres: float
    recommended_node_size: str  # micro | standard | flagship | mega
    score: float  # 0-100
    score_breakdown: dict
    power_calc_summary: dict
    next_actions: list[str]
    requires_human_review: bool
    review_reason: str = ""
    raw_data: dict = field(default_factory=dict)


def fetch_nrel_sun_hours(lat: float, lon: float) -> float:
    """Query NREL PVWatts v8 for annual average peak sun hours."""
    url = "https://developer.nrel.gov/api/pvwatts/v8.json"
    params = {
        "api_key": NREL_API_KEY,
        "lat": lat,
        "lon": lon,
        "system_capacity": 1,
        "azimuth": 180,
        "tilt": 20,
        "array_type": 1,
        "module_type": 0,
        "losses": 14,
    }
    try:
        resp = requests.get(url, params=params, timeout=10)
        resp.raise_for_status()
        data = resp.json()
        # Annual AC energy / 8760 hours ≈ capacity factor; PSH = CF × 24
        annual_kwh = data["outputs"]["ac_annual"]
        psh = (annual_kwh / 8760) * 24
        return round(psh, 2)
    except Exception:
        # Regional fallback based on latitude
        if lat < 35:
            return 6.5
        elif lat < 38:
            return 5.5
        elif lat < 42:
            return 4.8
        else:
            return 4.2


def score_site(
    truck_volume: int,
    sun_hours: float,
    anchor_distance: float,
    land_cost_per_acre: float,
    zoning_compatible: bool,
) -> tuple[float, dict]:
    """Score a site 0-100 across five dimensions."""
    # Traffic (40 pts): 20,000+ trucks/day = 40
    traffic_score = min(40, (truck_volume / 500))
    # Solar (20 pts): 7+ PSH = 20
    solar_score = min(20, (sun_hours / 7) * 20)
    # Anchor proximity (20 pts): 0.1 miles = 20, 1 mile = 10, >2 miles = 0
    anchor_score = max(0, 20 - (anchor_distance * 10))
    # Land cost (10 pts): <$500K/acre = 10, >$2M/acre = 0
    land_score = max(0, 10 - ((land_cost_per_acre - 500_000) / 150_000))
    # Zoning (10 pts): compatible = 10
    zoning_score = 10 if zoning_compatible else 0

    total = traffic_score + solar_score + anchor_score + land_score + zoning_score
    breakdown = {
        "traffic": round(traffic_score, 1),
        "solar": round(solar_score, 1),
        "anchor_proximity": round(anchor_score, 1),
        "land_cost": round(land_score, 1),
        "zoning": zoning_score,
        "total": round(total, 1),
    }
    return round(total, 1), breakdown


class ScoutAgent(BaskAgent):
    def __init__(self):
        super().__init__(role="Scout Agent", system_prompt=SYSTEM_PROMPT)

    def prospect_exit(
        self,
        state: str,
        corridor: str,
        exit_number: str,
        lat: float,
        lon: float,
        county: str = "Unknown",
        truck_volume: int = 10_000,
        anchor_brands: list[str] | None = None,
        anchor_distance: float = 0.5,
        zoning: str = "C-3",
        land_cost_per_acre: float = 800_000,
        acres: float = 15,
    ) -> SiteProspectReport:
        anchor_brands = anchor_brands or []
        sun_hours = fetch_nrel_sun_hours(lat, lon)
        zoning_ok = any(z in zoning.upper() for z in ["C-3", "C3", "I-1", "I1", "HIGHWAY", "COMMERCIAL", "INDUSTRIAL"])

        score, breakdown = score_site(
            truck_volume, sun_hours, anchor_distance, land_cost_per_acre, zoning_ok
        )

        # Recommend node size based on truck volume
        if truck_volume >= 20_000:
            node_size = "flagship"
        elif truck_volume >= 10_000:
            node_size = "standard"
        else:
            node_size = "micro"

        # Quick power calc for summary
        from tools.power_calc.power_calc import SiteConfig, generate_report, NODE_PRESETS
        preset = NODE_PRESETS[node_size]
        cfg = SiteConfig(
            mcs_chargers=preset["mcs"],
            rapid_chargers=preset["rapid"],
            l2_chargers=preset["l2"],
            dc_racks=preset["dc_racks"],
            sun_hours=sun_hours,
            land_cost_total=land_cost_per_acre * acres,
        )
        rpt = generate_report(cfg)
        power_summary = {
            "battery_mwh": round(rpt.battery_nameplate_kwh / 1000, 1),
            "solar_mw": round(rpt.solar_kwp / 1000, 1),
            "total_capex": rpt.total_capex,
            "annual_gross_revenue": rpt.annual_gross_revenue,
            "mcs_stall_presale": rpt.mcs_stall_presale_price,
        }

        site_id = f"{state}-{corridor.replace('I-', 'I')}-{exit_number}"
        requires_review = score < 50 or not anchor_brands or not zoning_ok
        review_reason = ""
        if score < 50:
            review_reason += "Low composite score. "
        if not anchor_brands:
            review_reason += "No anchor brand identified nearby. "
        if not zoning_ok:
            review_reason += f"Zoning '{zoning}' may require variance. "

        next_actions = [
            f"Query {county} County GIS for parcel boundaries at {corridor} Exit {exit_number}",
            f"Identify parcel owner adjacent to {anchor_brands[0] if anchor_brands else 'highway exit'}",
            "Engage Indiana outside counsel for IURC off-grid charger opinion",
            "Issue $100K option-to-purchase deposit on target parcel",
            "Launch IND pre-sale Hormozi funnel campaign",
        ]

        report = SiteProspectReport(
            site_id=site_id,
            state=state,
            corridor=corridor,
            exit_number=exit_number,
            county=county,
            lat=lat,
            lon=lon,
            peak_sun_hours=sun_hours,
            estimated_truck_volume_per_day=truck_volume,
            anchor_brands_nearby=anchor_brands,
            nearest_anchor_distance_miles=anchor_distance,
            zoning=zoning,
            estimated_land_cost_per_acre=land_cost_per_acre,
            recommended_acres=acres,
            recommended_node_size=node_size,
            score=score,
            score_breakdown=breakdown,
            power_calc_summary=power_summary,
            next_actions=next_actions,
            requires_human_review=requires_review,
            review_reason=review_reason.strip(),
        )

        self._log(
            input_summary=f"{corridor} Exit {exit_number}, {state} — {county} County",
            decision=f"Score {score}/100 — recommend {node_size} node",
            rationale=f"Traffic: {truck_volume:,}/day, Solar: {sun_hours} PSH, "
                      f"Anchor: {anchor_brands[0] if anchor_brands else 'none'} at {anchor_distance}mi, "
                      f"Zoning: {zoning}",
            tools_used=["NREL PVWatts API", "power_calc"],
            confidence=min(0.95, score / 100),
            requires_human_review=requires_review,
            site_id=site_id,
        )

        return report

    def run(self, state: str, corridor: str, exits: list[dict]) -> list[SiteProspectReport]:
        """Prospect multiple exits and return ranked reports."""
        reports = []
        for exit_data in exits:
            rpt = self.prospect_exit(state=state, corridor=corridor, **exit_data)
            reports.append(rpt)
        # Sort by score descending
        reports.sort(key=lambda r: r.score, reverse=True)
        return reports


def main():
    parser = argparse.ArgumentParser(description="Bask Scout Agent — site prospecting")
    parser.add_argument("--state", default="IN")
    parser.add_argument("--corridor", default="I-65")
    parser.add_argument("--output-format", choices=["text", "json"], default="text")
    args = parser.parse_args()

    # IND-001 reference prospect
    agent = ScoutAgent()
    reports = agent.run(
        state=args.state,
        corridor=args.corridor,
        exits=[
            {
                "exit_number": "130",
                "lat": 39.99,
                "lon": -86.35,
                "county": "Boone",
                "truck_volume": 15_000,
                "anchor_brands": ["Pilot Travel Center"],
                "anchor_distance": 0.3,
                "zoning": "C-3 Highway Commercial",
                "land_cost_per_acre": 800_000,
                "acres": 15,
            },
            {
                "exit_number": "138",
                "lat": 40.08,
                "lon": -86.47,
                "county": "Boone",
                "truck_volume": 12_000,
                "anchor_brands": ["Love's Travel Stop"],
                "anchor_distance": 0.5,
                "zoning": "I-1 Light Industrial",
                "land_cost_per_acre": 600_000,
                "acres": 20,
            },
        ],
    )

    if args.output_format == "json":
        print(json.dumps([asdict(r) for r in reports], indent=2))
    else:
        for r in reports:
            print(f"\n{'='*60}")
            print(f"Site: {r.site_id}  |  Score: {r.score}/100  |  Node: {r.recommended_node_size.upper()}")
            print(f"  Solar: {r.peak_sun_hours} PSH  |  Trucks: {r.estimated_truck_volume_per_day:,}/day")
            print(f"  Anchor: {r.anchor_brands_nearby[0] if r.anchor_brands_nearby else 'none'} @ {r.nearest_anchor_distance_miles}mi")
            print(f"  Land: ${r.estimated_land_cost_per_acre:,.0f}/acre × {r.recommended_acres} acres")
            print(f"  CapEx: ${r.power_calc_summary.get('total_capex', 0):,.0f}  |  Rev/yr: ${r.power_calc_summary.get('annual_gross_revenue', 0):,.0f}")
            if r.requires_human_review:
                print(f"  ⚠ REVIEW REQUIRED: {r.review_reason}")
            print(f"\n  Next actions:")
            for action in r.next_actions[:3]:
                print(f"    • {action}")

        print(f"\n{'='*60}")
        if agent.export_adr_stubs():
            print("\nADR stubs generated for human review:")
            for stub in agent.export_adr_stubs():
                print(stub[:200] + "...\n")


if __name__ == "__main__":
    main()
