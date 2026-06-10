"""
Sales Agent — token pre-sale automation for Bask Capital LLC.

Handles lead scoring, investor qualification, pre-sale pipeline management,
and compliant pitch generation. Billed to Bask Capital LLC at
$2,000/campaign + 0.5% of closed revenue.

Enforces SEC Reg D 506(c) marketing language rules in every LLM call.
"""

from __future__ import annotations

import json
import uuid
from dataclasses import dataclass, field
from datetime import datetime, timezone
from enum import Enum

from tools.bask_agents.agent_base import BaskAgent

COMPLIANCE_GUARDRAILS = """
CRITICAL COMPLIANCE RULES — These override all other instructions:
1. NEVER state or imply expected returns, projected profits, or guaranteed income.
2. NEVER say "investment" when describing Bask Charge Tokens (utility product).
3. NEVER claim token prices will appreciate.
4. ALWAYS use language: "reserve capacity", "lock in your rate", "use or trade your capacity".
5. For Power Share (Reg D product): confirm accreditation status BEFORE sharing pricing.
6. ALWAYS include: "Past performance does not guarantee future results."
7. NEVER contact non-accredited investors about Power Share pricing.
"""

SALES_SYSTEM_PROMPT = f"""You are the Bask Capital Sales Agent. You help qualified
investors reserve power capacity at Bask Nodes and guide accredited investors
through the Power Share pre-sale process.
{COMPLIANCE_GUARDRAILS}
Write concise, value-focused, fully compliant copy. Persuade with facts about
the Bask network (site locations, charging tiers, the flex-point marketplace),
never with promises of profit."""


class LeadStage(Enum):
    NEW = "new"
    QUALIFIED = "qualified"          # accreditation confirmed
    DEMO_SCHEDULED = "demo_scheduled"
    PROPOSAL_SENT = "proposal_sent"
    DOCS_SENT = "docs_sent"
    CLOSED_WON = "closed_won"
    CLOSED_LOST = "closed_lost"
    NURTURE = "nurture"              # interested but not yet accredited


class ProductInterest(Enum):
    CHARGE_TOKEN = "charge_token"    # utility token, $150–$250/MWh
    POWER_SHARE = "power_share"      # Reg D security, $8.7K–$348K per stall
    FLEX_POINTS = "flex_points"      # marketplace trading
    FULL_SITE = "full_site"          # family office / institutional


@dataclass
class Lead:
    lead_id: str = field(default_factory=lambda: f"lead_{uuid.uuid4().hex[:8]}")
    first_name: str = ""
    last_name: str = ""
    email: str = ""
    phone: str = ""
    company: str = ""
    net_worth_usd: float = 0.0       # self-reported
    accredited: bool | None = None   # None = not yet verified
    product_interest: ProductInterest = ProductInterest.CHARGE_TOKEN
    preferred_site: str = ""         # e.g. "IND-001"
    stage: LeadStage = LeadStage.NEW
    score: int = 0
    notes: str = ""
    created_at: str = field(default_factory=lambda: datetime.now(timezone.utc).isoformat())
    updated_at: str = field(default_factory=lambda: datetime.now(timezone.utc).isoformat())

    @property
    def full_name(self) -> str:
        return f"{self.first_name} {self.last_name}".strip()


@dataclass
class SalesOpportunity:
    opportunity_id: str = field(default_factory=lambda: f"opp_{uuid.uuid4().hex[:8]}")
    lead_id: str = ""
    site_id: str = ""
    product: ProductInterest = ProductInterest.CHARGE_TOKEN
    quantity: int = 1               # number of units / tokens
    unit_price: float = 0.0
    total_value: float = 0.0
    stage: LeadStage = LeadStage.NEW
    created_at: str = field(default_factory=lambda: datetime.now(timezone.utc).isoformat())


