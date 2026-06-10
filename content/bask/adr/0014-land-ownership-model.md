---
title: "ADR-0014: Land Ownership Model — The McDonald's Method"
date: 2026-05-20
status: "accepted"
deciders: ["Boutwell Family Trust", "Boutwell Holdings LLC"]
consulted: ["CPA / Tax Advisor (pending)", "Real estate attorney (pending)"]
informed: ["All Bask entities"]
tags: ["land", "real-estate", "mcdonalds-model", "holdings", "cashflow"]
mermaid: true
---

## Context and Problem Statement

McDonald's Corporation is famously a real estate company disguised as a fast food chain — it owns the land beneath its franchisees and charges rent, generating perpetual cashflow regardless of hamburger prices. Bask applies the same model: the Boutwell family owns all land, operating entities lease from the family, and unit holders pay fees that include land rent. The family earns forever from the dirt.

## Decision Outcome

**Boutwell Holdings LLC acquires all land. Zero exceptions.**

### Money Flow

```mermaid
graph TD
    UH["Unit Holders\n(annual fees)"]
    BE["Bask Energy LLC\n(operating entity)"]
    BH["Boutwell Holdings LLC\n(land owner)"]
    SiteLLC["Bask [SiteID] Land LLC\n(sub-LLC per parcel)"]
    BFT["Boutwell Family Trust"]

    UH -->|"Annual fee (includes land rent)"| BE
    BE -->|"Ground lease payment"| SiteLLC
    SiteLLC -->|"Net rent"| BH
    BH -->|"Distributions"| BFT
```

### Land Acquisition Strategy

**"Next Door to Pilot/Flying J" model:**
- Identify highway exits where Pilot/Flying J/TA/Love's already draws heavy truck traffic
- Purchase the ADJACENT parcel (not on their land — no revenue share, no restrictions)
- Traffic is already proven; Bask captures the charging demand

**Stage-gated commitment:**

| Stage | Action | Cost |
|-------|--------|------|
| Option | Purchase option on parcel | $25K–$100K deposit |
| 5 units sold | Exercise option → close purchase | Land purchase price |
| Operations | Boutwell Holdings sub-LLC ground-leases to Bask Energy | Market rate rent |

**Ownership entity:** One Wyoming LLC per parcel (e.g., `Bask IND-001 Land LLC`), wholly owned by Boutwell Holdings LLC. Wyoming LLC: charging order as sole remedy, no state income tax, $52/year maintenance, no public member disclosure.

### Land Cost in Unit Pricing

Land acquisition cost is amortized into the unit pre-sale price and recovered as an annual land lease fee paid by unit holders:

```
Annual land fee per MCS stall = (Land cost × acres) / (Stalls × lease years)

Example (Flagship Node, $2M/acre, 5 acres, 20 stalls, 25yr lease):
  ($2M × 5) / (20 × 25) = $20,000/stall/year
```

This $20,000/year flows: Unit Holder → Bask Energy LLC → Bask [SiteID] Land LLC → Boutwell Holdings LLC → Boutwell Family Trust.

### Why This Works at Scale

- 2,000 sites × $10M average land value = $20B in land assets in Boutwell Holdings
- Land appreciates independently of EV charging technology evolution
- Even if EVs are replaced by a new technology in 2045, the land at I-65 Exit 130 is still worth more than it was purchased for
- Land cannot be seized by Bask Energy LLC creditors (held in separate LLC)

## Links

- Related ADR: [ADR-0004 — Corporate Structure](../0004-corporate-structure/)
- Related ADR: [ADR-0013 — Modular Pre-Sale](../0013-modular-unit-presale-model/)
- Related ADR: [ADR-0020 — Annual Fee Structure](../0020-annual-fee-structure/)
