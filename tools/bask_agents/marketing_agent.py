"""
Marketing Agent — growth content and campaigns for Bask Capital LLC.

Drafts content, structures ad campaigns (human gate above $10K/week spend),
and computes campaign performance. Every output passes the same SEC marketing
language rules as the Sales Agent — no return promises, ever.
Billed at $3,000/campaign + ad spend at cost.
"""

from __future__ import annotations

import json
import uuid
from dataclasses import dataclass, field
from datetime import datetime, timezone

from tools.bask_agents.agent_base import BaskAgent
from tools.bask_agents.sales_agent import COMPLIANCE_GUARDRAILS

SYSTEM_PROMPT = f"""You are the Bask Marketing Agent. You produce growth content
for the Bask Power Marketplace: blog posts, LinkedIn articles, ad copy, press
releases, and community posts.
{COMPLIANCE_GUARDRAILS}
Tone: confident, infrastructure-grade, founder-led. Hook with the scale of the
EV charging gap and the Bask network vision. Never hype token economics."""

WEEKLY_SPEND_HUMAN_THRESHOLD = 10_000  # USD


@dataclass
class Campaign:
    campaign_id: str = field(default_factory=lambda: f"cmp_{uuid.uuid4().hex[:8]}")
    name: str = ""
    channel: str = ""            # meta | google | linkedin | x
    weekly_budget_usd: float = 0.0
    audience: str = ""
    status: str = "draft"        # draft | pending_approval | live | paused
    created_at: str = field(default_factory=lambda: datetime.now(timezone.utc).isoformat())


class MarketingAgent(BaskAgent):
    BILLING_ENTITY = "Bask Capital LLC"

    def __init__(self) -> None:
        super().__init__(role="Marketing Agent", system_prompt=SYSTEM_PROMPT)
        self._campaigns: dict[str, Campaign] = {}

    def run(self, task: dict) -> dict:
        handlers = {
            "draft_content": self._task_draft_content,
            "create_campaign": self._task_create_campaign,
            "campaign_report": self._task_campaign_report,
        }
        handler = handlers.get(task.get("task_type", ""))
        if not handler:
            return {"error": f"Unknown task_type: {task.get('task_type')}"}
        return handler(task)

    def _task_draft_content(self, task: dict) -> dict:
        topic = task.get("topic", "The EV charging infrastructure gap")
        fmt = task.get("format", "linkedin_post")
        draft = self._call([{
            "role": "user",
            "content": (
                f"Write a {fmt} about: {topic}. "
                f"Target audience: {task.get('audience', 'fleet operators and infrastructure investors')}. "
                f"Length: {task.get('length', 'under 250 words')}."
            ),
        }])
        self._log(
            input_summary=f"Content request: {fmt} on '{topic}'",
            decision="Draft produced — human review required before publication",
            rationale="All regulated-topic content is human-reviewed (SEC marketing rules)",
            tools_used=["claude"],
            requires_human_review=True,
        )
        return {"format": fmt, "topic": topic, "draft": draft,
                "human_review_required": True}

    def _task_create_campaign(self, task: dict) -> dict:
        cmp = Campaign(
            name=task.get("name", ""),
            channel=task.get("channel", "meta"),
            weekly_budget_usd=float(task.get("weekly_budget_usd", 0)),
            audience=task.get("audience", ""),
        )
        needs_approval = cmp.weekly_budget_usd > WEEKLY_SPEND_HUMAN_THRESHOLD
        cmp.status = "pending_approval" if needs_approval else "live"
        self._campaigns[cmp.campaign_id] = cmp
        self._log(
            input_summary=f"Campaign: {cmp.name} on {cmp.channel} (${cmp.weekly_budget_usd:,.0f}/wk)",
            decision=f"Campaign {cmp.campaign_id} {cmp.status}",
            rationale=(
                f"Weekly spend exceeds ${WEEKLY_SPEND_HUMAN_THRESHOLD:,} — human approval gate"
                if needs_approval else "Within autonomous spend authority"
            ),
            requires_human_review=needs_approval,
        )
        return {"campaign_id": cmp.campaign_id, "status": cmp.status,
                "human_approval_required": needs_approval}

    def _task_campaign_report(self, task: dict) -> dict:
        """Compute standard performance metrics from raw counts."""
        impressions = int(task.get("impressions", 0))
        clicks = int(task.get("clicks", 0))
        leads = int(task.get("leads", 0))
        spend = float(task.get("spend_usd", 0))

        ctr = (clicks / impressions * 100) if impressions else 0.0
        cpl = (spend / leads) if leads else 0.0
        cpc = (spend / clicks) if clicks else 0.0
        return {
            "impressions": impressions,
            "clicks": clicks,
            "leads": leads,
            "spend_usd": spend,
            "ctr_pct": round(ctr, 2),
            "cpc_usd": round(cpc, 2),
            "cpl_usd": round(cpl, 2),
        }


def main() -> None:
    agent = MarketingAgent()
    cmp = agent.run({"task_type": "create_campaign", "name": "IND-001 Reserve Your Spot",
                     "channel": "meta", "weekly_budget_usd": 5_000,
                     "audience": "EV owners within 50mi of Indianapolis"})
    print(json.dumps(cmp, indent=2))

    report = agent.run({"task_type": "campaign_report", "impressions": 480_000,
                        "clicks": 7_200, "leads": 310, "spend_usd": 9_400})
    print(json.dumps(report, indent=2))


if __name__ == "__main__":
    main()
