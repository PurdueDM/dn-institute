"""
Finance Agent — accounting, distributions, and entity compliance for all
Bask entities.

Calculates quarterly revenue-share distributions (mirroring the on-chain
math in BaskRevenueShare.sol), tracks Wyoming LLC compliance deadlines,
bills AI services at cost + 40% margin, and produces monthly reports.
Wire transfers above $25K always require dual human approval.
Billed at $200/site/month + $500/compliance filing.
"""

from __future__ import annotations

import json
from datetime import date

from tools.bask_agents.agent_base import BaskAgent

SYSTEM_PROMPT = """You are the Bask Finance Agent. You keep the books for every
Bask entity, execute quarterly revenue-share distributions, maintain Wyoming LLC
compliance, and audit inter-entity billing for arm's-length transfer pricing
(IRS Section 482). You never move money above the human-approval threshold
without dual sign-off, and every distribution is reconciled against the
on-chain computation before execution."""

WIRE_HUMAN_THRESHOLD = 25_000   # USD — dual approval above this
UNIT_HOLDER_SHARE_PCT = 30      # % of gross site revenue
AI_SERVICES_MARGIN = 0.40       # cost + 40% billed to sibling entities

# Bask AI Services rate card (from the agent roster)
AI_RATE_CARD = {
    "scout_report": 50,
    "ops_monitor_site_month": 500,
    "maintenance_site_month": 300,
    "sales_campaign": 2_000,
    "marketing_campaign": 3_000,
    "finance_site_month": 200,
    "design_package": 2_000,
}


