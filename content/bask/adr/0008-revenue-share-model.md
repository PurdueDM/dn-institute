---
title: "ADR-0008: Revenue Share Model"
date: 2026-05-20
status: "accepted"
deciders: ["Bask Capital LLC", "Boutwell Family Trust"]
consulted: ["CPA / Tax Advisor (pending)", "Outside Counsel (pending)"]
informed: ["Token holders (prospective)"]
tags: ["revenue", "economics", "token", "cashflow"]
mermaid: false
---

## Context and Problem Statement

Unit holders (Product B / Power Share buyers) invest expecting a return. The revenue share model must be attractive enough to drive pre-sales while leaving sufficient margin for operations, land rent, AI services, and family cashflow.

## Decision Outcome

**30% of gross site charging revenue to unit holders, paid quarterly.**

### Revenue Waterfall Per Site

```
Gross Revenue (charging + DC hosting + L2)
  − Operating Expenses (power, maintenance, staffing)  ~25%
  − Land Rent to Boutwell Holdings LLC                 ~10%
  − AI Services fee (Bask AI Services LLC)              ~5%
  − Platform/asset mgmt fee (Bask Capital LLC)          ~2%
  ─────────────────────────────────────────────────────
  = Net Operating Revenue                              ~58%

  Of Net Operating Revenue:
    → 30% to unit holders (pro-rata by stall count)
    → 70% retained by Bask Energy / Data Centers LLC
```

### Per-Stall Economics (Flagship MCS Node at 35% Utilization)

```
Gross revenue per MCS stall/year:
  500 kW × 8,760 h × 0.35 utilization × $0.55/kWh = $839,070/year

After waterfall deductions (~42%):
  Net operating revenue per stall = ~$486,661/year

Unit holder's 30% share:
  $486,661 × 0.30 = $146,000/year per stall

At $350K–$500K pre-sale price:
  Gross yield = 29%–42% on pre-sale price (before taxes)
  This is the headline number for the Hormozi offer
```

### Payment Mechanism

Revenue share for Product B (Power Share) is distributed on-chain quarterly via `BaskRevenueShare.sol` — proportional to token holdings, no manual intervention. Smart contract pulls from site revenue oracle and distributes automatically.

## Links

- Related ADR: [ADR-0015 — Pricing Model](../0015-go-to-market-and-pricing/)
- Related ADR: [ADR-0020 — Annual Fee Structure](../0020-annual-fee-structure/)
