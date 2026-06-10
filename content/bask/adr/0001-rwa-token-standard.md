---
title: "ADR-0001: RWA Token Standard Selection"
date: 2026-05-20
status: "accepted"
deciders: ["Boutwell Family Trust", "Bask Tech LLC"]
consulted: ["Outside Counsel (pending)", "Smart Contract Auditor (pending)"]
informed: ["Bask Capital LLC", "Bask Energy LLC"]
tags: ["token", "blockchain", "rwa", "erc-1155"]
mermaid: false
---

## Context and Problem Statement

Bask sells power capacity rights as tokenized assets. The token standard determines how tokens are created, transferred, traded, and retired. The standard must support multiple asset types (MCS stalls, DC Fast stalls, Level 2 stalls, data center racks) within a single contract, be fungible within a type, and enable flex-point trading across sites.

## Decision Drivers

- Must support multiple token types in one contract (reduce gas, simplify UX)
- Tokens must be fungible within a `(site, tier, vintage)` tuple
- Must be tradeable on standard DEXs and marketplaces
- Must support compliance hooks (KYC gating, lock-up periods) without full re-architecture
- Must be auditable and supported by major tooling (OpenZeppelin, Hardhat, Etherscan)

## Considered Options

1. **ERC-1155** (semi-fungible multi-token standard)
2. **ERC-20** (fully fungible, one contract per token type)
3. **ERC-721** (non-fungible, one token per stall)
4. **ERC-3643 / T-REX** (security token with compliance built in)

## Decision Outcome

Chosen option: **ERC-1155**, because it natively supports multiple token types in one contract, tokens are fungible within a type (enabling flex-point trading), and it has broad tooling support. ERC-3643 compliance features will be layered on via a `BaskCompliance.sol` wrapper rather than adopting T-REX in full — this reduces audit surface area while preserving the compliance path.

### TokenId Encoding

```
Bits 255–224 (32 bits): site_id       — supports 4 billion sites
Bits 223–208 (16 bits): tier_id       — 0=MCS, 1=RapidDC, 2=Level2, 3=DataCenter
Bits 207–192 (16 bits): vintage_year  — e.g. 2026 = 0x07E2
Bits 191–0  (192 bits): reserved / zero

uint256 tokenId = (siteId << 32) | (tier << 16) | vintageYear;
```

Tokens are fungible within a `tokenId` (same site, tier, and vintage year). This makes flex-point trading natural — swapping `tokenId_A` for `tokenId_B` is a standard ERC-1155 `safeTransferFrom`.

### Decay Rule

Unredeemed tokens carry forward at 0.95× per vintage year to discourage indefinite hoarding, matching airline miles industry precedent.

### Positive Consequences

- One contract for all sites and tiers — simple to deploy and audit
- Standard tooling: OpenZeppelin ERC1155, Hardhat, Etherscan verification
- Flex-point trading works without custom routing logic

### Negative Consequences / Trade-offs

- ERC-1155 is less widely supported on some NFT marketplaces than ERC-721
- Compliance features require a separate contract (`BaskCompliance.sol`) rather than being baked in
- Decay logic adds complexity to the mint/redeem cycle

## Links

- Related ADR: [ADR-0002 — Blockchain Platform](../0002-blockchain-platform/)
- Related ADR: [ADR-0003 — Regulatory Strategy](../0003-regulatory-strategy/)
- Spec: [Power Token Technical Specification](../../specs/power-token/)
