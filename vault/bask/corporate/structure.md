---
aliases:
- Boutwell Family Corporate Structure
date: '2026-05-20'
tags:
- bask
- corporate
title: Boutwell Family Corporate Structure
---


## Entity Map

```mermaid
graph TD
    BFT["🏛 Boutwell Family Trust\n(owns all equity — estate planning)"]
    BH["🏢 Boutwell Holdings LLC\n(Wyoming — asset protection, equity mgmt)"]
    BCapital["💰 Bask Capital LLC\n(Delaware — token issuance, SEC compliance)"]
    BEnergy["⚡ Bask Energy LLC\n(Delaware — EV charging operations)"]
    BDC["🖥 Bask Data Centers LLC\n(Delaware — data center operations)"]
    BResorts["🏨 Bask Resorts LLC\n(Delaware — hospitality, Year 2)"]
    BAI["🤖 Bask AI Services LLC\n(Delaware — agentic platform, bills all entities)"]
    BTech["💻 Bask Tech LLC\n(Delaware — software, smart contracts, marketplace)"]
    BFleet["🚛 Bask Fleet LLC\n(Delaware — EVs, robots, Year 3)"]
    SiteLLC["🏗 Bask [SiteID] Land LLC\n(Wyoming, one per parcel)"]
    CaymanSPV["🌐 Bask Power Tokens International Ltd\n(Cayman Islands — global token issuance)"]

    BFT --> BH
    BH --> BCapital
    BH --> BEnergy
    BH --> BDC
    BH --> BResorts
    BH --> BAI
    BH --> BTech
    BH --> BFleet
    BH --> SiteLLC
    BCapital --> CaymanSPV

    BAI -->|"AI services (market rate)"| BEnergy
    BAI -->|"AI services (market rate)"| BDC
    BAI -->|"AI services (market rate)"| BCapital
    BAI -->|"AI services (market rate)"| BTech
    SiteLLC -->|"ground lease"| BEnergy
    SiteLLC -->|"ground lease"| BDC
```

## Entity Reference

| Entity | Type | State | Purpose |
|--------|------|-------|---------|
| Boutwell Family Trust | Revocable Trust | — | Holds all equity; estate planning vehicle |
| Boutwell Holdings LLC | LLC | Wyoming | Asset protection; holds all subsidiary equity and land LLCs |
| Bask Capital LLC | LLC | Delaware | Token issuance (Reg D); investor relations; SEC compliance; Cayman SPV parent |
| Bask Energy LLC | LLC | Delaware | EV charging operations; manages all EV Bask Nodes |
| Bask Data Centers LLC | LLC | Delaware | Data center rack hosting; manages DC components of Bask Nodes |
| Bask Resorts LLC | LLC | Delaware | Hospitality (Year 2+); hotel and amenity components |
| Bask AI Services LLC | LLC | Delaware | Agentic AI platform; bills all sibling entities at market rate |
| Bask Tech LLC | LLC | Delaware | Software development; smart contracts; Bask Marketplace |
| Bask Fleet LLC | LLC | Delaware | EV fleet, robots, autonomous workforce (Year 3+) |
| Bask [SiteID] Land LLC | LLC | Wyoming | One per land parcel; holds title; ground-leases to operators |
| Bask Power Tokens International Ltd | Ltd | Cayman Islands | Global token issuance; Reg S safe harbor for non-US buyers |

## Inter-Company Principles

### Land → Operations (Ground Lease)
Each site's land LLC (Wyoming) ground-leases the parcel to Bask Energy LLC and/or Bask Data Centers LLC. Market-rate lease. Annual CPI escalation. 25-year initial term with renewal options. All lease payments flow: Operating LLC → Land LLC → Boutwell Holdings LLC → Boutwell Family Trust.

### AI Services → All Entities (Internal Billing)
Bask AI Services LLC provides Scout Agent, Operations Agent, Sales Agent, and all other agentic services to sibling entities at documented market rates. This is not a cost allocation — it is a real services agreement subject to IRS Section 482 transfer pricing rules. Annual Transfer Pricing Study required.

### Cayman SPV → Bask Capital (IP License)
Bask Power Tokens International Ltd licenses brand, token technology, and platform IP from Bask Tech LLC at arm's length. Cayman entity issues tokens to non-US buyers; Bask Capital issues to US accredited investors.

## Wyoming LLC — Why It Matters for Land

Wyoming offers the strongest asset protection for land holding LLCs in the United States:
- **Charging order as sole remedy**: Creditors of a Wyoming LLC member can only get a charging order (future distributions), NOT a foreclosure or forced sale of LLC assets
- **No state income tax**
- **No public member disclosure**
- **$52/year maintenance fee**
- **Single-member LLCs respected** (not treated as disregarded for liability purposes)

Result: A creditor of Bask Energy LLC cannot seize the land owned by Bask IND-001 Land LLC (Wyoming). The land is permanently protected.
