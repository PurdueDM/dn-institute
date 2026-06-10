---
title: "ADR-0019: Global Token Offering Structure"
date: 2026-05-20
status: "accepted"
deciders: ["Bask Capital LLC", "Boutwell Family Trust"]
consulted: ["Outside Counsel — REQUIRED before any token sale"]
informed: ["All entities"]
tags: ["global", "reg-s", "cayman", "mica", "mas", "vara", "international"]
mermaid: true
---

## Context and Problem Statement

Bask tokens must be offered globally, not only to US investors. US securities laws have extraterritorial reach; selling to non-US buyers requires a carefully structured offshore issuer and a Regulation S safe harbor to avoid triggering SEC registration requirements.

## Decision Outcome

**Dual-entity issuer structure: US entity for US investors, Cayman SPV for all others.**

```mermaid
graph LR
    US["Bask Capital LLC\n(Delaware)"]
    Cayman["Bask Power Tokens\nInternational Ltd\n(Cayman Islands)"]
    BTech["Bask Tech LLC\n(IP licensor)"]

    BTech -->|"IP license + brand"| Cayman
    BTech -->|"IP license + brand"| US

    US -->|"Reg D 506(c)\nUS accredited investors"| USBuyers["US Buyers"]
    Cayman -->|"Reg S safe harbor\nnon-US persons"| IntlBuyers["International Buyers"]
```

### US Offering — Bask Capital LLC (Delaware)

- Instrument: Reg D Rule 506(c) — accredited investors only, general solicitation permitted
- Form D: Filed with SEC within 15 days of first sale
- Lock-up: 12 months per Rule 144 (Product B / Power Share)
- KYC/AML: Required; enforced via BaskCompliance.sol oracle
- Product A (Charge Token): outside Reg D if utility token opinion confirmed by counsel

### International Offering — Bask Power Tokens International Ltd (Cayman)

**Reg S Safe Harbor Requirements:**
- Transaction occurs outside the US
- Buyer certifies as non-US person (Form certification)
- No "directed selling efforts" into the US (no US-targeted ads for Cayman entity)
- Offshore holding period: 1 year before resale to US person

**Cayman Islands advantages:**
- Zero corporate tax
- English common law
- Established SPV vehicle for global token issuances
- No Cayman securities registration required for offshore offerings

### Regional Regulatory Summary

| Region | Framework | Requirements | Timeline |
|--------|-----------|-------------|---------|
| EU | MiCA (Dec 2024) | Utility token whitepaper; file with one EU member state (Malta or Lithuania) | 3–6 months |
| UK | FCA Crypto Asset Regime | Register with FCA as crypto asset business | 6–12 months |
| Singapore | MAS Payment Services Act | DPT exemption for utility tokens; no license if < S$5M | Immediate |
| UAE/Dubai | VARA | VASP license (~$40K, 3–6 months); DIFC incorporation | 3–6 months |
| Canada | Provincial Securities Commissions | Reg S equivalent; no federal crypto law | Province-by-province |
| Australia | ASIC | Digital asset guidance; no specific license for utility tokens | Confirm with counsel |
| Japan | FSA (FIEA + PSA) | Complex; enter Phase 3 only | 12–18 months |

### MiCA (EU) Utility Token Path

1. Select home EU member state: **Malta** (MFSA, crypto-friendly regulator) or **Lithuania** (fastest approval)
2. Draft MiCA whitepaper (covers: token description, issuer, rights, risks, technology)
3. File with national competent authority; 20-working-day review
4. Whitepaper published → token offered across all 27 EU member states (passport)
5. Revenue share tokens (Product B) may be classified as financial instruments → seek MiCA "utility" determination from counsel before including revenue share

### Singapore Hub

Singapore private limited company (Bask Asia Pte Ltd) acts as Asia-Pacific distribution entity. MAS DPT exemption applies if Bask Charge Tokens meet utility criteria. No MAS license required for pure utility token distribution.

### UAE/Dubai Hub

VARA VASP license enables MENA distribution. DIFC incorporation provides: 0% corporate tax, 100% foreign ownership, English common law courts, easy banking. Use Dubai entity as secondary global HQ for non-US, non-EU operations.

## Links

- Related ADR: [ADR-0003 — Regulatory Strategy](../0003-regulatory-strategy/)
- Related ADR: [ADR-0002 — Blockchain Platform](../0002-blockchain-platform/)
- Related: [Regulatory](../../regulatory/global-offering-structure/)
