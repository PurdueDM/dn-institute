---
aliases:
- 'ADR-0015: Go-To-Market Strategy and Pricing'
- ADR-0015
date: '2026-05-20'
deciders:
- Bask Capital LLC
- Boutwell Family Trust
status: accepted
tags:
- go-to-market
- pricing
- hormozi
- funnel
- sales
- bask
- adr
title: 'ADR-0015: Go-To-Market Strategy and Pricing'
---


## Context and Problem Statement

The business must achieve positive cashflow from day 1 by pre-selling units before construction. This requires a compelling offer, a scalable sales funnel, and pricing that covers land, construction, operations, and returns to unit holders — while remaining attractive to buyers.

## Decision Outcome

### The Grand Slam Offer (Hormozi Framework)

| Element | Bask Implementation |
|---------|-------------------|
| Dream outcome | Own a piece of America's EV charging backbone. Passive income from every truck that charges. |
| Perceived likelihood | MCS standard mandated by DOT for truck stops by 2030. Lilly LEAP alone = 10,000 workers + hundreds of supply chain trucks daily. |
| Time to value | Revenue begins when site goes live (~18 months). Charge Tokens usable at ANY Bask site from Day 1. |
| Effort/sacrifice | Zero. Bask handles everything: find, build, operate, maintain. You just own the stall. |
| Guarantee | If site doesn't break ground within 24 months of funding target: full refund + 6% annual return. |

### Pricing Model (All-In, Including Land Amortization)

**Bask Charge Token (Product A — mass market):**
- Price: $200/MWh
- Minimum: 10 tokens = $2,000
- Value prop: Below retail rate ($550/MWh). Lock in today's price for tomorrow's charging. Use or trade.
- Regulation: Utility token (NOT a security — see ADR-0003)

**MCS Power Share Stall (Product B — accredited investors):**
- Pre-sale price: $450K per stall
- Breakdown: ~$250K equipment + ~$100K infra share + ~$100K land amortization
- Annual fee: ~$35K/year (land rent $20K + O&M $15K)
- Gross annual yield at 35% utilization: ~$146K/year (32% gross yield on pre-sale price)
- 10-year simple payback; strong IRR for the asset class

### 3-Tier Sales Funnel

```
AWARENESS
  Content: "The $26B EV charging gap — who will own it?" (LinkedIn, YouTube, PR)
  Paid: Meta/Google targeting: commercial real estate investors, trucking executives, fleet operators

LEAD MAGNET (free)
  "Bask Site Report": enter zip code → receive projected charging revenue for nearest I-65 site
  Generates warm lead database; qualifying question reveals accreditation status

FRONTEND ($500 deposit — refundable)
  "Reserve your spot" — secures a stall in the next site near the buyer's location
  Creates scarcity signal; builds pipeline before sites are announced

CORE OFFER ($2K–$120K, Charge Tokens + smaller stalls)
  Bask Charge Tokens (Product A, non-accredited)
  Level 2 and Rapid DC stalls (Product B, accredited)

BACKEND ($350K–$500K, MCS stall or full data center unit)
  Direct sales: financial advisors, family offices, fleet operators
  Minimum ticket self-selects qualified buyers
```

### Sales Channels

1. **Direct digital** — Meta/Google → funnel
2. **Financial advisor channel** — RIAs selling RWA alternatives
3. **Fleet operators** — trucking companies who want pre-built, guaranteed stalls
4. **Family offices / RE funds** — full site packages as alternative asset
5. **Reg CF crowdfunding** — community ownership for first sites (Wefunder/Republic)

## Links

- Related ADR: [[ADR-0013: Modular Unit Pre-Sale Model|ADR-0013 — Modular Pre-Sale]]
- Related ADR: [[ADR-0008: Revenue Share Model|ADR-0008 — Revenue Share]]
- Related ADR: [[ADR-0003: Regulatory Strategy|ADR-0003 — Regulatory]]
