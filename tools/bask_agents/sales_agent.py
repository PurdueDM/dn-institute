"""
Sales Agent — token pre-sale automation for Bask Capital LLC.

Handles lead scoring, investor qualification, pre-sale pipeline management,
and investment document generation. Billed to Bask Capital LLC at
$2,000/campaign + 0.5% of closed revenue.

Enforces SEC Reg D 506(c) marketing language rules in all outputs.
"""

from __future__ import annotations

import json
import uuid
from dataclasses import dataclass, field
from datetime import datetime, timezone
from enum import Enum
from typing import Any

from tools.bask_agents.agent_base import BaskAgent, AuditRecord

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
    close_date_estimate: str = ""
    created_at: str = field(default_factory=lambda: datetime.now(timezone.utc).isoformat())


class SalesAgent(BaskAgent):
    """
    Automates the Bask token pre-sale funnel from lead intake to closed investment.

    Enforces Reg D 506(c) compliance in all investor communications.
    """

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
        super().__init__(
            agent_name="sales_agent",
            model="claude-sonnet-4-6",
            billing_entity="Bask Capital LLC",
        )
        self._pipeline: dict[str, Lead] = {}
        self._opportunities: dict[str, SalesOpportunity] = {}

    def run(self, task: dict) -> dict:
        """Route task to appropriate handler based on task_type."""
        task_type = task.get("task_type", "")
        handlers = {
            "score_lead": self._score_lead,
            "qualify_lead": self._qualify_lead,
            "generate_pitch": self._generate_pitch,
            "draft_follow_up": self._draft_follow_up,
            "create_opportunity": self._create_opportunity,
            "pipeline_report": self._pipeline_report,
        }
        handler = handlers.get(task_type)
        if not handler:
            return {"error": f"Unknown task_type: {task_type}"}
        return handler(task)

    def intake_lead(self, lead_data: dict) -> Lead:
        """Accept a new inbound lead and add to pipeline."""
        lead = Lead(**{k: v for k, v in lead_data.items() if k in Lead.__dataclass_fields__})
        lead.score = self._calculate_score(lead)
        self._pipeline[lead.lead_id] = lead
        self._log("lead_intake", {"lead_id": lead.lead_id, "score": lead.score})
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

    def _score_lead(self, task: dict) -> dict:
        lead_data = task.get("lead_data", {})
        lead = Lead(**{k: v for k, v in lead_data.items() if k in Lead.__dataclass_fields__})
        score = self._calculate_score(lead)
        priority = "HIGH" if score >= 70 else "MEDIUM" if score >= 40 else "LOW"
        self._log("lead_scored", {"score": score, "priority": priority})
        return {
            "score": score,
            "priority": priority,
            "recommended_next_action": self._recommend_action(lead, score),
        }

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

    def _qualify_lead(self, task: dict) -> dict:
        """Verify accreditation status and update lead stage."""
        lead_id = task.get("lead_id", "")
        accreditation_verified = task.get("accreditation_verified", False)
        lead = self._pipeline.get(lead_id)
        if not lead:
            return {"error": f"Lead {lead_id} not found"}
        lead.accredited = accreditation_verified
        lead.stage = LeadStage.QUALIFIED if accreditation_verified else LeadStage.NURTURE
        lead.score = self._calculate_score(lead)
        lead.updated_at = datetime.now(timezone.utc).isoformat()
        self._log("lead_qualified", {"lead_id": lead_id, "accredited": accreditation_verified})
        return {"lead_id": lead_id, "stage": lead.stage.value, "score": lead.score}

    def _generate_pitch(self, task: dict) -> dict:
        """Generate a compliant investor pitch for a specific lead + product."""
        lead_id = task.get("lead_id", "")
        site_id = task.get("site_id", "IND-001")
        product = ProductInterest(task.get("product", "charge_token"))
        lead = self._pipeline.get(lead_id)

        # Enforce Reg D gate: never share Power Share details to non-accredited
        if product == ProductInterest.POWER_SHARE and (lead and not lead.accredited):
            return {
                "error": "Compliance block: Power Share pricing cannot be shared with non-accredited investors",
                "action": "Redirect to Charge Token product or complete accreditation first",
            }

        system_prompt = f"""You are the Bask Capital Sales Agent.
        {COMPLIANCE_GUARDRAILS}
        Generate a personalized, compelling pitch for the specified product and investor.
        Use persuasive but fully compliant language.
        """

        messages = [{
            "role": "user",
            "content": (
                f"Generate a pitch for site {site_id}, product: {product.value}. "
                f"Lead name: {lead.full_name if lead else 'Valued Investor'}. "
                f"Include specific site economics, the Bask value proposition, "
                f"and a clear call to action. Keep under 400 words."
            ),
        }]

        response = self._call(messages, system_override=system_prompt)
        pitch_text = response.get("text", "")
        self._log("pitch_generated", {"lead_id": lead_id, "site_id": site_id, "product": product.value})
        return {"pitch": pitch_text, "product": product.value, "site_id": site_id}

    def _draft_follow_up(self, task: dict) -> dict:
        """Draft a follow-up email/message for a lead at a given stage."""
        lead_id = task.get("lead_id", "")
        follow_up_number = task.get("follow_up_number", 1)
        lead = self._pipeline.get(lead_id)

        system_prompt = f"""You are writing follow-up emails for Bask Capital LLC.
        {COMPLIANCE_GUARDRAILS}
        Write concise (150 words max), non-pushy, value-focused follow-ups.
        Subject line must not promise returns.
        """

        context = f"Lead: {lead.full_name if lead else 'Investor'}, Follow-up #{follow_up_number}"
        messages = [{
            "role": "user",
            "content": f"Write follow-up email #{follow_up_number} for investor who expressed interest in Bask Power Marketplace. {context}",
        }]

        response = self._call(messages, system_override=system_prompt)
        return {"email_draft": response.get("text", ""), "follow_up_number": follow_up_number}

    def _create_opportunity(self, task: dict) -> dict:
        """Create a sales opportunity when lead is ready to move to proposal."""
        opp = SalesOpportunity(
            lead_id=task.get("lead_id", ""),
            site_id=task.get("site_id", ""),
            product=ProductInterest(task.get("product", "charge_token")),
            quantity=task.get("quantity", 1),
            unit_price=self.UNIT_PRICES.get(task.get("unit_type", "charge_token_mwh"), 0),
        )
        opp.total_value = opp.quantity * opp.unit_price
        self._opportunities[opp.opportunity_id] = opp
        self._log(
            "opportunity_created",
            {"opp_id": opp.opportunity_id, "value": opp.total_value},
            decision_type="CRITICAL" if opp.total_value > 100_000 else "OPERATIONAL",
        )
        return {
            "opportunity_id": opp.opportunity_id,
            "total_value": opp.total_value,
            "unit_price": opp.unit_price,
            "quantity": opp.quantity,
        }

    def _pipeline_report(self, task: dict) -> dict:
        """Summarize current pipeline by stage and total value."""
        stage_counts: dict[str, int] = {}
        stage_value: dict[str, float] = {}
        for opp in self._opportunities.values():
            stage = opp.stage.value
            stage_counts[stage] = stage_counts.get(stage, 0) + 1
            stage_value[stage] = stage_value.get(stage, 0.0) + opp.total_value

        total_pipeline = sum(stage_value.values())
        qualified_leads = sum(1 for l in self._pipeline.values() if l.accredited is True)

        return {
            "total_leads": len(self._pipeline),
            "qualified_leads": qualified_leads,
            "total_opportunities": len(self._opportunities),
            "pipeline_value": total_pipeline,
            "by_stage": {s: {"count": stage_counts.get(s, 0), "value": stage_value.get(s, 0.0)} for s in LeadStage.__members__},
        }

    def _call(self, messages: list, system_override: str | None = None, **kwargs: Any) -> dict:
        """Override base _call to inject system prompt for sales compliance."""
        import anthropic
        client = anthropic.Anthropic()
        system = system_override or COMPLIANCE_GUARDRAILS
        resp = client.messages.create(
            model=self.model,
            max_tokens=1024,
            system=system,
            messages=messages,
        )
        text = resp.content[0].text if resp.content else ""
        tokens = resp.usage.input_tokens + resp.usage.output_tokens
        self._log("llm_call", {"tokens": tokens, "chars": len(text)})
        return {"text": text, "tokens": tokens}


def main() -> None:
    agent = SalesAgent()

    # Demo: intake a sample lead and score it
    sample_lead = agent.intake_lead({
        "first_name": "James",
        "last_name": "Harrison",
        "email": "james@harrisonpe.com",
        "company": "Harrison Private Equity",
        "net_worth_usd": 8_000_000,
        "accredited": True,
        "product_interest": ProductInterest.POWER_SHARE,
        "preferred_site": "IND-001",
    })
    print(f"Lead scored: {sample_lead.full_name} — {sample_lead.score}/100 ({sample_lead.stage.value})")

    # Demo: create opportunity
    opp_result = agent.run({
        "task_type": "create_opportunity",
        "lead_id": sample_lead.lead_id,
        "site_id": "IND-001",
        "product": "power_share",
        "unit_type": "mcs_stall",
        "quantity": 2,
    })
    print(f"Opportunity: ${opp_result['total_value']:,.0f} (2 × MCS stall)")

    # Demo: pipeline report
    report = agent.run({"task_type": "pipeline_report"})
    print(f"Pipeline: {report['total_leads']} leads, ${report['pipeline_value']:,.0f} total value")


if __name__ == "__main__":
    main()
