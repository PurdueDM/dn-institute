---
title: "ADR-0020: Annual Fee Structure"
date: 2026-05-20
status: "accepted"
deciders: ["Bask Capital LLC", "Boutwell Holdings LLC"]
consulted: ["CPA / Tax Advisor (pending)"]
informed: ["Unit holders (prospective)", "All entities"]
tags: ["fees", "cashflow", "land-rent", "annual", "economics"]
mermaid: false
---

## Context and Problem Statement

Unit holders (Product B) need to understand the full cost of ownership beyond the pre-sale purchase price. Boutwell Holdings and all operating entities need predictable revenue streams from day 1. The fee structure must generate family cashflow from the moment a site is funded, not just when it opens.

## Decision Outcome

### Annual Fee Stack Per MCS Stall (Flagship Node)

| Fee | Amount/Year | Paid To | Starts |
|-----|-------------|---------|--------|
| Land lease | $20,000 | Bask [SiteID] Land LLC → Boutwell Holdings | At land purchase |
| Operations & maintenance | $15,000 | Bask Energy LLC | At site open |
| Platform / asset management | 2% of gross revenue | Bask Capital LLC | At site open |
| AI services | Included in O&M above (billed by Bask AI Services LLC to Bask Energy LLC) | — | — |
| **Total annual fees** | **~$35,000 + 2% of gross** | — | — |

At 35% utilization and $839K gross annual revenue per MCS stall:
- 2% platform fee = $16,780
- Total annual fees = ~$51,780
- Unit holder's NET: $146,000 revenue share − $51,780 fees = **$94,220/year net**
- At $450K pre-sale: **20.9% net yield Year 1** (improving as utilization grows)

### Fee Collection Mechanism

Fees are invoiced quarterly to unit holders' registered address and/or deducted from revenue share payments on-chain via `BaskRevenueShare.sol`. Non-payment: 30-day cure period, then Bask Energy LLC may operate the stall for its own account until fees are current.

### Fee Escalation

All fees escalate at CPI annually (capped at 3%/year). Land lease escalation is separate: tied to appraised land value review every 5 years.

### Land Lease During Construction (Pre-Revenue)

During construction (before site opens), unit holders pay the land lease fee only ($20K/year). O&M and platform fees begin at site opening. This ensures Boutwell Holdings cash-flows the land immediately after purchase.

### Boutwell Family Revenue Summary (100-site Flagship portfolio at maturity)

```
Land lease: 100 sites × 20 stalls × $20K/stall = $40M/year
O&M margin: 100 sites × 20 stalls × $15K × 15% margin = $4.5M/year
Platform fee: 100 sites × $12M avg gross × 2% = $24M/year
AI Services: ~$3M/year (estimated)
Bask Energy 70% retained: 100 sites × $12M × 70% = $840M/year (mostly reinvested)
─────────────────────────────────────────────────────────────
Family cashflow (conservative): $71.5M+/year by Year 3
```

## Links

- Related ADR: [ADR-0008 — Revenue Share](../0008-revenue-share-model/)
- Related ADR: [ADR-0014 — Land Model](../0014-land-ownership-model/)
- Related ADR: [ADR-0013 — Modular Pre-Sale](../0013-modular-unit-presale-model/)
