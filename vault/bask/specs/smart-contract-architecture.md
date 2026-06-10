---
aliases:
- Smart Contract Architecture
date: '2026-05-20'
description: Six-contract inventory, tokenId encoding, upgrade strategy, and deployment
  sequence for the Bask RWA Power Marketplace on-chain system.
tags:
- bask
- specs
title: Smart Contract Architecture
---


## Contract Inventory

Six contracts form the complete on-chain infrastructure. All are deployed on Polygon PoS (Amoy testnet initially, then mainnet) using UUPS upgradeable proxies.

| Contract | Role | Key Functions |
|----------|------|---------------|
| `BaskPowerToken.sol` | ERC-1155 token | mint, redeem, transfer |
| `BaskRegistry.sol` | Site + tier registry | registerSite, configureTier |
| `BaskCompliance.sol` | KYC + accreditation oracle | verify, lock, unlock |
| `BaskMarketplace.sol` | On-chain settlement | createOrder, fillOrder, cancelOrder |
| `BaskRevenueShare.sol` | Quarterly distributions | distribute, claim, getClaimable |
| `BaskTreasury.sol` | Multi-sig + timelock | proposeAction, queueAction, execute |

## TokenId Encoding

The ERC-1155 token standard requires a `uint256` tokenId per token type. Bask's encoding packs three fields into one integer:

```solidity
// Bit layout:
// Bits 255–224  (32 bits): site_id       — supports 4 billion unique sites
// Bits 223–208  (16 bits): tier_id       — 0=MCS, 1=RapidDC, 2=Level2, 3=DataCenter
// Bits 207–192  (16 bits): vintage_year  — e.g. 2026 = 0x07E2
// Bits 191–0   (192 bits): zero (reserved for future use)

uint256 tokenId = (uint256(siteId) << 32) | (uint256(tierId) << 16) | uint256(vintageYear);
```

**Tier IDs:**
| Tier | ID | Capacity |
|------|----|---------|
| MCS (Megawatt Charging System) | 0 | 350–1,500kW |
| Rapid DC | 1 | 50–350kW |
| Level 2 | 2 | 7–22kW |
| Data Center | 3 | 1 rack |

**Example tokenIds:**
```
IND-001 (siteId=1), MCS tier (tierId=0), vintage 2026:
  tokenId = (1 << 32) | (0 << 16) | 2026
           = 4294969322

IND-001 (siteId=1), Data Center tier (tierId=3), vintage 2026:
  tokenId = (1 << 32) | (3 << 16) | 2026
           = 4295164938
```

**Why ERC-1155 over ERC-20 or ERC-721:**
- Tokens within the same site/tier/vintage are fungible with each other (like ERC-20)
- Tokens across different sites or tiers are distinct (like ERC-721)
- One contract holds all token types — lower deployment cost
- Batch transfers enable flex-point swaps in a single transaction

## BaskPowerToken.sol

The core token contract (ERC-1155 + ERC-1155Supply, UUPS upgradeable). Controls minting (issuance at pre-sale), redemption (using capacity at the site), and compliance enforcement. Every balance change — mint, burn, and transfer — passes through the `BaskCompliance.isTransferAllowed` gate inside the token's `_update` hook, enforcing KYC, Reg D accreditation, the 12-month lock-up, and sanctions screening on-chain.

```solidity
interface IBaskPowerToken is IERC1155 {
    // Mint new capacity tokens — only MINTER_ROLE (Bask Capital).
    // tokenId encodes (siteId, tierId, vintageYear); see encodeTokenId.
    function mintCapacity(
        address to,
        uint256 tokenId,
        uint256 amount,              // amount in kWh
        bytes calldata regulatoryProof
    ) external;

    // Burn tokens to redeem capacity at the designated site.
    // sessionId ties the burn to the off-chain charging session (SCADA).
    function redeemAtSite(
        uint256 tokenId,
        uint256 amount,
        bytes32 sessionId
    ) external;

    // Remaining mintable capacity (site max − already minted)
    function capacityRemaining(uint256 tokenId) external view returns (uint256);

    // Circulating supply (minted − burned) — used by BaskRevenueShare
    function totalSupply(uint256 tokenId) external view returns (uint256);

    function encodeTokenId(uint32 siteId, uint16 tierId, uint16 vintageYear)
        external pure returns (uint256 tokenId);

    function decodeTokenId(uint256 tokenId)
        external pure returns (uint32 siteId, uint16 tierId, uint16 vintageYear);
}
```

