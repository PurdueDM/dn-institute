---
title: "ADR-0004: Corporate Entity Structure"
date: 2026-05-20
status: "accepted"
deciders: ["Boutwell Family Trust"]
consulted: ["Outside Counsel (pending)", "CPA / Tax Advisor (pending)"]
informed: ["All Bask entities"]
tags: ["corporate", "structure", "trust", "holding", "liability"]
mermaid: true
---

## Context and Problem Statement

Multiple business activities (land ownership, EV charging, data centers, AI services, token sales, resorts) need to be operationally and legally separated to protect family wealth, isolate liability, enable independent financing, and create a clean internal service economy that monetizes the AI capability stack.

## Decision Drivers

- Boutwell family wealth must be protected from operating liabilities
- Each vertical must be separately financeable (investors, lenders, partners)
- Land must be held perpetually by the family regardless of what sits on top
- AI services must be a revenue-generating internal company (not a cost center)
- IRS transfer pricing rules require arm's-length pricing on inter-company transactions
- Each physical site needs its own LLC for bankruptcy remoteness

## Decision Outcome

### Entity Map

```mermaid
graph TD
    BFT["Boutwell Family Trust\n(owns all equity)"]
    BH["Boutwell Holdings LLC\n(asset protection, equity mgmt)"]
    BCapital["Bask Capital LLC\n(token issuance, investor relations)"]
    BEnergy["Bask Energy LLC\n(EV charging operations)"]
    BDC["Bask Data Centers LLC\n(data center operations)"]
    BResorts["Bask Resorts LLC\n(hospitality — Year 2)"]
    BAI["Bask AI Services LLC\n(agentic platform — bills all entities)"]
    BTech["Bask Tech LLC\n(software, smart contracts, marketplace)"]
    BFleet["Bask Fleet LLC\n(EVs, robots, autonomous workforce — Year 3)"]
    SiteLLC["Bask [SiteID] Land LLC\n(one per parcel — Boutwell Holdings sub)"]

    BFT --> BH
    BH --> BCapital
    BH --> BEnergy
    BH --> BDC
    BH --> BResorts
    BH --> BAI
    BH --> BTech
    BH --> BFleet
    BH --> SiteLLC

    BAI -->|"internal services (market rate)"| BEnergy
    BAI -->|"internal services (market rate)"| BDC
    BAI -->|"internal services (market rate)"| BCapital
    BAI -->|"internal services (market rate)"| BTech
    SiteLLC -->|"ground lease"| BEnergy
    SiteLLC -->|"ground lease"| BDC
```

### Entity Purposes

| Entity | Type | Purpose | Tax Treatment |
|--------|------|---------|---------------|
| Boutwell Family Trust | Revocable Trust | Holds all equity, estate planning | Pass-through |
| Boutwell Holdings LLC | Wyoming LLC | Asset protection, equity management | Pass-through |
| Bask Capital LLC | Delaware LLC | Token issuance, SEC compliance, Reg D | Pass-through |
| Bask Energy LLC | Delaware LLC | EV charging operations | Pass-through |
| Bask Data Centers LLC | Delaware LLC | Data center operations | Pass-through |
| Bask Resorts LLC | Delaware LLC | Hospitality (Year 2) | Pass-through |
| Bask AI Services LLC | Delaware LLC | Agentic platform, bills all entities | Pass-through |
| Bask Tech LLC | Delaware LLC | Software, contracts, marketplace | Pass-through |
| Bask Fleet LLC | Delaware LLC | Fleet / robotics (Year 3) | Pass-through |
| Bask [SiteID] Land LLC | Wyoming LLC (per site) | Owns land parcel, ground-leases to operators | Pass-through |

### Why Wyoming for Land LLCs

Wyoming LLCs offer: charging order as sole remedy (protects against creditors), no state income tax, minimal annual fees ($52/year), no public disclosure of members. Boutwell Holdings is the sole member of each site LLC.

### Inter-Company Pricing Principle

Bask AI Services LLC bills all sibling entities at arm's-length market rates (IRS Section 482). This is critical: if the AI company bills below market, the IRS may impute income. Rates must be documented annually in a Transfer Pricing Study.

### Positive Consequences

- Land LLCs ensure land can never be seized by an EV or data center creditor
- AI Services LLC creates a real revenue center from internal work
- Wyoming LLCs protect Boutwell Holdings from charging order attacks
- Each vertical can raise debt or equity independently

### Negative Consequences / Trade-offs

- 10+ entities require individual tax filings, registered agents, and annual reports
- Inter-company contracts and invoicing add administrative overhead
- Transfer pricing documentation requires CPA involvement annually

## Links

- Related ADR: [ADR-0014 — Land Ownership Model](../0014-land-ownership-model/)
- Detailed map: [Corporate Structure](../../corporate/structure/)
