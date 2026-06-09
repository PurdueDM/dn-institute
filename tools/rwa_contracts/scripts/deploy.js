/**
 * Bask Smart Contract Deployment Script (Hardhat)
 *
 * Deploys all six contracts in dependency order:
 *   1. BaskTreasury  (timelock — must exist before granting admin roles)
 *   2. BaskRegistry
 *   3. BaskCompliance
 *   4. BaskPowerToken
 *   5. BaskRevenueShare
 *   6. BaskMarketplace
 *
 * Then wires roles and registers IND-001 as the first site.
 *
 * Usage:
 *   npx hardhat run scripts/deploy.js --network hardhat        (local test)
 *   npx hardhat run scripts/deploy.js --network polygon_amoy   (testnet)
 *   npx hardhat run scripts/deploy.js --network polygon_mainnet
 *
 * Required env vars for non-local networks:
 *   DEPLOYER_PRIVATE_KEY  — EOA that pays gas
 *   GNOSIS_SAFE_ADDRESS   — 3-of-5 multisig (treasury proposer + executor)
 *   USDC_ADDRESS          — USDC token on target network
 *   POLYGONSCAN_API_KEY   — for contract verification
 */

const { ethers, upgrades } = require("hardhat");

const TIMELOCK_DELAY = 48 * 60 * 60; // 48 hours in seconds
const PLATFORM_FEE_BPS = 250;        // 2.5%
const REVENUE_SHARE_PCT = 30;        // 30% to token holders

// Polygon mainnet USDC; Amoy testnet mock address overridden below
const USDC = {
  polygon_mainnet: "0x3c499c542cEF5E3811e1192ce70d8cC03d5c3359",
  polygon_amoy:    "0x0000000000000000000000000000000000000000", // deploy mock in test
  hardhat:         null, // deployed below
};