**Cross-site / cross-tier trades** ("flex-point" swaps) are executed as atomic two-leg transfers through `BaskMarketplace.settleOrder` — exchange rates live in the marketplace's order flow, not in the token. There is no single-call `transferBetweenTiers`; the marketplace swap *is* the tier transfer.

**Access control roles:**
- `MINTER_ROLE`: Bask Capital LLC wallet — issues tokens at pre-sale
- `SETTLER_ROLE`: Bask Marketplace contract — executes cross-site transfers
- `UPGRADER_ROLE`: BaskTreasury multi-sig — can upgrade implementation
- `DEFAULT_ADMIN_ROLE`: BaskTreasury 48-hour timelock

**Compliance hook:** Before any transfer, `BaskCompliance.isTransferAllowed(from, to, tokenId)` is called. This enforces:
- Reg D 12-month lock-up for US investors (from first purchase)
- KYC/AML check for all non-zero transfers
- Accreditation status check for Power Share token type

## BaskRegistry.sol

Authoritative registry of all Bask sites and their tier configurations. The token contract reads from the registry to validate sites and capacity limits.

```solidity
struct Site {
    uint32 siteId;
    string name;            // "Bask IND-001 — I-65 Exit 130"
    string physicalAddress;
    int256 latitude;        // Fixed-point (multiply by 1e6)
    int256 longitude;
    SiteStatus status;      // PROPOSED, OPTION, ACTIVE, CLOSED
    uint256 registeredAt;
}

struct TierConfig {
    uint8 tierId;
    TierType tierType;      // MCS, RAPID_DC, LEVEL_2, DATA_CENTER
    uint256 maxCapacityKwh; // Total kWh that can be issued for this site/tier
    uint256 issuedKwh;      // kWh minted so far
    uint256 redeemedKwh;    // kWh burned (redeemed) so far
    uint256 pricePerKwh;    // Cents per kWh × 100 (for integer math)
}
```

**Registry functions:**
- `registerSite(Site calldata site)` — REGISTRY_ADMIN only
- `configureTier(uint32 siteId, TierConfig calldata tier)` — REGISTRY_ADMIN only
- `updateSiteStatus(uint32 siteId, SiteStatus status)` — REGISTRY_ADMIN only
- `getSite(uint32 siteId)` — public view
- `getTierConfig(uint32 siteId, uint8 tierId)` — public view

## BaskCompliance.sol

Manages investor accreditation status and transfer restrictions. Integrates with Parallel Markets (accreditation oracle) via an off-chain keeper.

**Key concepts:**
- `isAccredited(address investor)` → reads from mapping set by COMPLIANCE_ADMIN
- `getLockupExpiry(address investor)` → Reg D 12-month lock-up from first purchase
- `isTransferAllowed(address from, address to, uint256 tokenId)` → enforced by token contract

**Keeper bot:** An off-chain service (Chainlink Automation or custom keeper) polls Parallel Markets for accreditation updates and calls `setAccredited(address, bool)` on BaskCompliance. Accreditation expiry is 12 months; the keeper refreshes before expiry.

## BaskMarketplace.sol

Handles the flex-point trading system. Architecture: off-chain order matching (centralized orderbook for speed) + on-chain settlement (for trust and transparency).

```
Order Flow:
  1. Seller creates order off-chain: { fromTokenId, toTokenId, amount, minExchangeRate }
  2. Buyer matches order off-chain
  3. Both parties sign the matched order (EIP-712)
  4. Settlement contract validates signatures + executes atomic swap on-chain
  5. Platform fee (2.5% of traded volume) transferred to Bask Capital treasury
```

**Exchange rate determination:** Supply/demand oracle. Each site/tier token has an observed market price based on:
- Most recent on-chain settlement price
- Off-chain order book mid-price
- Time-weighted average (30-day TWAP) for oracle resistance

**Decay mechanism:** Unredeemed tokens lose 5% value per year (0.95x per year) to prevent hoarding and ensure capacity is actively used. Decay is applied at redemption time — a token held for 2 years redeems at `amount × 0.95 × 0.95`.

## BaskRevenueShare.sol

Distributes 30% of site gross revenue to token holders quarterly. Revenue is collected off-chain (charger payments processed via Stripe/OCPP billing), totaled by the Finance Agent, then a quarterly call to `distribute()` deposits ETH/USDC into the contract.

