"""
Fleet Agent — orchestrator for all Bask AI Services agents.

Routes tasks between Scout, Design, Procurement, Ops, Maintenance,
Sales, Marketing, and Finance agents. Maintains priority queues,
audit trails, and escalation chains.

Billed to: consuming entities (pro-rated per task routed)
Model: claude-sonnet-4-6 (complex routing decisions)
"""

from __future__ import annotations

import json
import queue
import threading
import uuid
from dataclasses import dataclass, field
from datetime import datetime, timezone
from enum import Enum
from typing import Any, Callable

from tools.bask_agents.agent_base import BaskAgent, AuditRecord
from tools.bask_agents.scout_agent import ScoutAgent
from tools.bask_agents.operations_monitor import OperationsMonitorAgent
from tools.bask_agents.site_financial_model import SiteFinancialModel
from tools.bask_agents.sales_agent import SalesAgent


class Priority(Enum):
    CRITICAL = 0   # < 5 min SLA — safety risk, site down
    HIGH     = 1   # < 1 hr SLA  — revenue impact > $10K
    NORMAL   = 2   # < 4 hr SLA  — standard operations
    LOW      = 3   # < 24 hr SLA — background
    BATCH    = 4   # < 72 hr SLA — bulk non-urgent


class AgentDomain(Enum):
    SCOUT       = "scout"
    DESIGN      = "design"
    PROCUREMENT = "procurement"
    OPS         = "ops"
    MAINTENANCE = "maintenance"
    SALES       = "sales"
    MARKETING   = "marketing"
    FINANCE     = "finance"
    FLEET       = "fleet"


# Task → domain routing table
_ROUTING_TABLE: dict[str, AgentDomain] = {
    "site_prospect":       AgentDomain.SCOUT,
    "site_score":          AgentDomain.SCOUT,
    "site_design":         AgentDomain.DESIGN,
    "generate_rfp":        AgentDomain.DESIGN,
    "score_vendor":        AgentDomain.DESIGN,
    "procurement_order":   AgentDomain.PROCUREMENT,
    "track_shipment":      AgentDomain.PROCUREMENT,
    "ops_monitor":         AgentDomain.OPS,
    "anomaly_check":       AgentDomain.OPS,
    "maintenance_ticket":  AgentDomain.MAINTENANCE,
    "dispatch_tech":       AgentDomain.MAINTENANCE,
    "score_lead":          AgentDomain.SALES,
    "qualify_lead":        AgentDomain.SALES,
    "generate_pitch":      AgentDomain.SALES,
    "create_opportunity":  AgentDomain.SALES,
    "pipeline_report":     AgentDomain.SALES,
    "marketing_campaign":  AgentDomain.MARKETING,
    "draft_content":       AgentDomain.MARKETING,
    "reconcile":           AgentDomain.FINANCE,
    "revenue_share":       AgentDomain.FINANCE,
    "compliance_filing":   AgentDomain.FINANCE,
    "financial_report":    AgentDomain.FLEET,  # Fleet handles cross-entity reports
}


@dataclass
class Task:
    task_id: str = field(default_factory=lambda: f"task_{uuid.uuid4().hex[:8]}")
    task_type: str = ""
    priority: Priority = Priority.NORMAL
    payload: dict = field(default_factory=dict)
    site_id: str = ""
    billing_entity: str = "Bask Energy LLC"
    requested_by: str = ""
    created_at: str = field(default_factory=lambda: datetime.now(timezone.utc).isoformat())
    deadline_iso: str = ""
    result: dict | None = None
    error: str | None = None
    completed_at: str | None = None

    def to_dict(self) -> dict:
        return {
            "task_id": self.task_id,
            "task_type": self.task_type,
            "priority": self.priority.name,
            "site_id": self.site_id,
            "billing_entity": self.billing_entity,
            "requested_by": self.requested_by,
            "created_at": self.created_at,
            "completed_at": self.completed_at,
            "error": self.error,
        }


