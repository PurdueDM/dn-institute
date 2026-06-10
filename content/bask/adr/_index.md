---
title: "Architecture Decision Records"
date: 2026-05-20
description: "Every major decision made in the Bask Platform journey, documented for full traceability."
---

All significant decisions are recorded here using the MADR (Markdown Architectural Decision Records) format. This is the permanent journey log — from day one to scale.

## ADR Register

| ADR | Title | Status | Date |
|-----|-------|--------|------|
| [0001](0001-rwa-token-standard/) | RWA Token Standard (ERC-1155) | accepted | 2026-05-20 |
| [0002](0002-blockchain-platform/) | Blockchain Platform (Polygon → Bask Chain) | accepted | 2026-05-20 |
| [0003](0003-regulatory-strategy/) | Regulatory Strategy (Reg D + Reg S + utility token) | accepted | 2026-05-20 |
| [0004](0004-corporate-structure/) | Corporate Entity Structure | accepted | 2026-05-20 |
| [0005](0005-battery-storage-sizing/) | Battery Storage Sizing (5-day autonomy) | accepted | 2026-05-20 |
| [0006](0006-marketplace-architecture/) | Marketplace Architecture (hybrid off-chain + on-chain) | accepted | 2026-05-20 |
| [0007](0007-agentic-ai-framework/) | Agentic AI Framework | accepted | 2026-05-20 |
| [0008](0008-revenue-share-model/) | Revenue Share Model (30% to unit holders) | accepted | 2026-05-20 |
| [0009](0009-site-designation-rules/) | Site Designation Rules (EV vs Data Center) | accepted | 2026-05-20 |
| [0010](0010-solar-sizing-methodology/) | Solar Sizing Methodology | accepted | 2026-05-20 |
| [0011](0011-flex-point-exchange-rate/) | Flex-Point Exchange Rate Mechanism | accepted | 2026-05-20 |
| [0012](0012-charging-tier-definitions/) | Charging Tier Definitions | accepted | 2026-05-20 |
| [0013](0013-modular-unit-presale-model/) | Modular Unit Pre-Sale Model | accepted | 2026-05-20 |
| [0014](0014-land-ownership-model/) | Land Ownership Model (McDonald's Method) | accepted | 2026-05-20 |
| [0015](0015-go-to-market-and-pricing/) | Go-To-Market and Pricing | accepted | 2026-05-20 |
| [0016](0016-bask-node-mixed-use-plan/) | Bask Node Mixed-Use Master Plan | accepted | 2026-05-20 |
| [0017](0017-network-rollout-strategy/) | Network Rollout Strategy (2,000 / 4,000 sites) | accepted | 2026-05-20 |
| [0018](0018-ferc-off-grid-jurisdiction/) | FERC Jurisdiction and Off-Grid Operations | accepted | 2026-05-20 |
| [0019](0019-global-token-offering-structure/) | Global Token Offering Structure | accepted | 2026-05-20 |
| [0020](0020-annual-fee-structure/) | Annual Fee Structure | accepted | 2026-05-20 |
| [0021](0021-first-site-ind-001/) | First Site Selection — IND-001 Indianapolis | accepted | 2026-05-20 |
| [0022](0022-knowledge-vault-mindpalace/) | Knowledge Vault — Obsidian Mindpalace | accepted | 2026-06-10 |

## How to Add a New ADR

```bash
hugo new bask/adr/XXXX-title-of-decision.md --kind adr
```

Every decision affecting the platform, business structure, technology, or operations should be recorded here before implementation begins.
