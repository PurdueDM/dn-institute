/**
 * Bask Smart Contract Deployment Script (Hardhat)
 *
 * Deployment order (dependency chain):
 *   1. BaskRegistry
 *   2. BaskCompliance (stub — replace with oracle before mainnet)
 *   3. BaskPowerToken (references Registry + Compliance)
 *   4. BaskTreasury (Gnosis Safe multi-sig — deploy separately via Safe UI)
 *   5. BaskRevenueShare (references PowerToken + Treasury)
 *   6. BaskMarketplace (references PowerToken + Compliance)
 *
 * Usage:
 *   npx hardhat run scripts/deploy.js --network polygon_amoy
 *   npx hardhat run scripts/deploy.js --network polygon_mainnet
 */

const { ethers, upgrades } = require("hardhat");

async function main() {
  const [deployer] = await ethers.getSigners();
  console.log("Deploying with account:", deployer.address);
  console.log("Account balance:", ethers.formatEther(await deployer.provider.getBalance(deployer.address)), "POL");

  // 1. BaskRegistry
  console.log("\n1. Deploying BaskRegistry...");
  const BaskRegistry = await ethers.getContractFactory("BaskRegistry");
  const registry = await upgrades.deployProxy(BaskRegistry, [deployer.address], {
    initializer: "initialize",
    kind: "uups",
  });
  await registry.waitForDeployment();
  const registryAddress = await registry.getAddress();
  console.log("   BaskRegistry:", registryAddress);

  // 2. Compliance oracle stub (deployer address as placeholder)
  // In production: deploy BaskCompliance.sol with Chainlink DECO integration
  const complianceOracleAddress = deployer.address; // REPLACE before mainnet
  console.log("\n2. Compliance oracle (stub):", complianceOracleAddress);
  console.log("   ⚠  Replace with BaskCompliance.sol before mainnet launch");

  // 3. BaskPowerToken
  console.log("\n3. Deploying BaskPowerToken...");
  const BaskPowerToken = await ethers.getContractFactory("BaskPowerToken");
  const powerToken = await upgrades.deployProxy(
    BaskPowerToken,
    [deployer.address, complianceOracleAddress, "https://api.bask.energy/token/{id}.json"],
    { initializer: "initialize", kind: "uups" }
  );
  await powerToken.waitForDeployment();
  const tokenAddress = await powerToken.getAddress();
  console.log("   BaskPowerToken:", tokenAddress);

  // 4. Register IND-001 as site #1
  console.log("\n4. Registering IND-001...");
  const tx = await registry.registerSite(
    "IND-001 Indianapolis I-65",
    "Whitestown, IN, USA",
    "40.0,-86.35"
  );
  await tx.wait();

  // Configure tiers for IND-001 Phase 1 (siteId=1)
  const siteId = 1;
  // Tier 0 (MCS): 3 chargers × 500kW × 8760h × 0.35 util = 4,599 MWh/year capacity
  await (await registry.configureTier(siteId, 0, 0, 4599, 3, 500)).wait();
  // Tier 1 (Rapid DC): 5 chargers × 150kW = 1,643 MWh/year
  await (await registry.configureTier(siteId, 1, 1, 1643, 5, 150)).wait();
  // Tier 2 (Level 2): 10 chargers × 22kW = 240 MWh/year (in 100kWh units → 2400 units)
  await (await registry.configureTier(siteId, 2, 2, 2400, 10, 22)).wait();
  // Tier 3 (Data Center): 2 racks × 10kW = 876 kWh/day × 365 = 319,740 kWh/year → 319740 units
  await (await registry.configureTier(siteId, 3, 3, 319740, 2, 10)).wait();

  console.log("   IND-001 registered with 4 tiers");

  // 5. Set max capacity on token contract
  const vintageYear = new Date().getFullYear();
  for (let tierId = 0; tierId < 4; tierId++) {
    const tokenId = await powerToken.encodeTokenId(siteId, tierId, vintageYear);
    const tierConfig = await registry.getTier(siteId, tierId);
    await (await powerToken.setMaxCapacity(tokenId, tierConfig.maxCapacityUnits)).wait();
    console.log(`   Token ${tokenId.toString().slice(0, 10)}... max capacity: ${tierConfig.maxCapacityUnits}`);
  }

  // Summary
  console.log("\n" + "=".repeat(60));
  console.log("DEPLOYMENT SUMMARY");
  console.log("=".repeat(60));
  console.log("BaskRegistry:   ", registryAddress);
  console.log("BaskPowerToken: ", tokenAddress);
  console.log("Compliance:     ", complianceOracleAddress, "(STUB — replace before mainnet)");
  console.log("\nNext steps:");
  console.log("  1. Deploy Gnosis Safe multi-sig (3-of-5 Boutwell signatories) at safe.global");
  console.log("  2. Deploy BaskCompliance.sol with real KYC oracle");
  console.log("  3. Deploy BaskMarketplace.sol and grant SETTLER_ROLE on PowerToken");
  console.log("  4. Deploy BaskRevenueShare.sol");
  console.log("  5. Transfer DEFAULT_ADMIN_ROLE to Gnosis Safe");
  console.log("  6. Submit for Trail of Bits / Certik audit");
  console.log("  7. Verify contracts on Polygonscan");
}

main()
  .then(() => process.exit(0))
  .catch((err) => {
    console.error(err);
    process.exit(1);
  });