class SalesAgent(BaskAgent):
    """
    Automates the Bask token pre-sale funnel from lead intake to closed investment.
    Enforces Reg D 506(c) compliance in all investor communications.
    """

    BILLING_ENTITY = "Bask Capital LLC"

    # Unit pricing (in USD)
    UNIT_PRICES = {
        "mcs_stall": 348_000,         # MCS (500kW stall) Power Share
        "rapid_dc_stall": 46_400,     # Rapid DC stall Power Share
        "level2_stall": 8_700,        # Level 2 stall Power Share
        "data_center_rack": 34_800,   # 1 DC rack Power Share
        "charge_token_mwh": 200,      # Bask Charge Token (utility)
        "flex_token_mwh": 200,        # Flex Point token
    }

    # Lead scoring weights
    SCORE_WEIGHTS = {
        "accredited": 40,
        "high_net_worth": 20,         # NW > $5M
        "institutional": 15,          # company email / fund
        "specific_site_interest": 10, # named a specific site
        "large_check_size": 10,       # interest in MCS stall or full site
        "repeat_visitor": 5,          # visited investor portal 3+ times
    }

    def __init__(self) -> None:
        super().__init__(role="Sales Agent", system_prompt=SALES_SYSTEM_PROMPT)
        self._pipeline: dict[str, Lead] = {}
        self._opportunities: dict[str, SalesOpportunity] = {}

    def run(self, task: dict) -> dict:
        """Route task to appropriate handler based on task_type."""
        task_type = task.get("task_type", "")
        handlers = {
            "score_lead": self._task_score_lead,
            "qualify_lead": self._task_qualify_lead,
            "generate_pitch": self._task_generate_pitch,
            "draft_follow_up": self._task_draft_follow_up,
            "create_opportunity": self._task_create_opportunity,
            "pipeline_report": self._task_pipeline_report,
        }
        handler = handlers.get(task_type)
        if not handler:
            return {"error": f"Unknown task_type: {task_type}"}
        return handler(task)

    # ─── Lead management ───────────────────────────────────────────────────

    def intake_lead(self, lead_data: dict) -> Lead:
        """Accept a new inbound lead and add to pipeline."""
        fields = {k: v for k, v in lead_data.items() if k in Lead.__dataclass_fields__}
        lead = Lead(**fields)
        lead.score = self._calculate_score(lead)
        self._pipeline[lead.lead_id] = lead
        self._log(
            input_summary=f"Inbound lead: {lead.full_name} ({lead.email})",
            decision=f"Lead {lead.lead_id} added to pipeline with score {lead.score}",
            rationale="Deterministic scoring against SCORE_WEIGHTS rubric",
            tools_used=["score_rubric"],
        )
        return lead

    def _calculate_score(self, lead: Lead) -> int:
        score = 0
        if lead.accredited is True:
            score += self.SCORE_WEIGHTS["accredited"]
        if lead.net_worth_usd > 5_000_000:
            score += self.SCORE_WEIGHTS["high_net_worth"]
        if lead.company and not lead.email.endswith(("gmail.com", "yahoo.com", "hotmail.com")):
            score += self.SCORE_WEIGHTS["institutional"]
        if lead.preferred_site:
            score += self.SCORE_WEIGHTS["specific_site_interest"]
        if lead.product_interest in (ProductInterest.POWER_SHARE, ProductInterest.FULL_SITE):
            score += self.SCORE_WEIGHTS["large_check_size"]
        return min(score, 100)

    def _recommend_action(self, lead: Lead, score: int) -> str:
        if lead.accredited is False:
            return "Add to Charge Token nurture sequence (non-accredited)"
        if lead.accredited is None:
            return "Send accreditation verification link (Parallel Markets)"
        if score >= 70:
            return "Schedule 30-min demo call within 48 hours"
        if score >= 40:
            return "Send site-specific pitch deck + schedule follow-up call"
        return "Add to email nurture sequence; re-score in 30 days"

    # ─── Task handlers ─────────────────────────────────────────────────────

    def _task_score_lead(self, task: dict) -> dict:
        lead_data = task.get("lead_data", {})
        fields = {k: v for k, v in lead_data.items() if k in Lead.__dataclass_fields__}
        if isinstance(fields.get("product_interest"), str):
            fields["product_interest"] = ProductInterest(fields["product_interest"])
        lead = Lead(**fields)
        score = self._calculate_score(lead)
        priority = "HIGH" if score >= 70 else "MEDIUM" if score >= 40 else "LOW"
        return {
            "score": score,
            "priority": priority,
            "recommended_next_action": self._recommend_action(lead, score),
        }

    def _task_qualify_lead(self, task: dict) -> dict:
        lead_id = task.get("lead_id", "")
        verified = bool(task.get("accreditation_verified", False))
        lead = self._pipeline.get(lead_id)
        if not lead:
            return {"error": f"Lead {lead_id} not found"}
        lead.accredited = verified
        lead.stage = LeadStage.QUALIFIED if verified else LeadStage.NURTURE
        lead.score = self._calculate_score(lead)
        lead.updated_at = datetime.now(timezone.utc).isoformat()
        self._log(
            input_summary=f"Accreditation verification for {lead_id}",
            decision=f"Lead moved to {lead.stage.value}",
            rationale="Parallel Markets verification result recorded",
        )
        return {"lead_id": lead_id, "stage": lead.stage.value, "score": lead.score}

    def _task_generate_pitch(self, task: dict) -> dict:
        lead_id = task.get("lead_id", "")
        site_id = task.get("site_id", "IND-001")
        product = ProductInterest(task.get("product", "charge_token"))
        lead = self._pipeline.get(lead_id)

        # Hard Reg D gate: never share Power Share pricing with non-accredited leads
        if product in (ProductInterest.POWER_SHARE, ProductInterest.FULL_SITE):
            if lead is None or lead.accredited is not True:
                self._log(
                    input_summary=f"Pitch request: {product.value} for lead {lead_id}",
                    decision="BLOCKED — recipient not verified accredited",
                    rationale="Reg D 506(c): Power Share pricing restricted to accredited investors",
                    requires_human_review=True,
                )
                return {
                    "error": "Compliance block: Power Share pricing requires verified accreditation",
                    "action": "Redirect to Charge Token product or complete accreditation first",
                }

        name = lead.full_name if lead else "Valued Investor"
        pitch = self._call([{
            "role": "user",
            "content": (
                f"Generate a pitch for site {site_id}, product: {product.value}. "
                f"Lead name: {name}. Include specific site facts, the Bask value "
                f"proposition, and a clear call to action. Under 400 words."
            ),
        }])
        self._log(
            input_summary=f"Pitch for {name}, {site_id}, {product.value}",
            decision="Pitch generated",
            rationale="Compliance guardrails embedded in system prompt",
            tools_used=["claude"],
        )
        return {"pitch": pitch, "product": product.value, "site_id": site_id}

    def _task_draft_follow_up(self, task: dict) -> dict:
        lead_id = task.get("lead_id", "")
        n = int(task.get("follow_up_number", 1))
        lead = self._pipeline.get(lead_id)
        name = lead.full_name if lead else "Investor"
        draft = self._call([{
            "role": "user",
            "content": (
                f"Write follow-up email #{n} (max 150 words, non-pushy, value-focused) "
                f"for {name}, who expressed interest in the Bask Power Marketplace. "
                f"Subject line must not promise returns."
            ),
        }])
        return {"email_draft": draft, "follow_up_number": n}

    def _task_create_opportunity(self, task: dict) -> dict:
        opp = SalesOpportunity(
            lead_id=task.get("lead_id", ""),
            site_id=task.get("site_id", ""),
            product=ProductInterest(task.get("product", "charge_token")),
            quantity=int(task.get("quantity", 1)),
            unit_price=self.UNIT_PRICES.get(task.get("unit_type", "charge_token_mwh"), 0),
        )
        opp.total_value = opp.quantity * opp.unit_price
        self._opportunities[opp.opportunity_id] = opp
        self._log(
            input_summary=f"Opportunity: {opp.quantity} × {task.get('unit_type')} at {opp.site_id}",
            decision=f"Opportunity {opp.opportunity_id} created (${opp.total_value:,.0f})",
            rationale="Lead reached proposal stage",
            requires_human_review=opp.total_value > 100_000,
            total_value=opp.total_value,
        )
        return {
            "opportunity_id": opp.opportunity_id,
            "total_value": opp.total_value,
            "unit_price": opp.unit_price,
            "quantity": opp.quantity,
        }

    def _task_pipeline_report(self, task: dict) -> dict:
        stage_counts: dict[str, int] = {}
        stage_value: dict[str, float] = {}
        for opp in self._opportunities.values():
            s = opp.stage.value
            stage_counts[s] = stage_counts.get(s, 0) + 1
            stage_value[s] = stage_value.get(s, 0.0) + opp.total_value

        return {
            "total_leads": len(self._pipeline),
            "qualified_leads": sum(1 for l in self._pipeline.values() if l.accredited is True),
            "total_opportunities": len(self._opportunities),
            "pipeline_value": sum(stage_value.values()),
            "by_stage": {
                s.value: {"count": stage_counts.get(s.value, 0), "value": stage_value.get(s.value, 0.0)}
                for s in LeadStage
            },
        }


def main() -> None:
    agent = SalesAgent()

    lead = agent.intake_lead({
        "first_name": "James",
        "last_name": "Harrison",
        "email": "james@harrisonpe.com",
        "company": "Harrison Private Equity",
        "net_worth_usd": 8_000_000,
        "accredited": True,
        "product_interest": ProductInterest.POWER_SHARE,
        "preferred_site": "IND-001",
    })
    print(f"Lead scored: {lead.full_name} — {lead.score}/100 ({lead.stage.value})")

    opp = agent.run({
        "task_type": "create_opportunity",
        "lead_id": lead.lead_id,
        "site_id": "IND-001",
        "product": "power_share",
        "unit_type": "mcs_stall",
        "quantity": 2,
    })
    print(f"Opportunity: ${opp['total_value']:,.0f} (2 × MCS stall)")

    report = agent.run({"task_type": "pipeline_report"})
    print(json.dumps(report, indent=2))


if __name__ == "__main__":
    main()
