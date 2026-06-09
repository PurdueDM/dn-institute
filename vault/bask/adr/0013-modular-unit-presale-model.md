---
aliases:
- 'ADR-0013: Modular Unit Pre-Sale Model'
- ADR-0013
date: '2026-05-20'
deciders:
- Bask Capital LLC
- Boutwell Family Trust
status: accepted
tags:
- presale
- modular
- units
- funding
- triggers
- bask
- adr
title: 'ADR-0013: Modular Unit Pre-Sale Model'
---


## Context and Problem Statement

Selling a whole site ($15M–$90M) upfront is not feasible for early sales. The business needs a way to start selling immediately and use those sales to fund sequential stages — like a resort that opens 1 building and adds more as sales expand, or a condo developer that breaks ground when 50% pre-sold.

## Decision Outcome

**Sell individual charger stalls (with proportional infrastructure shares), not whole sites.**

### Funding Trigger Milestones

| Units Sold | Trigger | Action |
|------------|---------|--------|
| 1 | Option exercised on land parcel | $25K–$100K deposit paid to landowner; design RFP issued |
| 5 | Land purchase or lease signed | Boutwell Holdings sub-LLC formed; land purchase closes |
| 10 | Procurement begins | Equipment purchase orders placed (60-week lead time for MCS) |
| 15 | Construction financing closes | Lender draws on pre-sale escrow; construction start |
| 20 (full site) | Site construction starts | 18-month build timeline begins |

### Unit Types Sold

| Unit | Includes | Pre-Sale Price | Min. Entry |
|------|----------|----------------|------------|
| Bask Charge Token (Product A) | 1 MWh capacity right — use or trade | $150–$250 | $1,500 (10 tokens) |
| Level 2 Stall (Product B) | 22kW stall + infra share + 30% rev share | $18K–$25K | $18K |
| Rapid DC Stall (Product B) | 150kW stall + infra share + 30% rev share | $85K–$120K | $85K |
| MCS Stall (Product B) | 500kW stall + infra share + 30% rev share | $350K–$500K | $350K |
| Data Center Unit (Product B) | 1 rack + power + cooling + 30% rev share | $40K–$80K | $40K |

### Escrow Protection

All pre-sale proceeds held in escrow with a licensed escrow agent (not Bask Capital). Released to Boutwell Holdings at each milestone. If milestone not reached within 24 months: full refund + 6% annual return.

### Proportional Infrastructure Share

"Infrastructure share" in each unit includes:
- Pro-rata solar array capacity
- Pro-rata battery storage
- Pro-rata civil and electrical infrastructure
- Pro-rata land amortization (paid as annual fee)

Infrastructure share is not a transferable asset — it is embedded in the stall right. If stall is sold, infrastructure share transfers with it.

## Links

- Related ADR: [[ADR-0014: Land Ownership Model — The McDonald's Method|ADR-0014 — Land Model]]
- Related ADR: [[ADR-0015: Go-To-Market Strategy and Pricing|ADR-0015 — Pricing]]
- Related ADR: [[ADR-0003: Regulatory Strategy|ADR-0003 — Regulatory Strategy]]
