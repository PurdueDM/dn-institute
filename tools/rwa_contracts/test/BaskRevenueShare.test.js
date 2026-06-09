const { expect } = require("chai");
const { ethers, upgrades } = require("hardhat");
const { time } = require("@nomicfoundation/hardhat-network-helpers");

describe("BaskRevenueShare", function () {
  let registry, compliance, token, revenueShare, usdc;
  let admin, alice, bob, distributor;

  const SITE_ID = 1;
  const TIER_MCS = 0;
  const VINTAGE = 2026;
  const SHARE_PCT = 30;

  function encodeTokenId(siteId, tierId, vintageYear) {
    return (BigInt(siteId) << 32n) | (BigInt(tierId) << 16n) | BigInt(vintageYear);
  }

  beforeEach(async function () {
    [admin, alice, bob, distributor] = await ethers.getSigners();

    // Deploy mock USDC (6 decimals)
    const MockERC20 = await ethers.getContractFactory("MockERC20");
    usdc = await MockERC20.deploy("USD Coin", "USDC", 6);
    await usdc.mint(distributor.address, ethers.parseUnits("1000000", 6));

    // Deploy infrastructure contracts
    const Registry   = await ethers.getContractFactory("BaskRegistry");
    registry         = await upgrades.deployProxy(Registry, [admin.address], { kind: "uups" });

    const Compliance = await ethers.getContractFactory("BaskCompliance");
    compliance       = await upgrades.deployProxy(Compliance, [admin.address], { kind: "uups" });

    const Token      = await ethers.getContractFactory("BaskPowerToken");
    token            = await upgrades.deployProxy(
      Token,
      [await registry.getAddress(), await compliance.getAddress(), admin.address],
      { kind: "uups" }
    );

    const RevenueShare = await ethers.getContractFactory("BaskRevenueShare");
    revenueShare       = await upgrades.deployProxy(
      RevenueShare,
      [await token.getAddress(), await usdc.getAddress(), SHARE_PCT, admin.address],
      { kind: "uups" }
    );

    // Roles
    await token.grantRole(await token.MINTER_ROLE(), admin.address);
    await revenueShare.grantRole(await revenueShare.DISTRIBUTOR_ROLE(), distributor.address);

    // Register site + tier
    await registry.registerSite({
      siteId: SITE_ID, name: "IND-001", physicalAddress: "IN",
      latitude: 0n, longitude: 0n, status: 2, registeredAt: 0n,
    });
    await registry.configureTier(SITE_ID, {
      tierId: TIER_MCS, tierType: 0, maxCapacityKwh: 1_000_000n,
      issuedKwh: 0n, redeemedKwh: 0n, pricePerKwh: 5500n,
    });

    const tokenId = encodeTokenId(SITE_ID, TIER_MCS, VINTAGE);
    await token.setMaxCapacity(tokenId, 1_000_000n);

    // KYC alice and bob
    const expiry = (await time.latest()) + 400 * 24 * 3600;
    await compliance.setKyc(alice.address, true);
    await compliance.setKyc(bob.address, true);
    await compliance.setAccreditation(alice.address, true, expiry);
    await compliance.setAccreditation(bob.address, true, expiry);

    // Mint: alice gets 75k, bob gets 25k (75/25 split)
    await token.mintCapacity(alice.address, SITE_ID, TIER_MCS, VINTAGE, 75_000n, "0x");
    await token.mintCapacity(bob.address,   SITE_ID, TIER_MCS, VINTAGE, 25_000n, "0x");
  });

  async function distributeEpoch(grossRevenueCents, distributionUsdcWei) {
    await usdc.connect(distributor).approve(await revenueShare.getAddress(), distributionUsdcWei);
    return revenueShare.connect(distributor).distribute(
      SITE_ID, TIER_MCS, VINTAGE,
      grossRevenueCents,
      distributionUsdcWei
    );
  }

  describe("Distribution", function () {
    it("distributes USDC proportionally (75/25 split)", async function () {
      const totalDist = ethers.parseUnits("3000", 6); // $3,000 USDC
      await distributeEpoch(1_000_000_00n, totalDist);

      const tokenId = encodeTokenId(SITE_ID, TIER_MCS, VINTAGE);
      const epoch = 0n;

      const aliceClaimable = await revenueShare.getClaimable(alice.address, epoch, tokenId);
      const bobClaimable   = await revenueShare.getClaimable(bob.address,   epoch, tokenId);

      // Alice 75%: $2250; Bob 25%: $750
      expect(aliceClaimable).to.equal((totalDist * 75n) / 100n);
      expect(bobClaimable).to.equal((totalDist * 25n) / 100n);
    });

    it("allows holder to claim their share", async function () {
      const totalDist = ethers.parseUnits("1000", 6);
      await distributeEpoch(100_00n, totalDist);

      const tokenId = encodeTokenId(SITE_ID, TIER_MCS, VINTAGE);
      const epoch = 0n;
      const aliceBefore = await usdc.balanceOf(alice.address);

      await revenueShare.connect(alice).claim(epoch, tokenId);

      const aliceAfter = await usdc.balanceOf(alice.address);
      expect(aliceAfter - aliceBefore).to.equal((totalDist * 75n) / 100n);
    });

    it("reverts on double-claim", async function () {
      const totalDist = ethers.parseUnits("1000", 6);
      await distributeEpoch(100_00n, totalDist);

      const tokenId = encodeTokenId(SITE_ID, TIER_MCS, VINTAGE);
      await revenueShare.connect(alice).claim(0n, tokenId);

      await expect(revenueShare.connect(alice).claim(0n, tokenId))
        .to.be.revertedWith("BaskRevenueShare: already claimed");
    });

    it("reverts if holder has no balance", async function () {
      const totalDist = ethers.parseUnits("1000", 6);
      await distributeEpoch(100_00n, totalDist);

      const [,,,, eve] = await ethers.getSigners();
      const tokenId = encodeTokenId(SITE_ID, TIER_MCS, VINTAGE);

      await expect(revenueShare.connect(eve).claim(0n, tokenId))
        .to.be.revertedWith("BaskRevenueShare: no balance");
    });

    it("supports batch claim across multiple epochs", async function () {
      const dist = ethers.parseUnits("1000", 6);
      // Two separate quarterly distributions
      await distributeEpoch(100_00n, dist);
      await distributeEpoch(100_00n, dist);

      const tokenId = encodeTokenId(SITE_ID, TIER_MCS, VINTAGE);
      const aliceBefore = await usdc.balanceOf(alice.address);

      await revenueShare.connect(alice).claimBatch([0n, 1n], [tokenId, tokenId]);

      const aliceAfter = await usdc.balanceOf(alice.address);
      expect(aliceAfter - aliceBefore).to.equal((dist * 2n * 75n) / 100n);
    });

    it("only DISTRIBUTOR_ROLE can call distribute", async function () {
      const totalDist = ethers.parseUnits("1000", 6);
      await usdc.connect(distributor).approve(await revenueShare.getAddress(), totalDist);

      await expect(
        revenueShare.connect(alice).distribute(SITE_ID, TIER_MCS, VINTAGE, 100_00n, totalDist)
      ).to.be.reverted;
    });
  });

  describe("Epoch tracking", function () {
    it("increments epoch on each distribution", async function () {
      expect(await revenueShare.currentEpoch()).to.equal(0n);
      await distributeEpoch(100_00n, ethers.parseUnits("1000", 6));
      expect(await revenueShare.currentEpoch()).to.equal(1n);
      await distributeEpoch(100_00n, ethers.parseUnits("1000", 6));
      expect(await revenueShare.currentEpoch()).to.equal(2n);
    });
  });
});
