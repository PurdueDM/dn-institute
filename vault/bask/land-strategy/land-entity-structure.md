---
aliases:
- Land Entity Structure
date: '2026-05-20'
description: Per-site Wyoming LLC structure under Boutwell Holdings — legal mechanics,
  protection rationale, and formation process.
tags:
- bask
- land-strategy
title: Land Entity Structure
---


## One LLC Per Parcel

Every Bask land parcel is held in a separate Wyoming LLC, wholly owned by Boutwell Holdings LLC. This is not administrative overhead — it is the legal foundation of the family's asset protection strategy.

```mermaid
graph TD
    BFT["Boutwell Family Trust"]
    BH["Boutwell Holdings LLC\n(Wyoming)"]
    IND001["Bask IND-001 Land LLC\n(Wyoming — 15 acres, Exit 130 IN)"]
    CHI001["Bask CHI-001 Land LLC\n(Wyoming — 12 acres, I-80 IL)"]
    LAX001["Bask LAX-001 Land LLC\n(Wyoming — 8 acres, I-10 CA)"]
    DOTS["... 1,997 more site LLCs"]

    BFT --> BH
    BH --> IND001
    BH --> CHI001
    BH --> LAX001
    BH --> DOTS
```

## Why Wyoming

Wyoming LLC law is the strongest asset protection jurisdiction in the United States:

| Feature | Wyoming | Delaware | Nevada | Florida |
|---------|---------|----------|--------|---------|
| Charging order as sole remedy | ✅ Statutory | ⚠ Case law | ✅ Statutory | ⚠ Limited |
| No public member disclosure | ✅ | ❌ | ✅ | ❌ |
| No state income tax | ✅ | ❌ | ✅ | ✅ |
| Annual fee | $52 | $300 | $350 | $138 |
| Single-member LLC protection | ✅ Strong | ⚠ Varies | ✅ Strong | ⚠ Varies |

**Charging order as sole remedy** is the critical protection: if a creditor of Boutwell Holdings LLC (or even of an individual family member) tries to seize assets, Wyoming law limits them to a "charging order" — the right to receive any future distributions from the LLC. They **cannot** force a sale of LLC assets, foreclose on the LLC interest, or take management control.

Result: A creditor of Bask Energy LLC cannot seize the land in Bask IND-001 Land LLC. Each parcel is a separate legal island.

## Liability Isolation: Why One LLC Per Site

**Scenario without site LLCs:**  
Bask IND-001 and Bask CHI-006 both held by a single "Bask Land Portfolio LLC." A contractor is injured at IND-001 and wins a $50M judgment. That judgment can potentially reach all assets of Bask Land Portfolio LLC — including the Chicago parcel.

**Scenario with site LLCs:**  
Same injury. The judgment is against Bask IND-001 Land LLC only. Bask CHI-006 Land LLC is a separate legal entity. The Chicago parcel is untouchable.

**Cost of this protection:** $52/year in Wyoming annual fees + one additional tax return per site. For the protection of a $12M land parcel, this is the cheapest insurance available.

## Formation Process (Per Site)

### Step 1 — Entity Formation (Automated by Bask Tech LLC)

When Scout Agent recommends a site and it reaches Stage 1 (option negotiation), Bask Tech LLC's automated entity formation tool:
1. Files Articles of Organization with Wyoming Secretary of State online
2. Registers the entity under the name format: `Bask [SiteID] Land LLC`
3. Obtains EIN from IRS (online, same day)
4. Drafts single-member Operating Agreement (Boutwell Holdings as sole member)
5. Opens business bank account (Relay or Mercury — API-accessible, integrates with finance agent)

**Timeline:** 24–48 hours. Cost: ~$100 in filing fees.

### Step 2 — Operating Agreement

Each Land LLC's Operating Agreement specifies:
- Sole member: Boutwell Holdings LLC
- Manager: Boutwell Holdings LLC (member-managed)
- Purpose: Acquire, hold, and lease real property for Bask Node sites
- Distribution policy: All distributions passed through to Boutwell Holdings
- Transfer restrictions: Interest may not be transferred without Boutwell Holdings approval (preventing forced sale)

### Step 3 — Land Acquisition

At Milestone 2 (5 units sold), the Land LLC closes on the parcel:
- Title taken in name of `Bask [SiteID] Land LLC`
- Title insurance purchased naming the Land LLC as insured
- Environmental indemnities run to the Land LLC

### Step 4 — Ground Lease

Simultaneously at closing, the Land LLC executes a Ground Lease with Bask Energy LLC (or Bask Data Centers LLC for DC-designated sites):
- **Term:** 25 years, with 2× 10-year renewal options
- **Base rent:** Market rate for highway commercial land (documented by MAI appraisal)
- **Escalation:** CPI annually, capped at 3%/year; market rate reset every 5 years
- **Permitted use:** Bask Node operations as described in site permit
- **Sublease:** Tenant may sublease to Bask AI Services or Bask Resorts for compatible uses
- **Default:** 30-day cure period; Land LLC may terminate and reclaim possession on default

### Step 5 — Mortgage (if leveraged)

If Boutwell Holdings uses a mortgage to fund the land purchase:
- Mortgage is placed on `Bask [SiteID] Land LLC` assets only
- Lender has no recourse to other site LLCs or to Boutwell Holdings
- Preferred: individual site financing (non-cross-collateralized) to prevent one site's default affecting others

## Management at Scale

At 2,000 sites, Boutwell Holdings will have 2,000 Wyoming LLCs. This sounds complex but is manageable:

- **Formation:** Automated by Bask Tech LLC entity formation API
- **Compliance:** Wyoming requires only annual report + $52 fee — automated payment via Bask Finance Agent
- **Tax:** Each LLC is a disregarded entity for federal tax (single-member LLC) — consolidated on Boutwell Holdings' return
- **Accounting:** All rent flows consolidated into Boutwell Holdings' books — one P&L for the family

The Finance Agent monitors all 2,000 LLCs for compliance deadlines, files annual reports automatically, and flags any that need human attention.
