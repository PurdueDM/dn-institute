---
aliases:
- 'ADR-0011: Flex-Point Exchange Rate Mechanism'
- ADR-0011
date: '2026-05-20'
deciders:
- Bask Tech LLC
- Bask Capital LLC
status: accepted
tags:
- marketplace
- exchange-rate
- flex-points
- oracle
- bask
- adr
title: 'ADR-0011: Flex-Point Exchange Rate Mechanism'
---


## Context and Problem Statement

Bask Charge Tokens at different sites and tiers have different underlying values (a 500kW MCS stall has more real-world value than a 22kW Level 2 stall). When token holders trade across sites or tiers, the exchange rate must reflect real supply/demand while maintaining predictability and fairness.

## Decision Outcome

**Hybrid: base rate from capacity value oracle + demand adjustment from marketplace.**

### Base Rate Calculation

```
BaseRate(tokenId_A → tokenId_B) = CapacityValue_B / CapacityValue_A

CapacityValue(tokenId) = tier_kw × site_utilization_rate × local_energy_price
```

Example: Trading IND-001 MCS token for PHX-003 Level 2 token:
- IND-001 MCS: 500kW × 0.35 × $0.55 = $96.25/hr capacity value
- PHX-003 L2: 22kW × 0.25 × $0.45 = $2.48/hr capacity value
- Base rate: 1 MCS token = 38.8 L2 tokens (at base rates)

### Demand Adjustment

The Bask Marketplace applies ±20% demand adjustment based on order book depth. This prevents arbitrage while allowing price discovery.

### Oracle

Chainlink price feeds on Polygon provide: local energy spot prices, utilization data from site telemetry. Bask Tech LLC maintains the `CapacityValueOracle.sol` contract.

## Links

- Related ADR: [[ADR-0006: Marketplace Architecture|ADR-0006 — Marketplace Architecture]]
