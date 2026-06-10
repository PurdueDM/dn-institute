"""
Maintenance Agent — preventive care and fault response for Bask Energy LLC.

Schedules OEM-interval maintenance, opens and dispatches tickets (human gate
above $10K), and diagnoses charger fault codes. Billed at $300/site/month
+ $150/dispatched ticket.
"""

from __future__ import annotations

import json
import uuid
from dataclasses import dataclass, field
from datetime import datetime, timedelta, timezone

from tools.bask_agents.agent_base import BaskAgent

SYSTEM_PROMPT = """You are the Bask Maintenance Agent. You keep every Bask Node
asset within OEM maintenance intervals, dispatch field technicians, and diagnose
faults from OCPP/vendor fault codes. Safety-critical and structural issues are
escalated to a licensed PE immediately — never self-cleared."""

WORK_ORDER_HUMAN_THRESHOLD = 10_000  # USD

# Preventive maintenance intervals (days) per asset class
PM_INTERVALS_DAYS = {
    "mcs_charger": 90,
    "rapid_dc_charger": 120,
    "level2_charger": 365,
    "bess_container": 180,
    "solar_array": 180,
    "transformer_mv": 365,
}

# Common fault codes → (diagnosis, action, severity)
FAULT_CODES = {
    "E-101": ("Cable temperature sensor over limit", "Inspect ACM cooling loop; replace sensor if drift > 5°C", "WARNING"),
    "E-204": ("DC contactor failed to close", "Replace contactor assembly; check 24V control supply", "CRITICAL"),
    "E-310": ("Isolation monitor fault", "Megger test DC bus; do not re-energize until cleared", "CRITICAL"),
    "E-450": ("OCPP heartbeat lost", "Check cellular/fiber link; power-cycle comms module", "INFO"),
    "B-520": ("BESS cell delta-V above threshold", "Schedule balancing cycle; flag module for replacement watch", "WARNING"),
}


@dataclass
class Ticket:
    ticket_id: str = field(default_factory=lambda: f"tkt_{uuid.uuid4().hex[:8]}")
    site_id: str = ""
    asset_id: str = ""
    description: str = ""
    severity: str = "INFO"
    estimated_cost_usd: float = 0.0
    status: str = "open"   # open | dispatched | pending_approval | closed
    created_at: str = field(default_factory=lambda: datetime.now(timezone.utc).isoformat())


class MaintenanceAgent(BaskAgent):
    BILLING_ENTITY = "Bask Energy LLC"

    def __init__(self) -> None:
        super().__init__(role="Maintenance Agent", system_prompt=SYSTEM_PROMPT)
        self._tickets: dict[str, Ticket] = {}

    def run(self, task: dict) -> dict:
        handlers = {
            "schedule_pm": self._task_schedule_pm,
            "open_ticket": self._task_open_ticket,
            "dispatch_tech": self._task_dispatch_tech,
            "analyze_fault": self._task_analyze_fault,
        }
        handler = handlers.get(task.get("task_type", ""))
        if not handler:
            return {"error": f"Unknown task_type: {task.get('task_type')}"}
        return handler(task)

    def _task_schedule_pm(self, task: dict) -> dict:
        asset_class = task.get("asset_class", "")
        last_service = task.get("last_service_date", "")  # ISO date
        interval = PM_INTERVALS_DAYS.get(asset_class)
        if interval is None:
            return {"error": f"Unknown asset_class: {asset_class}"}

        base = datetime.fromisoformat(last_service) if last_service else datetime.now(timezone.utc)
        if base.tzinfo is None:
            base = base.replace(tzinfo=timezone.utc)
        next_due = (base + timedelta(days=interval)).date().isoformat()
        overdue = datetime.now(timezone.utc).date().isoformat() > next_due
        return {"asset_class": asset_class, "interval_days": interval,
                "next_due": next_due, "overdue": overdue}

    def _task_open_ticket(self, task: dict) -> dict:
        tkt = Ticket(
            site_id=task.get("site_id", ""),
            asset_id=task.get("asset_id", ""),
            description=task.get("description", ""),
            severity=task.get("severity", "INFO"),
            estimated_cost_usd=float(task.get("estimated_cost_usd", 0)),
        )
        self._tickets[tkt.ticket_id] = tkt
        self._log(
            input_summary=f"Ticket: {tkt.description[:60]} at {tkt.site_id}",
            decision=f"Ticket {tkt.ticket_id} opened ({tkt.severity})",
            rationale="Logged from Ops Monitor escalation or PM schedule",
            severity=tkt.severity,
        )
        return {"ticket_id": tkt.ticket_id, "status": tkt.status, "severity": tkt.severity}

    def _task_dispatch_tech(self, task: dict) -> dict:
        tkt = self._tickets.get(task.get("ticket_id", ""))
        if not tkt:
            return {"error": "Ticket not found"}

        needs_approval = tkt.estimated_cost_usd > WORK_ORDER_HUMAN_THRESHOLD
        tkt.status = "pending_approval" if needs_approval else "dispatched"
        self._log(
            input_summary=f"Dispatch request for {tkt.ticket_id} (${tkt.estimated_cost_usd:,.0f})",
            decision=f"Ticket {tkt.status}",
            rationale=(
                f"Estimated cost exceeds ${WORK_ORDER_HUMAN_THRESHOLD:,} — human approval gate"
                if needs_approval else "Within autonomous dispatch authority"
            ),
            requires_human_review=needs_approval,
        )
        return {"ticket_id": tkt.ticket_id, "status": tkt.status,
                "human_approval_required": needs_approval}

    def _task_analyze_fault(self, task: dict) -> dict:
        code = task.get("fault_code", "")
        known = FAULT_CODES.get(code)
        if known:
            diagnosis, action, severity = known
            return {"fault_code": code, "diagnosis": diagnosis,
                    "recommended_action": action, "severity": severity, "source": "fault_library"}

        # Unknown code → ask the model, flag for library addition
        analysis = self._call([{
            "role": "user",
            "content": (
                f"Charger fault code '{code}' on a {task.get('asset_class', 'DC fast charger')} "
                f"is not in our library. Context: {task.get('context', 'none')}. "
                f"Give the most likely diagnosis and a safe first response procedure "
                f"in under 120 words. If the fault could be electrical-safety related, "
                f"say so explicitly."
            ),
        }])
        self._log(
            input_summary=f"Unknown fault code {code}",
            decision="LLM-assisted diagnosis returned; code flagged for library addition",
            rationale="Unknown codes always reviewed by a human before field action",
            tools_used=["claude"],
            requires_human_review=True,
        )
        return {"fault_code": code, "diagnosis": analysis, "severity": "UNKNOWN",
                "source": "llm", "human_review_required": True}


def main() -> None:
    agent = MaintenanceAgent()
    pm = agent.run({"task_type": "schedule_pm", "asset_class": "mcs_charger",
                    "last_service_date": "2026-04-01"})
    print(json.dumps(pm, indent=2))

    tkt = agent.run({"task_type": "open_ticket", "site_id": "IND-001",
                     "asset_id": "MCS-02", "description": "E-204 contactor fault",
                     "severity": "CRITICAL", "estimated_cost_usd": 14_500})
    print(json.dumps(tkt, indent=2))

    dispatch = agent.run({"task_type": "dispatch_tech", "ticket_id": tkt["ticket_id"]})
    print(json.dumps(dispatch, indent=2))

    fault = agent.run({"task_type": "analyze_fault", "fault_code": "E-204"})
    print(json.dumps(fault, indent=2))


if __name__ == "__main__":
    main()