async function main() {
  const [deployer] = await ethers.getSigners();
  const network = hre.network.name;
  console.log(`\nDeploying to: ${network}`);
  console.log(`Deployer:     ${deployer.address}`);
  console.log(`Balance:      ${ethers.formatEther(await deployer.provider.getBalance(deployer.address))} POL\n`);

  // ─── 0. USDC (mock on hardhat/amoy) ──────────────────────────────────────
  let usdcAddress = USDC[network];
  if (!usdcAddress || usdcAddress === "0x0000000000000000000000000000000000000000") {
    console.log("0. Deploying MockUSDC...");
    const MockUSDC = await ethers.getContractFactory("MockERC20");
    const mockUsdc = await MockUSDC.deploy("USD Coin", "USDC", 6);
    await mockUsdc.waitForDeployment();
    usdcAddress = await mockUsdc.getAddress();
    // Mint 10M USDC to deployer for testing
    await mockUsdc.mint(deployer.address, ethers.parseUnits("10000000", 6));
    console.log(`   MockUSDC: ${usdcAddress}`);
  }

  // ─── 1. BaskTreasury (TimelockController) ────────────────────────────────
  console.log("1. Deploying BaskTreasury (48h timelock)...");
  const safeAddress = process.env.GNOSIS_SAFE_ADDRESS || deployer.address;
  const BaskTreasury = await ethers.getContractFactory("BaskTreasury");
  const treasury = await BaskTreasury.deploy(
    TIMELOCK_DELAY,
    [safeAddress],   // proposers
    [safeAddress],   // executors
    deployer.address // admin (renounce after setup)
  );
  await treasury.waitForDeployment();
  const treasuryAddress = await treasury.getAddress();
  console.log(`   BaskTreasury: ${treasuryAddress}`);

  // ─── 2. BaskRegistry ─────────────────────────────────────────────────────
  console.log("2. Deploying BaskRegistry...");
  const Registry = await ethers.getContractFactory("BaskRegistry");
  const registry = await upgrades.deployProxy(Registry, [deployer.address], { kind: "uups" });
  await registry.waitForDeployment();
  const registryAddress = await registry.getAddress();
  console.log(`   BaskRegistry: ${registryAddress}`);

  // ─── 3. BaskCompliance ───────────────────────────────────────────────────
  console.log("3. Deploying BaskCompliance...");
  const Compliance = await ethers.getContractFactory("BaskCompliance");
  const compliance = await upgrades.deployProxy(Compliance, [deployer.address], { kind: "uups" });
  await compliance.waitForDeployment();
  const complianceAddress = await compliance.getAddress();
  console.log(`   BaskCompliance: ${complianceAddress}`);

  // ─── 4. BaskPowerToken ───────────────────────────────────────────────────
  console.log("4. Deploying BaskPowerToken...");
  const PowerToken = await ethers.getContractFactory("BaskPowerToken");
  const powerToken = await upgrades.deployProxy(
    PowerToken,
    [registryAddress, complianceAddress, deployer.address],
    { kind: "uups" }
  );
  await powerToken.waitForDeployment();
  const tokenAddress = await powerToken.getAddress();
  console.log(`   BaskPowerToken: ${tokenAddress}`);

  // ─── 5. BaskRevenueShare ─────────────────────────────────────────────────
  console.log("5. Deploying BaskRevenueShare...");
  const RevenueShare = await ethers.getContractFactory("BaskRevenueShare");
  const revenueShare = await upgrades.deployProxy(
    RevenueShare,
    [tokenAddress, usdcAddress, REVENUE_SHARE_PCT, deployer.address],
    { kind: "uups" }
  );
  await revenueShare.waitForDeployment();
  const revenueShareAddress = await revenueShare.getAddress();
  console.log(`   BaskRevenueShare: ${revenueShareAddress}`);

  // ─── 6. BaskMarketplace ──────────────────────────────────────────────────
  console.log("6. Deploying BaskMarketplace...");
  const Marketplace = await ethers.getContractFactory("BaskMarketplace");
  const marketplace = await upgrades.deployProxy(
    Marketplace,
    [tokenAddress, treasuryAddress, PLATFORM_FEE_BPS, deployer.address],
    { kind: "uups" }
  );
  await marketplace.waitForDeployment();
  const marketplaceAddress = await marketplace.getAddress();
  console.log(`   BaskMarketplace: ${marketplaceAddress}`);

  // ─── 7. Wire roles ────────────────────────────────────────────────────────
  console.log("\n7. Wiring roles...");
  const MINTER_ROLE   = await powerToken.MINTER_ROLE();
  const SETTLER_ROLE  = await powerToken.SETTLER_ROLE();
  const UPGRADER_ROLE = await powerToken.UPGRADER_ROLE();
  const DISTRIBUTOR_ROLE = await revenueShare.DISTRIBUTOR_ROLE();
  const SETTLER_MARKETPLACE = await marketplace.SETTLER_ROLE();

  await (await powerToken.grantRole(SETTLER_ROLE, marketplaceAddress)).wait();
  console.log(`   Marketplace granted SETTLER_ROLE on PowerToken`);

  await (await powerToken.grantRole(UPGRADER_ROLE, treasuryAddress)).wait();
  await (await registry.grantRole(UPGRADER_ROLE, treasuryAddress)).wait();
  await (await compliance.grantRole(UPGRADER_ROLE, treasuryAddress)).wait();
  await (await revenueShare.grantRole(UPGRADER_ROLE, treasuryAddress)).wait();
  await (await marketplace.grantRole(UPGRADER_ROLE, treasuryAddress)).wait();
  console.log(`   Treasury granted UPGRADER_ROLE on all contracts`);

  // ─── 8. Register IND-001 ─────────────────────────────────────────────────
  console.log("\n8. Registering IND-001 (I-65 Exit 130, Whitestown IN)...");
  await (await registry.registerSite({
    siteId:          1,
    name:            "Bask IND-001 — I-65 Exit 130",
    physicalAddress: "I-65 Exit 130, Whitestown, IN 46075",
    latitude:        39941000n, // × 1e6
    longitude:       -86362000n,
    status:          1, // OPTION (land under option)
    registeredAt:    0n,
  })).wait();

  const vintageYear = new Date().getFullYear();
  const tierConfigs = [
    { tierId: 0, tierType: 0, maxCapacityKwh: 4599000n, issuedKwh: 0n, redeemedKwh: 0n, pricePerKwh: 5500n },
    { tierId: 1, tierType: 1, maxCapacityKwh: 1643000n, issuedKwh: 0n, redeemedKwh: 0n, pricePerKwh: 4500n },
    { tierId: 2, tierType: 2, maxCapacityKwh:  240000n, issuedKwh: 0n, redeemedKwh: 0n, pricePerKwh: 2800n },
    { tierId: 3, tierType: 3, maxCapacityKwh:  319740n, issuedKwh: 0n, redeemedKwh: 0n, pricePerKwh: 8000n },
  ];
  for (const tc of tierConfigs) {
    await (await registry.configureTier(1, tc)).wait();
    const tokenId = await powerToken.encodeTokenId(1, tc.tierId, vintageYear);
    await (await powerToken.setMaxCapacity(tokenId, tc.maxCapacityKwh)).wait();
  }
  console.log(`   IND-001 registered with 4 tiers (MCS, Rapid DC, Level 2, Data Center)`);

  // ─── 9. Print summary ────────────────────────────────────────────────────
  const addresses = {
    BaskTreasury:     treasuryAddress,
    BaskRegistry:     registryAddress,
    BaskCompliance:   complianceAddress,
    BaskPowerToken:   tokenAddress,
    BaskRevenueShare: revenueShareAddress,
    BaskMarketplace:  marketplaceAddress,
    USDC:             usdcAddress,
  };

  console.log("\n" + "=".repeat(64));
  console.log("DEPLOYMENT COMPLETE");
  console.log("=".repeat(64));
  for (const [name, addr] of Object.entries(addresses)) {
    console.log(`${name.padEnd(20)} ${addr}`);
  }

  // Write addresses to file for subsequent scripts
  const fs = require("fs");
  fs.writeFileSync(
    "deployments.json",
    JSON.stringify({ network, timestamp: Date.now(), addresses }, null, 2)
  );
  console.log("\nAddresses saved to deployments.json");

  console.log("\nPost-deployment checklist:");
  console.log("  □ Transfer DEFAULT_ADMIN_ROLE to treasury (after Safe setup)");
  console.log("  □ Renounce deployer admin role");
  console.log("  □ Set up Gnosis Safe 3-of-5 at safe.global");
  console.log("  □ KYC: grant COMPLIANCE_ADMIN to Parallel Markets keeper");
  console.log("  □ Grant DISTRIBUTOR_ROLE on RevenueShare to Finance Agent wallet");
  console.log("  □ Grant MINTER_ROLE on PowerToken to Bask Capital wallet");
  console.log("  □ Submit for external security audit before mainnet");
  console.log("  □ Verify on Polygonscan: npx hardhat verify --network polygon_mainnet <address>");
}

main()
  .then(() => process.exit(0))
  .catch((err) => { console.error(err); process.exit(1); });
