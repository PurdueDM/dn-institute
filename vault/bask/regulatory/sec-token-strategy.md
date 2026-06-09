---
aliases:
- SEC Token Strategy — Minimizing Securities Law Risk
date: '2026-05-20'
tags:
- bask
- regulatory
title: SEC Token Strategy — Minimizing Securities Law Risk
---


## The Two-Product Strategy

Bask issues two legally distinct token products. This separation is the core risk-mitigation strategy.

| | Bask Charge Token (Product A) | Bask Power Share (Product B) |
|--|-------------------------------|------------------------------|
| Purpose | Reserve and consume power capacity | Investment with revenue share |
| Classification | Utility token (NOT a security) | Security token (Reg D 506(c)) |
| Revenue share | None | 30% of gross revenue |
| Eligible buyers | Any person (subject to KYC) | US accredited investors only |
| Lock-up | None | 12 months (Rule 144) |
| Price | $150–$250/MWh | $350K–$500K per MCS stall |
| SEC filing | None required (if utility) | Form D within 15 days of first US sale |

## Howey Test Analysis — Bask Charge Token (Product A)

The Howey test classifies an instrument as a security if it is: (1) an investment of money, (2) in a common enterprise, (3) with an expectation of profits, (4) from the efforts of others.

| Prong | Bask Charge Token Analysis |
|-------|---------------------------|
| Investment of money | Yes — buyer pays USD/crypto |
| Common enterprise | Arguable — pooled infrastructure (seek counsel guidance) |
| Expectation of profits | **No** — token is for personal consumption of charging capacity, not investment |
| From efforts of others | Irrelevant if prong 3 fails |

**Key design features protecting utility status:**
1. Token has immediate utility — redeemable at any open Bask site from day 1
2. Price is based on capacity cost, not speculation
3. No revenue share, no dividend, no equity interest
4. Marketing language is strictly controlled (see below)

## Mandatory Marketing Rules

All sales materials, website copy, social media, and verbal pitches must follow these rules:

### ✅ Approved Language

- "Reserve your EV charging capacity at today's prices"
- "Pre-purchase access to Bask charging at $X/MWh"
- "Lock in your rate — use at any Bask site or trade for capacity elsewhere"
- "Capacity reservation — like a gym membership for EV charging"

### ❌ Prohibited Language (triggers securities analysis)

- "Invest in Bask" or any investment framing
- "Expected return of X%" or any yield promise
- "Token price will increase" or appreciation language
- "Profit from the growth of the Bask network"
- "Early investors will benefit from…"

All marketing materials require legal review before publication. This is a hard gate.

## Regulation D 506(c) — Bask Power Share (Product B)

- **Who can buy:** Accredited investors only (net worth >$1M excluding primary residence, OR income >$200K individual/$300K joint for 2 consecutive years)
- **Verification:** Third-party accreditation verification required (not self-certification)
- **General solicitation:** Permitted under 506(c) — can advertise broadly IF all buyers are verified accredited
- **Form D:** Filed with SEC within 15 days of first sale; updated annually
- **Lock-up:** 12 months from purchase date; after lock-up, may sell to other accredited investors
- **No resale to non-accredited investors** during first 12 months

## Reg CF — Community Crowdfunding (Optional, First 1–3 Sites)

For early sites with community ownership narrative:
- **Max raise:** $5M per 12-month period
- **Who can invest:** Any US investor (non-accredited allowed)
- **Platform required:** SEC-registered funding portal (Wefunder, Republic, StartEngine)
- **Disclosure required:** Form C filed with SEC; audited financials if raising >$1.235M
- **Investment limits per investor:** Based on income/net worth formula (max $2,500 for smallest investors)

## Hard Gates — Cannot Be Bypassed

1. **Outside counsel opinion letter** confirming Charge Token utility status — before first Product A sale
2. **Securities counsel review** of all Product B offering documents — before first Product B sale
3. **KYC/AML** for all buyers (enforced via BaskCompliance.sol for on-chain; manual process for off-chain)
4. **Accreditation verification** for all US Product B buyers — third party (not self-certification)
5. **Marketing legal review** — all public-facing materials before publication

## Resources

- Recommended law firms (crypto/token practices): Cooley LLP, Perkins Coie, Morrison Foerster, DLA Piper
- SEC FinHub: fin-hub@sec.gov — submit Token Safe Harbor inquiry
- Reg CF portals: Wefunder, Republic, StartEngine
