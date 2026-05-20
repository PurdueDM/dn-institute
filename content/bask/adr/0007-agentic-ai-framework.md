---
title: "ADR-0007: Agentic AI Framework"
date: 2026-05-20
status: "accepted"
deciders: ["Bask AI Services LLC", "Bask Tech LLC"]
consulted: []
informed: ["All entities"]
tags: ["ai", "agents", "claude", "cloudflare", "automation"]
mermaid: true
---

## Context and Problem Statement

Every layer of the Bask business must operate autonomously at scale: 2,000+ sites cannot be managed by human staff alone. An agentic AI architecture is required that handles site prospecting, design coordination, procurement, operations, maintenance, sales, marketing, and finance — billing each entity at market rate through Bask AI Services LLC.

## Decision Outcome

**Claude-powered supervisor-agent mesh**, extending existing repo infrastructure (`anthropic ^0.25.1` already in `pyproject.toml`).

```mermaid
graph TD
    Supervisor["Fleet Supervisor Agent\n(orchestrates all domains)"]
    Scout["Scout Agent\n(site prospecting)"]
    Design["Design Agent\n(engineering coordination)"]
    Procure["Procurement Agent\n(vendor/equipment)"]
    Ops["Operations Agent\n(live monitoring)"]
    Maint["Maintenance Agent\n(preventive care)"]
    Sales["Sales Agent\n(token pre-sales)"]
    Marketing["Marketing Agent\n(content + campaigns)"]
    Finance["Finance Agent\n(accounting + compliance)"]

    Supervisor --> Scout
    Supervisor --> Design
    Supervisor --> Procure
    Supervisor --> Ops
    Supervisor --> Maint
    Supervisor --> Sales
    Supervisor --> Marketing
    Supervisor --> Finance
```

**Model selection:**
- Reasoning tasks (Scout, Design, Finance): `claude-sonnet-4-6`
- High-frequency ops (Operations, Maintenance alerts): `claude-haiku-4-5`
- Long-context analysis (legal review, full site reports): `claude-opus-4-7`

**Infrastructure:**
- Agent processes: Python (`tools/bask_agents/`) following existing tool patterns
- Persistent memory: Cloudflare Vectorize (extend existing similarity search infrastructure)
- Inter-agent messages: structured JSON, logged to Cloudflare D1
- Audit trail: every agent decision auto-drafted as an ADR stub for human review

**Billing model:** Bask AI Services LLC logs all agent compute costs per entity and invoices monthly. Rate: cost + 40% margin.

## Links

- Related: `tools/bask_agents/agent_base.py`
- Related: [ADR-0004 — Corporate Structure](../0004-corporate-structure/)
- Related: [Agentic Operations](../../agentic-ops/)