class FinanceAgent(BaskAgent):
    BILLING_ENTITY = "All Bask entities (pro-rated)"

    def __init__(self) -> None:
        super().__init__(role="Finance Agent", system_prompt=SYSTEM_PROMPT)

    def run(self, task: dict) -> dict:
        handlers = {
            "revenue_share_calc": self._task_revenue_share_calc,
            "wyoming_compliance": self._task_wyoming_compliance,
            "invoice_ai_services": self._task_invoice_ai_services,
            "monthly_report": self._task_monthly_report,
        }
        handler = handlers.get(task.get("task_type", ""))
        if not handler:
            return {"error": f"Unknown task_type: {task.get('task_type')}"}
        return handler(task)

    # ─── Revenue share (mirrors BaskRevenueShare.sol) ──────────────────────

    def _task_revenue_share_calc(self, task: dict) -> dict:
        """
        holder_share = holder_balance / total_supply × (gross × share% / 100)
        Inputs: gross_revenue_usd, holders: {address: balance}
        """
        gross = float(task.get("gross_revenue_usd", 0))
        holders: dict[str, float] = task.get("holders", {})
        total_supply = sum(holders.values())
        if total_supply <= 0:
            return {"error": "No token supply"}

        pool = gross * UNIT_HOLDER_SHARE_PCT / 100
        table = {
            addr: round(balance / total_supply * pool, 2)
            for addr, balance in holders.items()
        }
        distributed = round(sum(table.values()), 2)
        needs_dual_approval = pool > WIRE_HUMAN_THRESHOLD

        self._log(
            input_summary=f"Quarterly distribution: ${gross:,.0f} gross, {len(holders)} holders",
            decision=f"Distribution pool ${pool:,.2f} computed ({UNIT_HOLDER_SHARE_PCT}% of gross)",
            rationale=(
                "Pool exceeds wire threshold — CFO review + dual approval before "
                "on-chain distribute() call" if needs_dual_approval
                else "Within autonomous distribution authority"
            ),
            requires_human_review=needs_dual_approval,
            pool=pool,
        )
        return {
            "gross_revenue_usd": gross,
            "share_pct": UNIT_HOLDER_SHARE_PCT,
            "distribution_pool_usd": round(pool, 2),
            "per_holder": table,
            "total_distributed_usd": distributed,
            "dust_usd": round(pool - distributed, 4),
            "dual_approval_required": needs_dual_approval,
        }

    # ─── Wyoming LLC compliance ────────────────────────────────────────────

    def _task_wyoming_compliance(self, task: dict) -> dict:
        """
        Wyoming annual report is due on the first day of the LLC's
        formation-anniversary month. Inputs: llcs: [{name, formed: 'YYYY-MM-DD'}]
        """
        today = date.today()
        results = []
        for llc in task.get("llcs", []):
            formed = date.fromisoformat(llc["formed"])
            due_this_year = date(today.year, formed.month, 1)
            due = due_this_year if due_this_year >= today else date(today.year + 1, formed.month, 1)
            days_out = (due - today).days
            results.append({
                "name": llc["name"],
                "annual_report_due": due.isoformat(),
                "days_until_due": days_out,
                "action_needed": days_out <= 30,
                "fee_usd": 52,
            })
        urgent = [r["name"] for r in results if r["action_needed"]]
        if urgent:
            self._log(
                input_summary=f"Compliance sweep: {len(results)} Wyoming LLCs",
                decision=f"{len(urgent)} LLC(s) due within 30 days: {', '.join(urgent)}",
                rationale="Annual report + $52 fee due first day of anniversary month",
                requires_human_review=False,
            )
        return {"llcs": results, "due_within_30_days": urgent,
                "total_annual_fees_usd": 52 * len(results)}

    # ─── AI services invoicing (cost + 40%) ────────────────────────────────

    def _task_invoice_ai_services(self, task: dict) -> dict:
        """
        Inputs: entity, line_items: [{service, qty}] — rates from AI_RATE_CARD.
        Bask AI Services LLC bills sibling entities at the rate card, which
        embeds the cost + 40% margin (transfer pricing documented annually).
        """
        entity = task.get("entity", "")
        lines = []
        total = 0.0
        for item in task.get("line_items", []):
            rate = AI_RATE_CARD.get(item["service"])
            if rate is None:
                return {"error": f"Unknown service: {item['service']}"}
            qty = float(item.get("qty", 1))
            amount = rate * qty
            total += amount
            lines.append({"service": item["service"], "qty": qty,
                          "rate_usd": rate, "amount_usd": amount})
        self._log(
            input_summary=f"AI services invoice for {entity}: {len(lines)} lines",
            decision=f"Invoice ${total:,.2f} from Bask AI Services LLC to {entity}",
            rationale=f"Rate card embeds cost + {AI_SERVICES_MARGIN:.0%} margin (Section 482 file)",
        )
        return {"entity": entity, "line_items": lines,
                "total_usd": round(total, 2), "payable_to": "Bask AI Services LLC"}

    # ─── Monthly report ────────────────────────────────────────────────────

    def _task_monthly_report(self, task: dict) -> dict:
        """Aggregate per-site revenue/opex dicts into a one-page summary."""
        sites: dict[str, dict] = task.get("sites", {})
        total_rev = sum(s.get("revenue_usd", 0) for s in sites.values())
        total_opex = sum(s.get("opex_usd", 0) for s in sites.values())
        rows = sorted(
            ({"site_id": sid,
              "revenue_usd": s.get("revenue_usd", 0),
              "opex_usd": s.get("opex_usd", 0),
              "net_usd": s.get("revenue_usd", 0) - s.get("opex_usd", 0)}
             for sid, s in sites.items()),
            key=lambda r: -r["net_usd"],
        )
        return {
            "sites": rows,
            "portfolio_revenue_usd": total_rev,
            "portfolio_opex_usd": total_opex,
            "portfolio_net_usd": total_rev - total_opex,
            "unit_holder_pool_usd": round(total_rev * UNIT_HOLDER_SHARE_PCT / 100, 2),
        }


def main() -> None:
    agent = FinanceAgent()

    dist = agent.run({"task_type": "revenue_share_calc",
                      "gross_revenue_usd": 300_000,
                      "holders": {"0xAlice": 75_000, "0xBob": 25_000}})
    print(json.dumps(dist, indent=2))

    compliance = agent.run({"task_type": "wyoming_compliance", "llcs": [
        {"name": "Bask IND-001 Land LLC", "formed": "2026-05-15"},
        {"name": "Bask CHI-001 Land LLC", "formed": "2026-07-01"},
    ]})
    print(json.dumps(compliance, indent=2))

    invoice = agent.run({"task_type": "invoice_ai_services", "entity": "Bask Energy LLC",
                         "line_items": [{"service": "ops_monitor_site_month", "qty": 3},
                                        {"service": "scout_report", "qty": 12}]})
    print(json.dumps(invoice, indent=2))


if __name__ == "__main__":
    main()
