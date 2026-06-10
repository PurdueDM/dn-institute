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

    // Mock USDC (6 decimals)
    const MockERC20 = await ethers.getContractFactory("MockERC20");
    usdc = await MockERC20.deploy("USD Coin", "USDC", 6);
    await usdc.mint(distributor.address, ethers.parseUnits("1000000", 6));

    const Registry = await ethers.getContractFactory("BaskRegistry");
    registry = await upgrades.deployProxy(Registry, [admin.address], { kind: "uups" });

    const Compliance = await ethers.getContractFactory("BaskCompliance");
    compliance = await upgrades.deployProxy(Compliance, [admin.address], { kind: "uups" });

    const Token = await ethers.getContractFactory("BaskPowerToken");
    token = await upgrades.deployProxy(
      Token,
      [admin.address, await compliance.getAddress(), "https://api.bask.energy/token/{id}.json"],
      { kind: "uups" }
    );

    const RevenueShare = await ethers.getContractFactory("BaskRevenueShare");
    revenueShare = await upgrades.deployProxy(
      RevenueShare,
      [await token.getAddress(), await usdc.getAddress(), SHARE_PCT, admin.address],
      { kind: "uups" }
    );

    await token.grantRole(await token.MINTER_ROLE(), admin.address);
    await revenueShare.grantRole(await revenueShare.DISTRIBUTOR_ROLE(), distributor.address);

    await registry.registerSite("Bask IND-001", "Whitestown, IN", "39.94,-86.36");
    await registry.configureTier(SITE_ID, TIER_MCS, 0, 1_000_000n, 3, 500);

    const tokenId = encodeTokenId(SITE_ID, TIER_MCS, VINTAGE);
    await token.setMaxCapacity(tokenId, 1_000_000n);

    // KYC + accredit alice and bob
    const expiry = (await time.latest()) + 400 * 24 * 3600;
    for (const who of [alice, bob]) {
      await compliance.setKyc(who.address, true);
      await compliance.setAccreditation(who.address, true, expiry);
    }

    // 75/25 holder split
    await token.mintCapacity(alice.address, tokenId, 75_000n, "0x");
    await token.mintCapacity(bob.address, tokenId, 25_000n, "0x");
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
      expect(await revenueShare.getClaimable(alice.address, 0n, tokenId))
        .to.equal((totalDist * 75n) / 100n);
      expect(await revenueShare.getClaimable(bob.address, 0n, tokenId))
        .to.equal((totalDist * 25n) / 100n);
    });

    it("pays the holder on claim", async function () {
      const totalDist = ethers.parseUnits("1000", 6);
      await distributeEpoch(100_00n, totalDist);

      const tokenId = encodeTokenId(SITE_ID, TIER_MCS, VINTAGE);
      const before = await usdc.balanceOf(alice.address);

      await revenueShare.connect(alice).claim(0n, tokenId);

      expect((await usdc.balanceOf(alice.address)) - before)
        .to.equal((totalDist * 75n) / 100n);
    });

    it("rejects double-claim", async function () {
      const totalDist = ethers.parseUnits("1000", 6);
      await distributeEpoch(100_00n, totalDist);

      const tokenId = encodeTokenId(SITE_ID, TIER_MCS, VINTAGE);
      await revenueShare.connect(alice).claim(0n, tokenId);

      await expect(revenueShare.connect(alice).claim(0n, tokenId))
        .to.be.revertedWith("BaskRevenueShare: already claimed");
    });

    it("rejects claim from an address with no balance", async function () {
      const totalDist = ethers.parseUnits("1000", 6);
      await distributeEpoch(100_00n, totalDist);

      const [, , , , eve] = await ethers.getSigners();
      const tokenId = encodeTokenId(SITE_ID, TIER_MCS, VINTAGE);

      await expect(revenueShare.connect(eve).claim(0n, tokenId))
        .to.be.revertedWith("BaskRevenueShare: no balance");
    });

    it("supports batch claim across multiple epochs", async function () {
      const dist = ethers.parseUnits("1000", 6);
      await distributeEpoch(100_00n, dist); // epoch 0
      await distributeEpoch(100_00n, dist); // epoch 1

      const tokenId = encodeTokenId(SITE_ID, TIER_MCS, VINTAGE);
      const before = await usdc.balanceOf(alice.address);

      await revenueShare.connect(alice).claimBatch([0n, 1n], [tokenId, tokenId]);

      expect((await usdc.balanceOf(alice.address)) - before)
        .to.equal((dist * 2n * 75n) / 100n);
    });

    it("only DISTRIBUTOR_ROLE can distribute", async function () {
      const totalDist = ethers.parseUnits("1000", 6);
      await usdc.connect(distributor).approve(await revenueShare.getAddress(), totalDist);

      await expect(
        revenueShare.connect(alice).distribute(SITE_ID, TIER_MCS, VINTAGE, 100_00n, totalDist)
      ).to.be.reverted;
    });

    it("rejects distribution for a token with no supply", async function () {
      const totalDist = ethers.parseUnits("1000", 6);
      await usdc.connect(distributor).approve(await revenueShare.getAddress(), totalDist);

      // Vintage 2030 was never minted
      await expect(
        revenueShare.connect(distributor).distribute(SITE_ID, TIER_MCS, 2030, 100_00n, totalDist)
      ).to.be.revertedWith("BaskRevenueShare: no supply for token");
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