```solidity
interface IBaskRevenueShare {
    // Called by Finance Agent quarterly with gross revenue for a site/tier
    function distribute(
        uint256 siteId,
        uint8 tierId,
        uint16 vintageYear,
        uint256 grossRevenueUsd,  // in cents × 100
        uint256 sharePercent      // 30 = 30%
    ) external payable;           // msg.value = USDC amount to distribute

    // Token holders call to claim their proportional share
    function claim(uint256 tokenId) external;

    // View claimable amount for a token holder
    function getClaimable(address holder, uint256 tokenId)
        external view returns (uint256);
}
```

**Distribution math:**
```
holder_share = (holder_balance / total_supply) × (gross_revenue × share_percent / 100)
```

The Finance Agent calculates this off-chain and verifies against the on-chain computation before calling `distribute()`. Any discrepancy > 0.1% is flagged for human review.

## BaskTreasury.sol

Wraps a Gnosis Safe multi-sig with a 48-hour timelock for all critical contract actions. Prevents a single compromised key from upgrading contracts or draining funds.

**Configuration:**
- 3-of-5 Gnosis Safe signers (Boutwell family members + outside legal counsel)
- 48-hour timelock: all admin actions queued for 48 hours; can be cancelled within the window
- Timelock bypass: only for emergency pause (2-of-5 can pause contracts immediately)

**Controlled actions (require timelock):**
- Contract upgrades (UUPS proxy implementation changes)
- Setting new compliance oracle addresses
- Changing platform fee percentage
- Withdrawing accumulated platform fees

## Upgrade Strategy (UUPS)

All contracts use OpenZeppelin's UUPS (Universal Upgradeable Proxy Standard) pattern:

```
Proxy Contract (immutable address)
  ↓ delegates all calls to ↓
Implementation Contract v1
  ↓ (when upgrade approved) ↓
Implementation Contract v2
```

**Upgrade process:**
1. New implementation contract deployed to a staging address
2. Security audit by external firm (Certik, Trail of Bits)
3. 3-of-5 Gnosis Safe proposes upgrade in BaskTreasury
4. 48-hour timelock countdown begins (community can review on-chain)
5. After 48 hours, 3-of-5 countersignature executes upgrade
6. Proxy now points to v2 — all token balances and state preserved

**State preservation:** UUPS proxies preserve storage layout across upgrades. New implementation versions must not rearrange existing storage slots (use `uint256[50] private __gap` storage gap pattern per OpenZeppelin guidelines).

## Deployment Sequence

```
1. BaskTreasury.sol       → Deploy (Gnosis Safe wrapping)
2. BaskRegistry.sol       → Deploy (admin = BaskTreasury)
3. BaskCompliance.sol     → Deploy (admin = BaskTreasury)
4. BaskPowerToken.sol     → Deploy (reads Registry + Compliance)
5. BaskRevenueShare.sol   → Deploy (reads PowerToken for balances)
6. BaskMarketplace.sol    → Deploy (reads PowerToken, writes revenue to RevenueShare)

Post-deployment:
7. Register IND-001 in Registry
8. Configure tier types + max capacity for IND-001
9. Grant MINTER_ROLE to Bask Capital wallet
10. Grant SETTLER_ROLE to BaskMarketplace address
11. Transfer admin roles to BaskTreasury timelock
```

The deploy script (`tools/rwa_contracts/scripts/deploy.js`) executes steps 1–9 automatically. Steps 10–11 (role transfer) require manual confirmation from Boutwell Holdings authorized signers.

## Security Considerations

| Risk | Mitigation |
|------|-----------|
| Reentrancy in `redeemAtSite` | OpenZeppelin `ReentrancyGuard`; CEI pattern |
| Oracle manipulation for exchange rate | TWAP oracle; maximum deviation check |
| Proxy upgrade by compromised key | 3-of-5 multi-sig + 48-hour timelock |
| Minting beyond site capacity | `maxCapacityKwh` checked in `mintCapacity` |
| Revenue share rounding errors | Integer math; dust accumulates to next epoch |
| KYC oracle downtime | Fallback: allow transfers for previously-verified holders; pause new |

**Audit requirement:** External security audit mandatory before mainnet deployment. Contracts developed against OpenZeppelin v5 — standard library patterns minimise novel attack surface.
