"""
20-year discounted cash flow model for a Bask Node site.

Computes NPV, IRR, and payback period for a given site configuration.
Used by the Scout Agent to validate site viability before option negotiation.
"""

from __future__ import annotations

import math
from dataclasses import dataclass, field
from typing import Literal

NodeSize = Literal["micro", "standard", "flagship", "mega"]

# Per-node annual revenue targets at 35% utilization
_REVENUE_TARGETS: dict[NodeSize, float] = {
    "micro": 800_000,
    "standard": 4_000_000,
    "flagship": 12_000_000,
    "mega": 40_000_000,
}

# Phase 1 CapEx (land excluded — land is Boutwell Holdings equity)
_CAPEX: dict[NodeSize, float] = {
    "micro": 4_000_000,
    "standard": 12_000_000,
    "flagship": 28_000_000,
    "mega": 90_000_000,
}

# Annual OpEx as fraction of gross revenue
_OPEX_RATIO = 0.21  # power, maintenance, staffing, insurance

# Revenue share to unit holders
_UNIT_HOLDER_SHARE = 0.30

# Ground lease (annual, flows to Boutwell Holdings)
_GROUND_LEASE_PER_ACRE_YEAR = 28_000  # USD

# AI services fee (annual)
_AI_SERVICES_RATIO = 0.05  # 5% of gross revenue

# Asset management fee (Bask Capital LLC)
_ASSET_MGMT_RATIO = 0.02  # 2% of gross revenue

# Discount rate for NPV
_DISCOUNT_RATE = 0.10  # 10%

# Annual revenue growth (inflation + EV adoption)
_REVENUE_GROWTH = 0.05  # 5% per year

# Annual land appreciation
_LAND_APPRECIATION = 0.05  # 5% per year


@dataclass
class YearlyProjection:
    year: int
    gross_revenue: float
    opex: float
    ground_lease: float
    ai_services_fee: float
    asset_mgmt_fee: float
    unit_holder_share: float
    bask_energy_net: float  # 70% of gross - opex - lease - ai - mgmt
    land_value: float  # unrealized appreciation
    free_cash_flow: float  # for IRR calculation


