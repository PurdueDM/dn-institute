---
aliases:
- Architecture Decision Records
date: '2026-05-20'
description: Every major decision made in the Bask Platform journey, documented for
  full traceability.
tags:
- bask
- adr
title: Architecture Decision Records
---


All significant decisions are recorded here using the MADR (Markdown Architectural Decision Records) format. This is the permanent journey log — from day one to scale.

## ADR Register

| ADR | Title | Status | Date |
|-----|-------|--------|------|
| [[ADR-0001: RWA Token Standard Selection|0001]] | RWA Token Standard (ERC-1155) | accepted | 2026-05-20 |
| [[ADR-0002: Blockchain Platform Selection|0002]] | Blockchain Platform (Polygon → Bask Chain) | accepted | 2026-05-20 |
| [[ADR-0003: Regulatory Strategy|0003]] | Regulatory Strategy (Reg D + Reg S + utility token) | accepted | 2026-05-20 |
| [[ADR-0004: Corporate Entity Structure|0004]] | Corporate Entity Structure | accepted | 2026-05-20 |
| [[ADR-0005: Battery Storage Sizing Methodology|0005]] | Battery Storage Sizing (5-day autonomy) | accepted | 2026-05-20 |
| [[ADR-0006: Marketplace Architecture|0006]] | Marketplace Architecture (hybrid off-chain + on-chain) | accepted | 2026-05-20 |
| [[ADR-0007: Agentic AI Framework|0007]] | Agentic AI Framework | accepted | 2026-05-20 |
| [[ADR-0008: Revenue Share Model|0008]] | Revenue Share Model (30% to unit holders) | accepted | 2026-05-20 |
| [[ADR-0009: Site Designation Rules|0009]] | Site Designation Rules (EV vs Data Center) | accepted | 2026-05-20 |
| [[ADR-0010: Solar Sizing Methodology|0010]] | Solar Sizing Methodology | accepted | 2026-05-20 |
| [[ADR-0011: Flex-Point Exchange Rate Mechanism|0011]] | Flex-Point Exchange Rate Mechanism | accepted | 2026-05-20 |
| [[ADR-0012: Charging Tier Definitions|0012]] | Charging Tier Definitions | accepted | 2026-05-20 |
| [[ADR-0013: Modular Unit Pre-Sale Model|0013]] | Modular Unit Pre-Sale Model | accepted | 2026-05-20 |
| [[ADR-0014: Land Ownership Model — The McDonald's Method|0014]] | Land Ownership Model (McDonald's Method) | accepted | 2026-05-20 |
| [[ADR-0015: Go-To-Market Strategy and Pricing|0015]] | Go-To-Market and Pricing | accepted | 2026-05-20 |
| [[ADR-0016: Bask Node Mixed-Use Master Plan|0016]] | Bask Node Mixed-Use Master Plan | accepted | 2026-05-20 |
| [[ADR-0017: Network Rollout Strategy|0017]] | Network Rollout Strategy (2,000 / 4,000 sites) | accepted | 2026-05-20 |
| [[ADR-0018: FERC Jurisdiction and Off-Grid Operations|0018]] | FERC Jurisdiction and Off-Grid Operations | accepted | 2026-05-20 |
| [[ADR-0019: Global Token Offering Structure|0019]] | Global Token Offering Structure | accepted | 2026-05-20 |
| [[ADR-0020: Annual Fee Structure|0020]] | Annual Fee Structure | accepted | 2026-05-20 |
| [[ADR-0021: First Site Selection — IND-001 Indianapolis|0021]] | First Site Selection — IND-001 Indianapolis | accepted | 2026-05-20 |
| [[ADR-0022: Knowledge Vault — Obsidian Mindpalace|0022]] | Knowledge Vault — Obsidian Mindpalace | accepted | 2026-06-10 |

## How to Add a New ADR

```bash
hugo new bask/adr/XXXX-title-of-decision.md --kind adr
```

Every decision affecting the platform, business structure, technology, or operations should be recorded here before implementation begins.
