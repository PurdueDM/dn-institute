---
aliases:
- 'ADR-0009: Site Designation Rules'
- ADR-0009
date: '2026-05-20'
deciders:
- Bask Capital LLC
- Bask Energy LLC
- Bask Data Centers LLC
status: accepted
tags:
- site
- designation
- ev
- data-center
- rollover
- bask
- adr
title: 'ADR-0009: Site Designation Rules'
---


## Context and Problem Statement

Each Bask site is designated for a primary use — EV charging or data center hosting. Token holders need certainty about what their tokens will fund and where. Rules are needed for over-subscription and under-subscription scenarios.

## Decision Outcome

### Designation at Token Issuance

- Tokens are minted with a `tier_id` encoded in the `tokenId`
- Tier 0–2 = EV charging; Tier 3 = Data Center
- Designation is fixed at site launch and cannot be changed without DAO governance vote by tokenholders of that site

### Rollover Rules

| Scenario | Rule |
|----------|------|
| EV site over-subscribed | Surplus buyers' tokens roll into next EV project at same price + 3% priority bonus |
| EV site under-subscribed | Funding threshold not met within 24 months → full refund + 6% annual return on held funds |
| Data center site over-subscribed | Waiting list; next data center project opens |
| Data center designation | Fixed — data center operators need predictable capacity commitments |

### DAO Governance

Once a site has 10+ unit holders (Product B), a site-level DAO is formed. The DAO may vote on: designation changes, major CapEx, management fee adjustments. Voting weight = token balance. Boutwell Holdings LLC retains 20% veto rights on all votes as land owner.

## Links

- Related ADR: [[ADR-0001: RWA Token Standard Selection|ADR-0001 — Token Standard]]
- Related ADR: [[ADR-0013: Modular Unit Pre-Sale Model|ADR-0013 — Modular Pre-Sale]]
