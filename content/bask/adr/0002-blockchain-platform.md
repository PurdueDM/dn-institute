---
title: "ADR-0002: Blockchain Platform Selection"
date: 2026-05-20
status: "accepted"
deciders: ["Boutwell Family Trust", "Bask Tech LLC"]
consulted: ["Outside Counsel (pending)"]
informed: ["Bask Capital LLC", "All operating entities"]
tags: ["blockchain", "polygon", "evm", "layer2"]
mermaid: true
---

## Context and Problem Statement

Bask tokens must be issued on a public blockchain that supports EVM smart contracts, has low transaction fees for high-volume trading, has a mature RWA ecosystem, and provides a credible upgrade path to a proprietary chain for long-term competitive moat.

## Decision Drivers

- Gas fees must be low enough for retail token transfers ($0.01 or less per tx)
- EVM compatibility required (largest developer ecosystem, standard tooling)
- Existing RWA infrastructure preferred (bridges, oracles, compliance tooling)
- Must support Chainlink price feeds for flex-point exchange rates
- Path to proprietary "Bask Chain" for maximum moat in Year 3+

## Considered Options

1. **Polygon PoS** — EVM-compatible L1 sidechain, ~$0.001–$0.01 gas, mature RWA ecosystem
2. **Ethereum Mainnet** — maximum security, $5–$50 gas, prohibitive for retail
3. **Base (Coinbase L2)** — OP Stack rollup, large retail user base, Coinbase onboarding
4. **Solana** — high throughput, non-EVM (SPL tokens), different toolchain
5. **Bask Chain (OP Stack L2)** — sovereign rollup, full control, own gas revenue

## Decision Outcome

Chosen option: **Phased approach — Polygon PoS now, Bask Chain by Year 3**

| Phase | Chain | Trigger |
|-------|-------|---------|
| Now (Year 1–2) | Polygon PoS | Launch, pre-sales, first 100 sites |
| Optional bridge (Year 2) | Base | If retail onboarding via Coinbase is a priority |
| Year 3+ | Bask Chain (OP Stack L2) | When network volume justifies sovereign chain |

### Why Pivot Is Low-Risk

All three options are EVM-compatible. Migration = redeploy identical Solidity contracts + add a canonical bridge + incentivize migration (airdrop, gas subsidy). Zero code rewrite. The decision to stay on Polygon vs. launch Bask Chain is a business decision, not a technical one.

### Bask Chain Design (Future)

```mermaid
graph LR
    BaskChain["Bask Chain (OP Stack L2)"] -->|settlement| Ethereum["Ethereum L1"]
    BaskChain -->|bridge| Polygon["Polygon PoS"]
    BaskChain -->|bridge| Base["Base"]
    Users["Token Holders"] -->|low-fee txs| BaskChain
```

Bask Chain benefits: full gas revenue flows to Boutwell Holdings, custom precompiles for energy data, sovereign governance, brand control.

### Positive Consequences

- Polygon today: immediate launch, $0 chain infrastructure cost, existing RWA tooling
- Future Bask Chain: maximum moat, gas revenue, complete sovereignty

### Negative Consequences / Trade-offs

- Polygon PoS is a sidechain, not an L2 — lower security guarantees than Ethereum mainnet
- Bask Chain requires significant engineering investment to launch and maintain
- Bridge risk when migrating tokens from Polygon to Bask Chain

## Links

- Related ADR: [ADR-0001 — Token Standard](../0001-rwa-token-standard/)
- Related ADR: [ADR-0019 — Global Offering Structure](../0019-global-token-offering-structure/)
