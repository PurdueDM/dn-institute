---
aliases:
- Sales Funnel
date: '2026-05-20'
description: 3-tier Bask sales funnel from awareness through Charge Token purchase
  to MCS stall ownership.
tags:
- bask
- go-to-market
title: Sales Funnel
---


## Funnel Overview

```mermaid
graph TD
    AW["AWARENESS\nContent + Paid Ads"]
    LM["LEAD MAGNET\nFree Bask Site Report"]
    FE["FRONTEND\n$500 refundable deposit"]
    CO["CORE OFFER\n$2K–$120K tokens/stalls"]
    BE["BACKEND\n$348K+ MCS stalls"]
    FL["FLEET DIRECT\nFleet operator agreements"]

    AW --> LM --> FE --> CO --> BE
    AW --> FL
```

## Stage 1 — Awareness

**Goal:** Get in front of the right buyer before they know Bask exists.

**Target audiences:**

| Audience | Channel | Message |
|----------|---------|---------|
| Commercial RE investors | LinkedIn, Meta | "The $26B EV charging gap — who will own the stalls?" |
| Fleet operators (trucking) | Industry trade press, LinkedIn | "Your trucks will charge. Will you own the stall they charge at?" |
| Financial advisors (RIAs) | AdvisorHub, LinkedIn | "A new RWA asset class your clients can't get anywhere else" |
| High-net-worth individuals | Meta LAL from accredited investor lists | "Passive income from every truck that charges" |
| Tech / crypto early adopters | Twitter/X, crypto newsletters | "RWA tokens that represent real charging stalls at real sites" |

**Content pillars:**
1. Education: "How EV truck charging works and why there's a shortage"
2. Authority: "Why Indianapolis is the first domino" (Lilly LEAP angle)
3. Vision: "What a Bask Node looks like in 2030" (mixed-use node animations)
4. Social proof: Pre-sale milestone announcements, partner announcements
5. Behind-the-scenes: Site prospecting, Scout Agent output, power calculator results

## Stage 2 — Lead Magnet (Free)

**Product:** Bask Site Report

**Mechanic:** Visitor enters their zip code → Scout Agent runs automated analysis → personalized PDF delivered in 60 seconds showing:
- Nearest I-65/I-10/I-40 corridor exit with a Bask Node planned or prospected
- Projected annual truck volume at that exit
- Projected site gross revenue at 35% utilization
- Their potential revenue share at different investment levels
- Solar irradiance and autonomy specs for that location

**Why it works:**
- Zero friction (just a zip code)
- Immediate personalization makes the opportunity feel local and real
- Captures email + implicit accreditation question (investment amount shown)
- Scout Agent can generate 10,000 reports/day with zero marginal cost

**Qualifying question on report download form:**
> "How much are you looking to invest in energy infrastructure over the next 12 months?"
> ☐ Under $25,000 ☐ $25K–$100K ☐ $100K–$500K ☐ $500K+

This self-segments Product A (Charge Token) vs Product B (stall) buyers.

## Stage 3 — Frontend ($500 Refundable Deposit)

**Product:** "Reserve Your Spot" — site-specific priority position

**Mechanic:** After Site Report, call-to-action: "Reserve your priority position at [nearest site] for $500, fully refundable if the site doesn't launch."

**What they get:**
- Position number in the priority queue for their nearest site
- 10% early-bird discount locked in for any stall purchase within 90 days
- Invitation to the private Bask investor update call (monthly)
- First access to IND-001 pre-sale materials when released

**Why it works:**
- $500 is low enough that accredited investors don't hesitate
- Creates a real database of warm, committed buyers before the site is funded
- Scarcity signal: "312 people have reserved at IND-001. 18 stalls available."
- Refundable = zero risk objection eliminated

**Conversion target:** 15–25% of lead magnet downloads convert to $500 deposit

## Stage 4 — Core Offer ($2K–$120K)

**Two products at this stage:**

### Product A — Bask Charge Token ($2,000 minimum)
- 10 × $200 Bask Charge Tokens (10 MWh of capacity rights)
- Immediately useful — use at any open Bask site
- No accreditation required (utility token — see ADR-0003)
- Online checkout, instant mint on Polygon
- Upsell: "Add 50 more tokens for $10K and lock in today's rate for 5 years of charging"

### Product B — Smaller Stalls ($8.7K–$46.4K)
- Level 2 stall ($8.7K) or Rapid DC stall ($46.4K)
- Accredited investor verification required (3rd-party verifier, 48 hrs)
- Sales call with Bask Capital advisor for stalls above $25K
- Converts reserve deposits at 90-day deadline

**Sales sequence after deposit:**
- Day 1: Welcome email + investor deck
- Day 3: Video walkthrough of IND-001 site (drone footage + power calc results)
- Day 7: Invitation to monthly investor call
- Day 14: Personal outreach from Bask Capital sales agent (AI-drafted, human-reviewed)
- Day 30: "90-day early-bird window — 62 days remaining" urgency email
- Day 60: Final push + scarcity update (stalls remaining)
- Day 89: Last-chance call/email

## Stage 5 — Backend ($348K+ MCS Stall)

**This is not an online sale — it is a relationship sale.**

**Channels:**
- Financial advisor referrals (RIA channel, 1% referral fee)
- Direct outreach to fleet operators (trucking companies, logistics)
- Family office introductions via private investor networks
- Reg CF community raise for first 1–3 sites (Wefunder/Republic — any investor)
- Existing $500 depositors who answered "$500K+" on intake form

**Sales process:**
1. Bask Capital advisor call (AI Sales Agent drafts agenda, schedules, summarizes)
2. Investor deck + IND-001 pro forma (generated by site_financial_model.py)
3. Term sheet review + outside counsel coordination
4. Accreditation verification
5. Subscription agreement (DocuSign)
6. Wire to escrow (not to Bask — third-party escrow)
7. Token mint (Product B) + revenue share agreement signed
8. Welcome to IND-001 Stall Owner community

**Conversion target:** 5–10% of $500 depositors who answered "$500K+" convert to MCS stall

## Fleet Operator Direct Track

Fleet operators (trucking companies, logistics providers) are bypassed through the standard funnel and approached directly:

**Value proposition:** "Instead of waiting for charging infrastructure to appear where you need it, own your stalls. Lock in your charging rate for 20 years. Never get priced out of charging."

**Target companies:** Schneider National, Werner, J.B. Hunt, Amazon Freight, UPS, FedEx Freight, regional carriers serving the LEAP district

**Offer:** Fleet charging agreement + stall ownership rights. Fleet operators get:
- Guaranteed stall availability 24/7 (no queuing)
- Locked rate for 20 years ($0.40/kWh vs $0.55 retail)
- Revenue share on stalls they don't use (when their trucks aren't there)
- First-right-of-refusal on additional stalls as new sites open on their routes

## Metrics to Track

| Funnel Stage | Target Conversion | Volume (IND-001 launch) |
|-------------|------------------|------------------------|
| Impressions → Site Report | 2% | 500,000 impressions → 10,000 reports |
| Site Report → $500 deposit | 15% | 10,000 → 1,500 deposits |
| Deposit → Core offer | 30% | 1,500 → 450 buyers |
| Core offer → MCS stall | 5% of $500K+ deposits | 75 → 3–4 MCS stalls |
| Fleet direct → stall | 20% of outreach | 15 outreach → 3 fleet stalls |
