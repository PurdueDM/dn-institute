---
aliases:
- Bask Power Token — Technical Specification
date: '2026-05-20'
tags:
- bask
- specs
title: Bask Power Token — Technical Specification
---


## Overview

The Bask Power Token (BPT) is an ERC-1155 semi-fungible token on Polygon PoS. Each token represents the right to consume or trade a specific quantity of power capacity at a designated Bask Node site and tier. Tokens are fungible within a `(site, tier, vintage_year)` tuple and non-fungible across tuples — enabling the Flex Point trading system.

## Token ID Encoding

```solidity
// uint256 tokenId layout:
// Bits 255-224 (32 bits): site_id       — supports 4,294,967,296 sites
// Bits 223-208 (16 bits): tier_id       — 0=MCS, 1=RapidDC, 2=Level2, 3=DataCenter
// Bits 207-192 (16 bits): vintage_year  — e.g. 2026 = 0x07E2
// Bits 191-0  (192 bits): reserved (zero)

uint256 tokenId = (uint256(siteId) << 32) | (uint256(tier) << 16) | uint256(vintageYear);
```

### Tier IDs

| Tier ID | Name | Power | Token Unit |
|---------|------|-------|-----------|
| 0 | MCS | 350–1,500 kW | 1 token = 1 MWh capacity right |
| 1 | Rapid DC | 50–350 kW | 1 token = 1 MWh capacity right |
| 2 | Level 2 | 7–22 kW | 1 token = 100 kWh capacity right |
| 3 | Data Center | Continuous | 1 token = 1 kWh data center power |

## Token Economics

### Product A — Bask Charge Token (Utility)

- **Unit:** 1 MWh of capacity rights at designated `(site, tier)` for designated `vintage_year`
- **Pre-sale price:** $150–$250/MWh
- **Redemption value:** $380–$550/MWh (retail charging rate) = 50–100% upside
- **Decay:** Tokens carry forward at 0.95× per vintage year if unredeemed
- **Transferability:** Freely transferable; tradeable on Bask Marketplace

### Product B — Bask Power Share (Investment)

- **Unit:** One complete charger stall right + 30% revenue share for 20 years
- **Structure:** ERC-1155 token + separate revenue share agreement (legal contract)
- **Pre-sale price:** $18K (L2) → $120K (Rapid DC) → $500K (MCS)
- **Annual fees:** ~$35K/year (MCS) covering land rent + O&M
- **Lock-up:** 12 months from mint date (Reg D compliance)

## Smart Contract Interface

```solidity
interface IBaskPowerToken is IERC1155 {
    // Mint capacity tokens — requires regulatory proof (KYC/accreditation attestation)
    function mintCapacity(
        address to,
        uint256 tokenId,
        uint256 amount,
        bytes calldata regulatoryProof
    ) external;

    // Redeem tokens at a site — burns tokens, emits RedemptionEvent for SCADA
    function redeemAtSite(
        uint256 tokenId,
        uint256 amount,
        bytes32 sessionId
    ) external;

    // Trade across sites/tiers via Bask Marketplace — calls compliance check
    function transferBetweenTiers(
        uint256 fromTokenId,
        uint256 toTokenId,
        uint256 fromAmount
    ) external returns (uint256 toAmount);

    // View remaining capacity for a token type
    function capacityRemaining(uint256 tokenId) external view returns (uint256);

    // Decode tokenId into components
    function decodeTokenId(uint256 tokenId)
        external pure returns (uint32 siteId, uint16 tierId, uint16 vintageYear);
}
```

## Contract Inventory

| Contract | Role |
|----------|------|
| `BaskPowerToken.sol` | ERC-1155 with compliance hooks and decay logic |
| `BaskRegistry.sol` | Authoritative site list, tier capacity, site status |
| `BaskCompliance.sol` | KYC/accreditation oracle; Reg D lock-up enforcement |
| `BaskMarketplace.sol` | On-chain settlement for off-chain matched trades |
| `BaskTreasury.sol` | Gnosis Safe multi-sig (3-of-5 Boutwell signatories) |
| `BaskRevenueShare.sol` | Quarterly revenue distribution to Product B holders |

## Deployment

- **Network:** Polygon PoS (Amoy testnet → mainnet)
- **Upgrade strategy:** Transparent Proxy (OpenZeppelin) + 48-hour timelock
- **Admin:** Gnosis Safe multi-sig (3-of-5 Boutwell Family Trust signatories)
- **Audit:** Trail of Bits or Certik — required before mainnet launch
- **Bug bounty:** Immunefi launch bounty ($50K–$500K range)

## Deployment Sequence

1. `BaskCompliance.sol` (oracle addresses)
2. `BaskRegistry.sol` (zero sites)
3. `BaskPowerToken.sol` (points to Registry + Compliance)
4. `BaskTreasury.sol` (Gnosis Safe — Boutwell signatories)
5. `BaskRevenueShare.sol`
6. `BaskMarketplace.sol`
7. Grant roles: Marketplace gets `SETTLER_ROLE`; Capital LLC address gets `MINTER_ROLE`

## Future: Bask Chain Migration

When Bask Chain (OP Stack L2) launches, tokens are migrated via canonical bridge. Process:
1. Deploy identical contracts on Bask Chain
2. Lock tokens on Polygon via bridge escrow
3. Mint 1:1 mirror tokens on Bask Chain
4. 90-day migration window with gas subsidy for migrating holders
5. After migration window: Polygon contracts locked (no new mints); Bask Chain is primary
