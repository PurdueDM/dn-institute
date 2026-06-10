"""
Fleet Agent — orchestrator for all Bask AI Services agents.

Routes tasks between Scout, Design, Procurement, Ops, Maintenance, Sales,
Marketing, and Finance agents through per-domain adapters (each domain agent
has its own native run() signature). Maintains a priority queue, audit trail,
and escalation chain.

Billed to: consuming entities (pro-rated per task routed)
"""

from __future__ import annotations

import json
import queue
import uuid
from dataclasses import dataclass, field, asdict, is_dataclass
from datetime import datetime, timezone
from enum import Enum
from typing import Any, Callable

from tools.bask_agents.agent_base import BaskAgent

SYSTEM_PROMPT = """You are the Bask Fleet Agent, the orchestrator of all Bask AI
Services domain agents. You route tasks, resolve conflicts between agents, and
escalate to humans. You do not perform domain work yourself. When asked to
classify a task, respond with exactly one domain name and nothing else."""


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


# Task type → domain routing table
_ROUTING_TABLE: dict[str, AgentDomain] = {
    "site_prospect":       AgentDomain.SCOUT,
    "site_design":         AgentDomain.DESIGN,
    "generate_rfp":        AgentDomain.DESIGN,
    "score_vendor":        AgentDomain.DESIGN,
    "create_po":           AgentDomain.PROCUREMENT,
    "track_shipment":      AgentDomain.PROCUREMENT,
    "check_inventory":     AgentDomain.PROCUREMENT,
    "anomaly_check":       AgentDomain.OPS,
    "schedule_pm":         AgentDomain.MAINTENANCE,
    "open_ticket":         AgentDomain.MAINTENANCE,
    "dispatch_tech":       AgentDomain.MAINTENANCE,
    "analyze_fault":       AgentDomain.MAINTENANCE,
    "score_lead":          AgentDomain.SALES,
    "qualify_lead":        AgentDomain.SALES,
    "generate_pitch":      AgentDomain.SALES,
    "draft_follow_up":     AgentDomain.SALES,
    "create_opportunity":  AgentDomain.SALES,
    "pipeline_report":     AgentDomain.SALES,
    "draft_content":       AgentDomain.MARKETING,
    "create_campaign":     AgentDomain.MARKETING,
    "campaign_report":     AgentDomain.MARKETING,
    "revenue_share_calc":  AgentDomain.FINANCE,
    "wyoming_compliance":  AgentDomain.FINANCE,
    "invoice_ai_services": AgentDomain.FINANCE,
    "monthly_report":      AgentDomain.FINANCE,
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


def _serialize(obj: Any) -> Any:
    """Make agent results JSON-safe (dataclasses, enums, lists)."""
    if is_dataclass(obj) and not isinstance(obj, type):
        return asdict(obj)
    if isinstance(obj, Enum):
        return obj.value
    if isinstance(obj, list):
        return [_serialize(x) for x in obj]
    if isinstance(obj, dict):
        return {k: _serialize(v) for k, v in obj.items()}
    return obj


class FleetAgent(BaskAgent):
    """
    Central orchestrator: routes tasks to domain agents via adapters,
    manages the audit trail, escalation chain, and billing allocation.
    """

    BILLING_ENTITY = "Bask AI Services LLC"

    def __init__(self) -> None:
        super().__init__(role="Fleet Agent", system_prompt=SYSTEM_PROMPT)
        # Priority queue entries: (priority_value, created_at, task)
        self._queue: queue.PriorityQueue = queue.PriorityQueue()
        self._completed: dict[str, Task] = {}
        self._failed: dict[str, Task] = {}
        self._escalation_callbacks: list[Callable[[Task, str], None]] = []
        self._agents: dict[str, Any] = {}   # cache key: domain or f"ops:{site_id}"

    # ─── Queue API ─────────────────────────────────────────────────────────

    def submit(self, task: Task) -> str:
        self._queue.put((task.priority.value, task.created_at, task))
        self._log(
            input_summary=f"Task {task.task_id}: {task.task_type} ({task.priority.name})",
            decision="Queued",
            rationale="Accepted into fleet priority queue",
        )
        return task.task_id

    def run(self, task: dict) -> dict:
        """Execute a single task synchronously (programmatic entrypoint)."""
        fields = {k: v for k, v in task.items() if k in Task.__dataclass_fields__}
        if isinstance(fields.get("priority"), str):
            fields["priority"] = Priority[fields["priority"]]
        t = Task(**fields)
        return self._dispatch(t, self._route(t))

    def run_queue(self, max_tasks: int = 100) -> list[dict]:
        """Drain the priority queue synchronously, up to max_tasks."""
        results = []
        while not self._queue.empty() and len(results) < max_tasks:
            _, _, task = self._queue.get_nowait()
            results.append(self._dispatch(task, self._route(task)))
        return results

    # ─── Routing ───────────────────────────────────────────────────────────

    def _route(self, task: Task) -> AgentDomain:
        domain = _ROUTING_TABLE.get(task.task_type)
        if domain is None:
            domain = self._llm_route(task)
        return domain

    def _llm_route(self, task: Task) -> AgentDomain:
        """LLM fallback classification for unrecognised task types."""
        domains = [d.value for d in AgentDomain]
        text = self._call([{
            "role": "user",
            "content": (
                f"Which agent domain should handle this task?\n"
                f"task_type: {task.task_type}\n"
                f"payload: {json.dumps(task.payload)[:200]}\n\n"
                f"Choose exactly one from: {', '.join(domains)}"
            ),
        }]).strip().lower()
        for d in AgentDomain:
            if d.value in text:
                self._log(
                    input_summary=f"Unknown task_type '{task.task_type}'",
                    decision=f"LLM-routed to {d.value}",
                    rationale="Not in static routing table; model classification",
                    tools_used=["claude"],
                    requires_human_review=True,
                )
                return d
        return AgentDomain.OPS  # safe default — ops can triage

    # ─── Dispatch via per-domain adapters ─────────────────────────────────

    def _dispatch(self, task: Task, domain: AgentDomain) -> dict:
        try:
            result = _serialize(self._invoke(task, domain))
            task.result = result
            task.completed_at = datetime.now(timezone.utc).isoformat()
            self._completed[task.task_id] = task
            self._log(
                input_summary=f"Task {task.task_id} ({task.task_type}) → {domain.value}",
                decision="Completed",
                rationale=f"Billed to {task.billing_entity}",
                requires_human_review=(task.priority == Priority.CRITICAL),
            )
            return {"task_id": task.task_id, "domain": domain.value,
                    "status": "complete", "result": result}
        except Exception as exc:
            task.error = str(exc)
            task.completed_at = datetime.now(timezone.utc).isoformat()
            self._failed[task.task_id] = task
            self._escalate(task, str(exc))
            return {"task_id": task.task_id, "domain": domain.value,
                    "status": "error", "error": str(exc)}

    def _invoke(self, task: Task, domain: AgentDomain) -> Any:
        """Adapter layer: translate Task into each domain agent's native run()."""
        if domain == AgentDomain.SCOUT:
            from tools.bask_agents.scout_agent import ScoutAgent
            agent = self._agents.setdefault("scout", ScoutAgent())
            p = task.payload
            return agent.run(p.get("state", ""), p.get("corridor", ""), p.get("exits", []))

        if domain == AgentDomain.OPS:
            from tools.bask_agents.operations_monitor import (
                OperationsMonitorAgent, SiteMetrics, _mock_metrics,
            )
            site_id = task.site_id or task.payload.get("site_id", "UNKNOWN")
            key = f"ops:{site_id}"
            agent = self._agents.setdefault(key, OperationsMonitorAgent(site_id))
            metrics_data = task.payload.get("metrics")
            metrics = SiteMetrics(**metrics_data) if metrics_data else _mock_metrics(site_id)
            return agent.run(metrics)

        # Uniform run(task: dict) domains
        if domain == AgentDomain.SALES:
            from tools.bask_agents.sales_agent import SalesAgent
            agent = self._agents.setdefault("sales", SalesAgent())
        elif domain == AgentDomain.DESIGN:
            from tools.bask_agents.design_agent import DesignAgent
            agent = self._agents.setdefault("design", DesignAgent())
        elif domain == AgentDomain.PROCUREMENT:
            from tools.bask_agents.procurement_agent import ProcurementAgent
            agent = self._agents.setdefault("procurement", ProcurementAgent())
        elif domain == AgentDomain.MAINTENANCE:
            from tools.bask_agents.maintenance_agent import MaintenanceAgent
            agent = self._agents.setdefault("maintenance", MaintenanceAgent())
        elif domain == AgentDomain.MARKETING:
            from tools.bask_agents.marketing_agent import MarketingAgent
            agent = self._agents.setdefault("marketing", MarketingAgent())
        elif domain == AgentDomain.FINANCE:
            from tools.bask_agents.finance_agent import FinanceAgent
            agent = self._agents.setdefault("finance", FinanceAgent())
        else:
            raise ValueError(f"No adapter for domain {domain}")

        return agent.run({"task_type": task.task_type, **task.payload})

    # ─── Escalation ────────────────────────────────────────────────────────

    def _escalate(self, task: Task, reason: str) -> None:
        self._log(
            input_summary=f"Task {task.task_id} ({task.task_type}) failed",
            decision=f"Escalated: {reason[:120]}",
            rationale="Failure escalation chain: peer agent → fleet → human",
            requires_human_review=(task.priority in (Priority.CRITICAL, Priority.HIGH)),
        )
        for cb in self._escalation_callbacks:
            try:
                cb(task, reason)
            except Exception:
                pass

    def register_escalation(self, callback: Callable[[Task, str], None]) -> None:
        self._escalation_callbacks.append(callback)

    # ─── Reporting ─────────────────────────────────────────────────────────

    def status_report(self) -> dict:
        return {
            "queued":    self._queue.qsize(),
            "completed": len(self._completed),
            "failed":    len(self._failed),
            "agents_initialised": sorted(self._agents.keys()),
        }

    def failed_tasks(self) -> list[dict]:
        return [t.to_dict() for t in self._failed.values()]


def main() -> None:
    fleet = FleetAgent()

    fleet.submit(Task(
        task_type="score_lead",
        priority=Priority.NORMAL,
        payload={"lead_data": {
            "first_name": "Alice", "last_name": "Nguyen",
            "email": "alice@acme-fleet.com", "company": "Acme Fleet Inc",
            "net_worth_usd": 12_000_000, "accredited": True,
            "product_interest": "power_share", "preferred_site": "IND-001",
        }},
        billing_entity="Bask Capital LLC",
        requested_by="human:boutwell",
    ))

    fleet.submit(Task(
        task_type="anomaly_check",
        priority=Priority.HIGH,
        payload={"site_id": "IND-001"},
        site_id="IND-001",
    ))

    fleet.submit(Task(
        task_type="site_design",
        priority=Priority.NORMAL,
        payload={"site_id": "IND-001", "node_size": "micro"},
    ))

    fleet.submit(Task(
        task_type="revenue_share_calc",
        priority=Priority.NORMAL,
        payload={"gross_revenue_usd": 300_000,
                 "holders": {"0xAlice": 75_000, "0xBob": 25_000}},
        billing_entity="Bask Capital LLC",
    ))

    for result in fleet.run_queue():
        print(json.dumps(result, indent=2, default=str))

    print("\nFleet status:", json.dumps(fleet.status_report(), indent=2))


if __name__ == "__main__":
    main()
