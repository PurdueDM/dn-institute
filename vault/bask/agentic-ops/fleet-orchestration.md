---
aliases:
- Fleet Orchestration
date: '2026-05-20'
description: How the Fleet Agent coordinates all eight specialized agents — supervisor
  pattern, inter-agent messaging, audit trail, and escalation protocols.
tags:
- bask
- agentic-ops
title: Fleet Orchestration
---


## The Supervisor Pattern

The Fleet Agent is the central orchestrator. It does not perform domain work — it routes work, resolves conflicts between agents, and escalates to humans. Each specialized agent receives tasks from the Fleet Agent and returns structured results.

```mermaid
sequenceDiagram
    participant H as Human (Bask Ops)
    participant FA as Fleet Agent
    participant SA as Scout Agent
    participant DA as Design Agent
    participant FIN as Finance Agent

    H->>FA: "Open 20 new sites on I-65"
    FA->>SA: Task: identify top 20 I-65 exits
    SA-->>FA: SiteProspectReport × 20 (scored, ranked)
    FA->>H: "Top 20 sites identified — approve option negotiations?"
    H->>FA: Approved (with budget)
    FA->>DA: Task: begin design packages for top 5 (immediate priority)
    FA->>FIN: Task: reserve $1.25M in option deposit budget (5 × $250K cap)
    DA-->>FA: Design packages ready for site 1–5
    FIN-->>FA: Budget reserved, ledger updated
    FA->>H: "Design complete for 5 sites — ready for broker engagement"
```

## Inter-Agent Communication Protocol

All agent messages are structured JSON. No agent communicates with another directly — all traffic routes through the Fleet Agent's message bus. This creates a single auditable communication layer.

### Message Schema

```json
{
  "message_id": "msg_20260520_FA_to_SA_001",
  "from": "fleet_agent",
  "to": "scout_agent",
  "task_type": "site_prospect",
  "priority": "high",
  "payload": {
    "corridor": "I-65",
    "min_exits": 20,
    "min_score": 70,
    "budget_per_option": 100000
  },
  "deadline_utc": "2026-05-27T00:00:00Z",
  "context": {
    "triggering_human": "boutwell.international@gmail.com",
    "project_id": "Y1-US-ROLLOUT",
    "budget_approved": true
  }
}
```

### Response Schema

```json
{
  "message_id": "msg_20260520_SA_to_FA_001",
  "in_reply_to": "msg_20260520_FA_to_SA_001",
  "from": "scout_agent",
  "to": "fleet_agent",
  "status": "complete",
  "result": {
    "sites_found": 23,
    "sites_qualifying": 20,
    "top_site": {
      "site_id": "IND-001",
      "score": 78,
      "exit": "I-65 Exit 130",
      "parcel_acres": 15,
      "estimated_land_cost": 12000000
    },
    "adr_draft_path": "content/bask/adr/draft-0022-ind-001-option.md"
  },
  "audit_log_id": "audit_20260520_001",
  "tokens_used": 4821,
  "cost_usd": 0.14
}
```

## Task Types and Routing

The Fleet Agent maintains a routing table mapping task types to agents:

| Task Type | Primary Agent | Secondary Agent | Human Required |
|-----------|--------------|-----------------|----------------|
| `site_prospect` | Scout Agent | — | Score ≥ 65 gate |
| `site_design` | Design Agent | Scout Agent (data) | Vendor selection > $100K |
| `procurement` | Procurement Agent | Finance Agent | PO > $500K |
| `ops_monitor` | Ops Agent | Maintenance Agent | Escalation > 30 min |
| `maintenance` | Maintenance Agent | Procurement Agent | Work order > $10K |
| `presale_lead` | Sales Agent | — | Investment agreement signing |
| `marketing_campaign` | Marketing Agent | Sales Agent | Spend > $10K/week |
| `financial_report` | Finance Agent | — | Revenue share > $25K |
| `compliance_filing` | Finance Agent | — | All filings |

## Priority Levels

| Priority | Description | Response SLA | Example |
|----------|-------------|-------------|---------|
| CRITICAL | Site down, safety risk | < 5 min | Battery thermal runaway |
| HIGH | Revenue impact > $10K | < 1 hour | Charger cluster offline |
| NORMAL | Standard operations | < 4 hours | Scheduled maintenance |
| LOW | Background processing | < 24 hours | Weekly marketing report |
| BATCH | Bulk non-urgent | < 72 hours | Monthly reconciliation |

CRITICAL tasks bypass the message queue and invoke agents directly via emergency webhook. The Fleet Agent is notified after the fact.

## Audit Trail

