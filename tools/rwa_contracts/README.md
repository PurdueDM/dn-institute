# Bask RWA Smart Contracts

ERC-1155 power-capacity tokens, compliance oracle, marketplace settlement,
and revenue distribution for the Bask Power Marketplace. Targets Polygon
(Amoy testnet → mainnet).

## Contract Inventory

| Contract | Role |
|----------|------|
| `BaskTreasury.sol` | 48-hour `TimelockController` wrapping the 3-of-5 Gnosis Safe |
| `BaskRegistry.sol` | Authoritative site / tier / capacity registry |
| `BaskCompliance.sol` | KYC/AML + Reg D accreditation oracle; 12-month lock-up; sanctions |
| `BaskPowerToken.sol` | ERC-1155 + Supply, UUPS; tokenId = `siteId<<32 \| tierId<<16 \| vintage`; every transfer gated by BaskCompliance |
| `BaskRevenueShare.sol` | Quarterly USDC distributions (30% of gross) to token holders |
| `BaskMarketplace.sol` | EIP-712 signed-order settlement; 2.5% fee; 5%/yr vintage decay |
| `contracts/test/MockERC20.sol` | Test-only mintable ERC-20 (mock USDC) |

## Build & Test

```bash
npm install
npx hardhat compile     # 51 files, solc 0.8.24
npx hardhat test        # 37 tests
```

**Sandboxed environments:** the config falls back to the npm-bundled WASM
compiler (`solc@0.8.24`) when `binaries.soliditylang.org` is unreachable —
no action needed.

OpenZeppelin is pinned to **5.0.2** (5.6.x removed
`ReentrancyGuardUpgradeable` from the upgradeable package).

## Deploy

```bash
# Local dry run (deploys mock USDC, all six contracts, registers IND-001)
npx hardhat run scripts/deploy.js --network hardhat

# Testnet / mainnet
DEPLOYER_PRIVATE_KEY=... GNOSIS_SAFE_ADDRESS=... \
  npx hardhat run scripts/deploy.js --network polygon_amoy
```

Addresses are written to `deployments.json`. The script prints the
post-deployment checklist (Safe setup, treasury KYC, role grants, audit).

## Compliance Model

`BaskPowerToken._update` calls `BaskCompliance.isTransferAllowed(from, to, id)`
on **every** mint, burn, and transfer:

- **Mints** — recipient must be KYC'd (and accredited for Reg D tiers)
- **Transfers** — both parties KYC'd; sender past the 12-month Reg D lock-up
  (started by `recordFirstPurchase`); recipient accredited for Reg D tiers
- **Burns (redemption)** — allowed during lock-up; consuming capacity is not
  a resale
- **Sanctions** — a sanctioned flag blocks all movement in either direction

The marketplace treasury receives fees in capacity tokens, so it must be
KYC'd + accredited in BaskCompliance before settlement will succeed.