@dataclass
class SiteFinancialModel:
    site_id: str
    node_size: NodeSize
    land_acres: float
    land_purchase_price: float
    construction_debt_ltv: float = 0.60  # 60% LTV on CapEx
    utilization_override: float | None = None  # override 35% default

    # Computed on post_init
    capex: float = field(init=False)
    gross_revenue_year1: float = field(init=False)
    annual_ground_lease: float = field(init=False)
    equity_investment: float = field(init=False)
    projections: list[YearlyProjection] = field(init=False)

    def __post_init__(self) -> None:
        self.capex = _CAPEX[self.node_size]
        base_revenue = _REVENUE_TARGETS[self.node_size]
        if self.utilization_override is not None:
            base_revenue *= self.utilization_override / 0.35
        self.gross_revenue_year1 = base_revenue
        self.annual_ground_lease = self.land_acres * _GROUND_LEASE_PER_ACRE_YEAR
        debt = self.capex * self.construction_debt_ltv
        self.equity_investment = self.capex - debt  # Boutwell equity in CapEx
        self.projections = self._build_projections(20)

    def _build_projections(self, years: int) -> list[YearlyProjection]:
        rows: list[YearlyProjection] = []
        revenue = self.gross_revenue_year1
        land_value = self.land_purchase_price

        for yr in range(1, years + 1):
            opex = revenue * _OPEX_RATIO
            ai_fee = revenue * _AI_SERVICES_RATIO
            mgmt_fee = revenue * _ASSET_MGMT_RATIO
            uh_share = revenue * _UNIT_HOLDER_SHARE
            bask_net = revenue - opex - self.annual_ground_lease - ai_fee - mgmt_fee - uh_share
            land_value *= 1 + _LAND_APPRECIATION
            # FCF = Bask Energy net retained (available for reinvestment/distributions)
            # Exclude unrealized land appreciation from FCF (it's an equity return, not cash)
            fcf = bask_net

            rows.append(YearlyProjection(
                year=yr,
                gross_revenue=revenue,
                opex=opex,
                ground_lease=self.annual_ground_lease,
                ai_services_fee=ai_fee,
                asset_mgmt_fee=mgmt_fee,
                unit_holder_share=uh_share,
                bask_energy_net=bask_net,
                land_value=land_value,
                free_cash_flow=fcf,
            ))
            revenue *= 1 + _REVENUE_GROWTH
        return rows

    def npv(self) -> float:
        pv = -self.equity_investment
        for row in self.projections:
            pv += row.free_cash_flow / (1 + _DISCOUNT_RATE) ** row.year
        return pv

    def irr(self) -> float:
        """Newton-Raphson IRR calculation on equity cash flows."""
        cash_flows = [-self.equity_investment] + [r.free_cash_flow for r in self.projections]
        rate = 0.10
        for _ in range(100):
            npv_val = sum(cf / (1 + rate) ** t for t, cf in enumerate(cash_flows))
            d_npv = sum(-t * cf / (1 + rate) ** (t + 1) for t, cf in enumerate(cash_flows))
            if abs(d_npv) < 1e-9:
                break
            rate -= npv_val / d_npv
            rate = max(min(rate, 10.0), -0.999)
        return rate

    def payback_years(self) -> float:
        cumulative = -self.equity_investment
        for row in self.projections:
            cumulative += row.free_cash_flow
            if cumulative >= 0:
                prev = cumulative - row.free_cash_flow
                fraction = -prev / row.free_cash_flow
                return row.year - 1 + fraction
        return float("inf")

    def total_ground_lease_20yr(self) -> float:
        return self.annual_ground_lease * 20

    def total_land_appreciation_20yr(self) -> float:
        return self.projections[-1].land_value - self.land_purchase_price

    def summary(self) -> dict:
        return {
            "site_id": self.site_id,
            "node_size": self.node_size,
            "land_acres": self.land_acres,
            "land_purchase_price": self.land_purchase_price,
            "capex": self.capex,
            "equity_investment": self.equity_investment,
            "gross_revenue_year1": self.gross_revenue_year1,
            "annual_ground_lease": self.annual_ground_lease,
            "npv_10pct": round(self.npv()),
            "irr_pct": round(self.irr() * 100, 1),
            "payback_years": round(self.payback_years(), 1),
            "total_ground_lease_20yr": round(self.total_ground_lease_20yr()),
            "total_land_appreciation_20yr": round(self.total_land_appreciation_20yr()),
        }

    def print_report(self) -> None:
        s = self.summary()
        print(f"\n{'='*60}")
        print(f"  BASK SITE FINANCIAL MODEL — {s['site_id']}")
        print(f"{'='*60}")
        print(f"  Node size:        {s['node_size'].upper()}")
        print(f"  Land:             {s['land_acres']} acres @ ${s['land_purchase_price']:,.0f}")
        print(f"  CapEx:            ${s['capex']:,.0f}  (equity: ${s['equity_investment']:,.0f})")
        print(f"  Y1 gross revenue: ${s['gross_revenue_year1']:,.0f}")
        print(f"  Annual lease:     ${s['annual_ground_lease']:,.0f}/year to Boutwell Holdings")
        print(f"\n  20-YEAR RETURNS")
        print(f"  {'─'*40}")
        print(f"  NPV (10% discount):     ${s['npv_10pct']:,.0f}")
        print(f"  IRR (equity):           {s['irr_pct']}%")
        print(f"  Payback period:         {s['payback_years']} years")
        print(f"  Ground lease (20yr):    ${s['total_ground_lease_20yr']:,.0f}")
        print(f"  Land appreciation:      ${s['total_land_appreciation_20yr']:,.0f}")
        print(f"{'='*60}\n")

    def print_year_table(self, years: int = 10) -> None:
        print(f"\n{'─'*100}")
        print(f"{'Year':>4} {'Gross Rev':>12} {'OpEx':>10} {'Lease':>10} {'UH Share':>10} {'Bask Net':>12} {'Land Value':>12}")
        print(f"{'─'*100}")
        for row in self.projections[:years]:
            print(
                f"{row.year:>4} "
                f"${row.gross_revenue:>11,.0f} "
                f"${row.opex:>9,.0f} "
                f"${row.ground_lease:>9,.0f} "
                f"${row.unit_holder_share:>9,.0f} "
                f"${row.bask_energy_net:>11,.0f} "
                f"${row.land_value:>11,.0f}"
            )
        print(f"{'─'*100}\n")


# IND-001 reference model (Phase 1 — Micro opening, Flagship land)
IND_001_PHASE1 = SiteFinancialModel(
    site_id="IND-001",
    node_size="micro",
    land_acres=15.0,
    land_purchase_price=12_000_000,
)

# IND-001 reference model (Full Flagship at Year 5)
IND_001_FLAGSHIP = SiteFinancialModel(
    site_id="IND-001",
    node_size="flagship",
    land_acres=15.0,
    land_purchase_price=12_000_000,
)


def main() -> None:
    import sys
    import json

    if "--json" in sys.argv:
        print(json.dumps(IND_001_FLAGSHIP.summary(), indent=2))
    else:
        IND_001_PHASE1.print_report()
        IND_001_PHASE1.print_year_table(10)
        print("\n--- FLAGSHIP PROJECTION (Year 5 target) ---")
        IND_001_FLAGSHIP.print_report()
        IND_001_FLAGSHIP.print_year_table(10)


if __name__ == "__main__":
    main()
