---
aliases:
- Annual Fee Structure
date: '2026-05-20'
description: Six revenue layers flowing to the Boutwell family ecosystem from every
  Bask Node, from day 1.
tags:
- bask
- go-to-market
title: Annual Fee Structure
---


## Six-Layer Revenue Stack

Every Bask Node generates revenue for the Boutwell family ecosystem through six distinct layers, each flowing to a different entity. This is the McDonald's method in full operation.

```mermaid
graph LR
    UH["Unit Holders\n(pay annual fees)"]
    BE["Bask Energy LLC"]
    SiteLLC["Bask [SiteID] Land LLC"]
    BH["Boutwell Holdings LLC"]
    BAI["Bask AI Services LLC"]
    BCapital["Bask Capital LLC"]
    BTech["Bask Tech LLC"]
    BFT["Boutwell Family Trust"]

    UH -->|"Annual fees"| BE
    BE -->|"30% revenue share"| UH
    BE -->|"Ground lease"| SiteLLC
    SiteLLC -->|"Net rent"| BH
    BE -->|"AI services fee"| BAI
    BE -->|"Platform fee"| BCapital
    BTech -->|"Marketplace fee (2.5%)"| BTech
    BH -->|"Distributions"| BFT
    BAI -->|"Distributions"| BFT
    BCapital -->|"Distributions"| BFT
    BTech -->|"Distributions"| BFT
```

## Layer-by-Layer Breakdown

### Layer 1 — Land Appreciation (Boutwell Holdings → Family Trust)

**Starts:** Immediately at parcel acquisition  
**Amount:** Market-driven (highway commercial land appreciates 5–8%/year historically)  
**Entity:** Boutwell Holdings LLC (Wyoming sub-LLC per site)

Land purchased at $800K–$2M/acre. At 2,000 sites × 10 acres avg × $1.2M/acre = **$24B in land assets** at full network scale. Even at 5% appreciation, that's $1.2B/year in unrealized gains — all owned by the Boutwell family trust. This layer requires zero ongoing work.

### Layer 2 — Ground Lease (Land LLC → Boutwell Holdings)

**Starts:** When Boutwell Holdings exercises the land purchase option (Milestone 2: 5 units sold)  
**Amount:** Market rate for highway commercial land in the relevant MSA  
**Entity:** Bask [SiteID] Land LLC (Wyoming) → Boutwell Holdings LLC

Example: IND-001 (15 acres, Boone County IN):
- Market ground lease rate: ~$25,000–$35,000/acre/year for highway commercial
- Annual lease: 15 acres × $28,000 = $420,000/year
- Per MCS stall (Phase 1, 3 stalls): $140,000/stall/year
- Per MCS stall (Flagship, 20 stalls): $21,000/stall/year

### Layer 3 — Asset Management Fee (Bask Capital LLC)

**Starts:** At site opening  
**Amount:** 2% of gross site revenue per year  
**Entity:** Bask Capital LLC → Boutwell Holdings

For a Flagship Node at $12M gross/year: 2% = **$240,000/year per site**.
At 100 Flagship sites: $24M/year from management fees alone.

### Layer 4 — Operations Margin (Bask Energy LLC)

**Starts:** At site opening  
**Amount:** 70% of gross revenue minus operating expenses  
**Entity:** Bask Energy LLC → Boutwell Holdings

Gross revenue: $12M/year (Flagship)  
Less: OpEx (power, maintenance, staffing, insurance): ~$2.5M/year  
Less: ground lease: $420K  
Less: AI services: $600K  
Less: platform fee: $240K  
**Net retained by Bask Energy:** $8.24M/year (largely reinvested into new sites)

### Layer 5 — Revenue Share to Unit Holders (BaskRevenueShare.sol)

**Starts:** At site opening, paid quarterly on-chain  
**Amount:** 30% of gross charging revenue  
**Entity:** Distributed to Product B token holders via smart contract

This is the return TO investors — not to the Boutwell family. It is the cost of capital that funded construction and the ongoing incentive for token holders.

### Layer 6 — AI Services Fee (Bask AI Services LLC)

**Starts:** From day 1 (even pre-construction, Scout Agent billed to Bask Capital)  
**Amount:** Cost + 40% margin on all AI compute, agent time, and platform services  
**Entity:** Bask AI Services LLC → Boutwell Holdings

Billing examples:
- Scout Agent run on new corridor: $50/report
- Operations Monitor (continuous): $500/site/month
- Sales Agent (token pre-sale campaign): $2,000/campaign
- Monthly site reporting: $200/site

At 100 sites: ~$600K/year in AI services billing. At 2,000 sites: ~$12M/year.

## Pre-Operations Cashflow (Construction Phase)

The family earns from the day the land is purchased — not just when the chargers open:

| Day | Event | Cashflow to Family |
|-----|-------|--------------------|
| Day 0 | Option signed ($25K–$100K deposit) | $0 (deposit goes to seller) |
| Day 30 | Land purchase closes (Milestone 2) | Ground lease begins accruing |
| Day 60 | Design starts | AI Services bills design coordination to Bask Energy |
| Day 90 | Equipment ordered | Procurement Agent billing begins |
| Day 180 | Construction starts | AI Services construction monitoring billing |
| Day 540 | Site opens | Full 6-layer revenue stack activated |

## 100-Site Portfolio Projection (Flagship, Year 3)

| Layer | Annual Amount | Entity |
|-------|--------------|--------|
| Land appreciation (5%) | $1.2B (unrealized) | Boutwell Holdings |
| Ground lease revenue | $42M | Boutwell Holdings |
| Asset management fee | $24M | Bask Capital LLC |
| Bask Energy net retained | $824M (reinvested) | Bask Energy LLC |
| AI services fee | $6M | Bask AI Services LLC |
| Marketplace fee (2.5%) | $8M | Bask Tech LLC |
| **Cash to family (conservative)** | **$80M+/year** | Boutwell Family Trust |

The $824M retained by Bask Energy is largely reinvested into new site land options and construction — compounding the network and land portfolio.
