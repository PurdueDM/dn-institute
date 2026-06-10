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
 *   POLYGONSCAN_API_KEY   — for contract verification
 */

const { ethers, upgrades } = require("hardhat");

const TIMELOCK_DELAY = 48 * 60 * 60; // 48 hours in seconds
const PLATFORM_FEE_BPS = 250;        // 2.5%
const REVENUE_SHARE_PCT = 30;        // 30% to token holders
const TOKEN_URI = "https://api.bask.energy/token/{id}.json";

// Polygon mainnet USDC; mock deployed automatically on test networks
const USDC = {
  polygon_mainnet: "0x3c499c542cEF5E3811e1192ce70d8cC03d5c3359",
};

async function main() {
  const [deployer] = await ethers.getSigners();
  const network = hre.network.name;
  console.log(`\nDeploying to: ${network}`);
  console.log(`Deployer:     ${deployer.address}`);
  console.log(`Balance:      ${ethers.formatEther(await deployer.provider.getBalance(deployer.address))} POL\n`);

  // ─── 0. USDC (mock on test networks) ─────────────────────────────────────
  let usdcAddress = USDC[network];
  if (!usdcAddress) {
    console.log("0. Deploying MockUSDC (test network)...");
    const MockUSDC = await ethers.getContractFactory("MockERC20");
    const mockUsdc = await MockUSDC.deploy("USD Coin", "USDC", 6);
    await mockUsdc.waitForDeployment();
    usdcAddress = await mockUsdc.getAddress();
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
    [deployer.address, complianceAddress, TOKEN_URI],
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
  const UPGRADER_ROLE = await powerToken.UPGRADER_ROLE();

  await (await powerToken.grantRole(await powerToken.SETTLER_ROLE(), marketplaceAddress)).wait();
  console.log("   Marketplace granted SETTLER_ROLE on PowerToken");

  for (const c of [powerToken, registry, compliance, revenueShare, marketplace]) {
    await (await c.grantRole(UPGRADER_ROLE, treasuryAddress)).wait();
  }
  console.log("   Treasury granted UPGRADER_ROLE on all upgradeable contracts");

  // ─── 8. Register IND-001 ─────────────────────────────────────────────────
  console.log("\n8. Registering IND-001 (I-65 Exit 130, Whitestown IN)...");
  await (await registry.registerSite(
    "Bask IND-001 — I-65 Exit 130",
    "Whitestown, IN 46075, USA",
    "39.941,-86.362"
  )).wait();
  const siteId = 1; // first registered site

  // Tier configs: (tierId, tierType, maxCapacityKwh, chargerCount, chargerKw)
  // Annual energy at 35% utilization, in kWh
  const tierConfigs = [
    { tierId: 0, tierType: 0, maxCapacityKwh: 4_599_000n, chargers: 3, kw: 500 },  // MCS
    { tierId: 1, tierType: 1, maxCapacityKwh: 1_643_000n, chargers: 5, kw: 150 },  // Rapid DC
    { tierId: 2, tierType: 2, maxCapacityKwh:   240_000n, chargers: 10, kw: 22 },  // Level 2
    { tierId: 3, tierType: 3, maxCapacityKwh:   319_740n, chargers: 2, kw: 10 },   // DC racks
  ];

  const vintageYear = new Date().getFullYear();
  for (const tc of tierConfigs) {
    await (await registry.configureTier(
      siteId, tc.tierId, tc.tierType, tc.maxCapacityKwh, tc.chargers, tc.kw
    )).wait();
    const tokenId = await powerToken.encodeTokenId(siteId, tc.tierId, vintageYear);
    await (await powerToken.setMaxCapacity(tokenId, tc.maxCapacityKwh)).wait();
  }
  await (await registry.updateSiteStatus(siteId, 1)).wait(); // Active
  console.log("   IND-001 registered with 4 tiers (MCS, Rapid DC, Level 2, Data Center)");

  // ─── 9. Summary ───────────────────────────────────────────────────────────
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

  const fs = require("fs");
  fs.writeFileSync(
    "deployments.json",
    JSON.stringify({ network, timestamp: Date.now(), addresses }, null, 2)
  );
  console.log("\nAddresses saved to deployments.json");

  console.log("\nPost-deployment checklist:");
  console.log("  □ Set up Gnosis Safe 3-of-5 at safe.global; re-run with GNOSIS_SAFE_ADDRESS");
  console.log("  □ KYC + accredit the treasury address in BaskCompliance (fee recipient)");
  console.log("  □ Grant COMPLIANCE_ADMIN to the Parallel Markets keeper wallet");
  console.log("  □ Grant DISTRIBUTOR_ROLE on RevenueShare to the Finance Agent wallet");
  console.log("  □ Grant MINTER_ROLE on PowerToken to the Bask Capital wallet");
  console.log("  □ Transfer DEFAULT_ADMIN_ROLE on all contracts to BaskTreasury");
  console.log("  □ Renounce deployer roles");
  console.log("  □ External security audit before mainnet");
  console.log("  □ Verify on Polygonscan: npx hardhat verify --network polygon_mainnet <address>");
}

main()
  .then(() => process.exit(0))
  .catch((err) => { console.error(err); process.exit(1); });
