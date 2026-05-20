---
title: "ADR-0006: Marketplace Architecture"
date: 2026-05-20
status: "accepted"
deciders: ["Bask Tech LLC", "Bask Capital LLC"]
consulted: ["Outside Counsel (pending)"]
informed: ["All entities"]
tags: ["marketplace", "trading", "hybrid", "cloudflare", "polygon"]
mermaid: true
---

## Context and Problem Statement

Token holders need a marketplace to trade Flex Points (Bask Charge Tokens) and Power Share units. The marketplace must enforce Reg D restrictions on Product B buyers, provide low-latency price discovery, and settle trades on-chain with minimal gas cost.

## Decision Outcome

**Hybrid architecture**: off-chain order book + on-chain settlement.

```mermaid
graph LR
    Buyer -->|place order| OB["Off-Chain Order Book\n(Cloudflare Worker)"]
    Seller -->|place order| OB
    OB -->|matched trade| SM["BaskMarketplace.sol\n(Polygon — settlement only)"]
    SM -->|transfer tokens| BPT["BaskPowerToken.sol\n(ERC-1155)"]
    SM -->|compliance check| BC["BaskCompliance.sol\n(KYC / Reg D oracle)"]
```

**Why hybrid:**
- Fully on-chain DEX cannot enforce Reg D accreditation restrictions in real time
- Fully centralized exchange has custody risk (Bask holds user tokens)
- Hybrid: order matching is fast and cheap off-chain; settlement is trustless on-chain; compliance is enforced at settlement

**Cloudflare Worker order book follows existing repo pattern** (`tools/similarity_search/`, `tools/plagiarism-checker/`) — TypeScript, Hono framework, Cloudflare D1 for order state.

**Platform fee:** 2.5% of trade value, split: 1.5% to Bask Tech LLC, 1.0% to Bask Capital LLC.

## Links

- Spec: [Smart Contract Architecture](../../specs/smart-contract-architecture/)
- Related ADR: [ADR-0011 — Flex-Point Exchange Rate](../0011-flex-point-exchange-rate/)