class FleetAgent(BaskAgent):
    """
    Central orchestrator that routes tasks to domain agents and manages
    the audit trail, escalation chain, and billing allocation.
    """

    def __init__(self) -> None:
        super().__init__(
            agent_name="fleet_agent",
            model="claude-sonnet-4-6",
            billing_entity="Bask AI Services LLC",
        )
        # Priority queue: (priority_value, created_at, task)
        self._queue: queue.PriorityQueue = queue.PriorityQueue()
        self._completed: dict[str, Task] = {}
        self._failed: dict[str, Task] = {}
        self._escalation_callbacks: list[Callable[[Task, str], None]] = []

        # Lazily-initialised domain agents
        self._agents: dict[AgentDomain, Any] = {}

    def submit(self, task: Task) -> str:
        """Add a task to the priority queue. Returns task_id."""
        entry = (task.priority.value, task.created_at, task)
        self._queue.put(entry)
        self._log("task_submitted", {"task_id": task.task_id, "type": task.task_type,
                                     "priority": task.priority.name})
        return task.task_id

    def run(self, task: dict) -> dict:
        """Execute a single task synchronously (for programmatic use)."""
        t = Task(**{k: v for k, v in task.items() if k in Task.__dataclass_fields__})
        domain = self._route(t)
        return self._dispatch(t, domain)

    def run_queue(self, max_tasks: int = 100) -> list[dict]:
        """Drain the priority queue synchronously, up to max_tasks."""
        results = []
        processed = 0
        while not self._queue.empty() and processed < max_tasks:
            _, _, task = self._queue.get_nowait()
            domain = self._route(task)
            result = self._dispatch(task, domain)
            results.append(result)
            processed += 1
        return results

    def _route(self, task: Task) -> AgentDomain:
        """Determine which domain agent should handle a task."""
        domain = _ROUTING_TABLE.get(task.task_type)
        if domain is None:
            # Ask the LLM to classify unknown task types
            domain = self._llm_route(task)
        self._log("task_routed", {"task_id": task.task_id, "domain": domain.value})
        return domain

    def _llm_route(self, task: Task) -> AgentDomain:
        """Fall back to LLM classification for unrecognised task types."""
        domains = [d.value for d in AgentDomain if d != AgentDomain.FLEET]
        messages = [{
            "role": "user",
            "content": (
                f"Which agent domain should handle this task?\n"
                f"task_type: {task.task_type}\n"
                f"payload summary: {json.dumps(task.payload)[:200]}\n\n"
                f"Choose exactly one from: {', '.join(domains)}\n"
                f"Reply with ONLY the domain name."
            ),
        }]
        response = self._call(messages)
        raw = response.get("text", "").strip().lower()
        for d in AgentDomain:
            if d.value in raw:
                return d
        return AgentDomain.OPS  # safe default

    def _dispatch(self, task: Task, domain: AgentDomain) -> dict:
        """Route task to the appropriate domain agent and capture result."""
        agent = self._get_agent(domain)
        if agent is None:
            # Domain not yet implemented — log and return stub
            result = {"status": "stub", "domain": domain.value,
                      "message": f"{domain.value} agent not yet initialised"}
            task.result = result
            task.completed_at = datetime.now(timezone.utc).isoformat()
            self._completed[task.task_id] = task
            return result

        try:
            payload = {"task_type": task.task_type, **task.payload}
            result = agent.run(payload)
            task.result = result
            task.completed_at = datetime.now(timezone.utc).isoformat()
            self._completed[task.task_id] = task
            self._log("task_completed", {"task_id": task.task_id, "domain": domain.value},
                      decision_type="CRITICAL" if task.priority == Priority.CRITICAL else "OPERATIONAL")
            return result
        except Exception as exc:
            task.error = str(exc)
            task.completed_at = datetime.now(timezone.utc).isoformat()
            self._failed[task.task_id] = task
            self._log("task_failed", {"task_id": task.task_id, "error": str(exc)})
            self._escalate(task, str(exc))
            return {"status": "error", "task_id": task.task_id, "error": str(exc)}

    def _get_agent(self, domain: AgentDomain) -> Any | None:
        if domain in self._agents:
            return self._agents[domain]

        # Initialise on first use
        if domain == AgentDomain.SCOUT:
            agent = ScoutAgent()
        elif domain == AgentDomain.OPS:
            agent = OperationsMonitorAgent()
        elif domain == AgentDomain.SALES:
            agent = SalesAgent()
        else:
            return None  # stub for domains not yet implemented

        self._agents[domain] = agent
        return agent

    def _escalate(self, task: Task, reason: str) -> None:
        """Notify all registered escalation callbacks."""
        for cb in self._escalation_callbacks:
            try:
                cb(task, reason)
            except Exception:
                pass
        if task.priority == Priority.CRITICAL:
            self._log("critical_escalation", {"task_id": task.task_id, "reason": reason},
                      decision_type="CRITICAL")

    def register_escalation(self, callback: Callable[[Task, str], None]) -> None:
        """Register a function to be called on task failure/escalation."""
        self._escalation_callbacks.append(callback)

    # ─── Reporting ────────────────────────────────────────────────────────────

    def status_report(self) -> dict:
        return {
            "queued":    self._queue.qsize(),
            "completed": len(self._completed),
            "failed":    len(self._failed),
            "agents_initialised": [d.value for d in self._agents],
        }

    def failed_tasks(self) -> list[dict]:
        return [t.to_dict() for t in self._failed.values()]


def main() -> None:
    fleet = FleetAgent()

    # Demo: score a lead and run a site prospect in one queue
    fleet.submit(Task(
        task_type="score_lead",
        priority=Priority.NORMAL,
        payload={
            "lead_data": {
                "first_name": "Alice",
                "last_name": "Nguyen",
                "email": "alice@acme-fleet.com",
                "company": "Acme Fleet Inc",
                "net_worth_usd": 12_000_000,
                "accredited": True,
                "product_interest": "power_share",
                "preferred_site": "IND-001",
            }
        },
        billing_entity="Bask Capital LLC",
        requested_by="human:boutwell",
    ))

    fleet.submit(Task(
        task_type="anomaly_check",
        priority=Priority.HIGH,
        payload={"site_id": "IND-001"},
        site_id="IND-001",
        billing_entity="Bask Energy LLC",
    ))

    results = fleet.run_queue()
    for r in results:
        print(json.dumps(r, indent=2, default=str))

    print("\nFleet status:", json.dumps(fleet.status_report(), indent=2))


if __name__ == "__main__":
    main()