Every agent action is recorded in a permanent audit log. The log drives three downstream uses:

1. **ADR auto-drafting:** Significant decisions (site rejected, vendor selected, option exercised) trigger ADR draft creation in `content/bask/adr/`
2. **Finance billing:** Agent time is billed to the consuming entity based on `tokens_used` + overhead
3. **Compliance documentation:** All automated financial actions (revenue share distributions, wire transfers) are logged with timestamps for regulatory audit

```
/var/log/bask/
├── fleet/            — Fleet Agent routing log (all inter-agent messages)
├── scout/            — Site scoring, pipeline transitions
├── design/           — RFP activity, vendor scoring
├── procurement/      — PO issuance, shipment tracking
├── ops/              — Site telemetry, anomaly events, commands issued
├── maintenance/      — Tickets, dispatch, parts orders
├── sales/            — Lead scoring, investment agreements, closed deals
├── marketing/        — Campaign creation, spend, performance
└── finance/          — Reconciliation, distributions, filings
```

Logs are written to Cloudflare R2 (S3-compatible object storage) with 7-year retention. Each log entry is structured JSON — queryable via Cloudflare Analytics Engine.

## Escalation Protocol

When an agent cannot resolve a task autonomously, it escalates through a defined chain:

```mermaid
graph TD
    AG["Agent detects issue"]
    PEER["Can peer agent resolve?\n(e.g., Ops → Maintenance)"]
    FLEET["Fleet Agent can override?"]
    HUMAN["Human notification\n(email + SMS)"]
    EMERGENCY["Emergency Protocol\n(call + physical dispatch)"]

    AG -->|No| PEER
    PEER -->|No| FLEET
    FLEET -->|No| HUMAN
    HUMAN -->|No response in 30 min| EMERGENCY
```

**Human notification channels:**
1. Primary: Email to boutwell.international@gmail.com
2. Secondary: SMS to registered Boutwell Holdings emergency contact
3. Tertiary: Slack/Teams webhook to Bask Operations channel

**Emergency protocol:** If human is unreachable within 30 minutes of CRITICAL alert:
- Ops Agent executes safe shutdown of affected charger bank
- BESS isolated from load
- Local emergency services notified if physical safety risk
- All actions logged and reported to Fleet Agent on reconnection

## Bask Agent SDK — Implementation Notes

All agents extend `BaskAgent` (from `tools/bask_agents/agent_base.py`):

```python
class BaskAgent(ABC):
    def __init__(self, agent_name: str, model: str, billing_entity: str):
        self.agent_name = agent_name
        self.client = anthropic.Anthropic()
        self.model = model
        self.billing_entity = billing_entity
        self._audit_records: list[AuditRecord] = []

    @abstractmethod
    def run(self, task: dict) -> dict:
        """Execute the agent's primary task and return structured result."""

    def _call(self, messages: list, tools: list | None = None) -> dict:
        """Wraps Anthropic API call with retry, cost tracking, and audit logging."""

    def _log(self, action: str, details: dict, decision_type: str = "OPERATIONAL"):
        """Logs every agent action to audit trail."""

    def export_adr_stubs(self, output_dir: str) -> list[str]:
        """Exports CRITICAL decision records as MADR-format ADR files."""
```

**Deployment:** Each agent runs as a Cloudflare Worker (TypeScript wrapper calling Python agent via internal API) or as a standalone Python process on a Cloudflare VM. High-frequency agents (Ops Monitor, Maintenance) run as persistent Workers with Durable Objects for state.

## Cost Model

Agent compute is billed to consuming entities at cost + 40% margin (Bask AI Services LLC):

| Agent | Primary Cost | Billed To | Rate |
|-------|-------------|-----------|------|
| Scout Agent | LLM tokens + API calls | Bask Capital | $50/site report |
| Design Agent | LLM tokens + design hours | Bask Energy | $2,000/design pkg |
| Procurement Agent | LLM tokens + API calls | Bask Energy | 1% of procurement value |
| Ops Monitor | LLM tokens + telemetry storage | Bask Energy | $500/site/month |
| Maintenance Agent | LLM tokens + dispatch | Bask Energy | $300/site/month |
| Sales Agent | LLM tokens + CRM APIs | Bask Capital | $2,000/campaign |
| Marketing Agent | LLM tokens + ad APIs | Bask Capital | $3,000/campaign |
| Finance Agent | LLM tokens + accounting APIs | All entities | $200/site/month |

**At 2,000 sites:** Total AI services billing ≈ $12M/year to operating entities → $12M revenue to Bask AI Services LLC → distributions to Boutwell Family Trust.
