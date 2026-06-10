const { expect } = require("chai");
const { ethers, upgrades } = require("hardhat");
const { time } = require("@nomicfoundation/hardhat-network-helpers");

describe("BaskPowerToken", function () {
  let registry, compliance, token;
  let admin, minter, alice, bob;

  const SITE_ID = 1;
  const TIER_MCS = 0;
  const VINTAGE = 2026;
  const MAX_CAP = 10_000_000n; // 10M kWh

  function encodeTokenId(siteId, tierId, vintageYear) {
    return (BigInt(siteId) << 32n) | (BigInt(tierId) << 16n) | BigInt(vintageYear);
  }

  beforeEach(async function () {
    [admin, minter, alice, bob] = await ethers.getSigners();

    // Deploy BaskRegistry
    const Registry = await ethers.getContractFactory("BaskRegistry");
    registry = await upgrades.deployProxy(Registry, [admin.address], { kind: "uups" });

    // Deploy BaskCompliance
    const Compliance = await ethers.getContractFactory("BaskCompliance");
    compliance = await upgrades.deployProxy(Compliance, [admin.address], { kind: "uups" });

    // Deploy BaskPowerToken
    const Token = await ethers.getContractFactory("BaskPowerToken");
    token = await upgrades.deployProxy(
      Token,
      [admin.address, await compliance.getAddress(), "https://api.bask.energy/token/{id}.json"],
      { kind: "uups" }
    );

    // Grant minter role
    await token.grantRole(await token.MINTER_ROLE(), minter.address);

    // Register IND-001 (becomes siteId 1)
    await registry.registerSite(
      "Bask IND-001 — I-65 Exit 130",
      "Whitestown, IN, USA",
      "39.941,-86.362"
    );
    await registry.configureTier(SITE_ID, TIER_MCS, 0, MAX_CAP, 3, 500);

    // Sync max capacity to token contract
    const tokenId = encodeTokenId(SITE_ID, TIER_MCS, VINTAGE);
    await token.setMaxCapacity(tokenId, MAX_CAP);

    // KYC + accredit alice and bob (MCS tier requires accreditation)
    const expiry = (await time.latest()) + 400 * 24 * 3600;
    await compliance.setKyc(alice.address, true);
    await compliance.setKyc(bob.address, true);
    await compliance.setAccreditation(alice.address, true, expiry);
    await compliance.setAccreditation(bob.address, true, expiry);
  });

  describe("Token ID encoding", function () {
    it("encodes and decodes tokenId correctly", async function () {
      const tokenId = encodeTokenId(SITE_ID, TIER_MCS, VINTAGE);
      const [siteId, tierId, vintage] = await token.decodeTokenId(tokenId);
      expect(siteId).to.equal(SITE_ID);
      expect(tierId).to.equal(TIER_MCS);
      expect(vintage).to.equal(VINTAGE);
    });

    it("on-chain encodeTokenId matches off-chain encoding", async function () {
      const onChain = await token.encodeTokenId(SITE_ID, TIER_MCS, VINTAGE);
      expect(onChain).to.equal(encodeTokenId(SITE_ID, TIER_MCS, VINTAGE));
    });
  });

  describe("Minting", function () {
    it("allows minter to mint to a KYC'd accredited investor", async function () {
      const tokenId = encodeTokenId(SITE_ID, TIER_MCS, VINTAGE);
      const amount = 100_000n;

      await expect(token.connect(minter).mintCapacity(alice.address, tokenId, amount, "0x"))
        .to.emit(token, "CapacityMinted")
        .withArgs(alice.address, tokenId, amount);

      expect(await token.balanceOf(alice.address, tokenId)).to.equal(amount);
      expect(await token["totalSupply(uint256)"](tokenId)).to.equal(amount);
    });

    it("reverts if non-minter tries to mint", async function () {
      const tokenId = encodeTokenId(SITE_ID, TIER_MCS, VINTAGE);
      await expect(
        token.connect(alice).mintCapacity(alice.address, tokenId, 100n, "0x")
      ).to.be.reverted;
    });

    it("reverts when minting beyond maxCapacity", async function () {
      const tokenId = encodeTokenId(SITE_ID, TIER_MCS, VINTAGE);
      await expect(
        token.connect(minter).mintCapacity(alice.address, tokenId, MAX_CAP + 1n, "0x")
      ).to.be.revertedWith("BaskPowerToken: exceeds site capacity");
    });

    it("reverts when minting to a non-KYC address", async function () {
      const [, , , , eve] = await ethers.getSigners();
      const tokenId = encodeTokenId(SITE_ID, TIER_MCS, VINTAGE);
      await expect(
        token.connect(minter).mintCapacity(eve.address, tokenId, 1000n, "0x")
      ).to.be.revertedWith("BaskPowerToken: compliance check failed");
    });

    it("reverts when minting a Reg D tier to a non-accredited investor", async function () {
      const [, , , , eve] = await ethers.getSigners();
      await compliance.setKyc(eve.address, true); // KYC'd but NOT accredited
      const tokenId = encodeTokenId(SITE_ID, TIER_MCS, VINTAGE);
      await expect(
        token.connect(minter).mintCapacity(eve.address, tokenId, 1000n, "0x")
      ).to.be.revertedWith("BaskPowerToken: compliance check failed");
    });
  });

  describe("Redemption", function () {
    const MINT_AMOUNT = 100_000n;
    let tokenId;

    beforeEach(async function () {
      tokenId = encodeTokenId(SITE_ID, TIER_MCS, VINTAGE);
      await token.connect(minter).mintCapacity(alice.address, tokenId, MINT_AMOUNT, "0x");
    });

    it("burns tokens on redemption and emits with session id", async function () {
      const redeemAmount = 10_000n;
      const sessionId = ethers.encodeBytes32String("sess-001");

      await expect(token.connect(alice).redeemAtSite(tokenId, redeemAmount, sessionId))
        .to.emit(token, "CapacityRedeemed")
        .withArgs(alice.address, tokenId, redeemAmount, sessionId);

      expect(await token.balanceOf(alice.address, tokenId)).to.equal(MINT_AMOUNT - redeemAmount);
      expect(await token.totalRedeemed(tokenId)).to.equal(redeemAmount);
      expect(await token["totalSupply(uint256)"](tokenId)).to.equal(MINT_AMOUNT - redeemAmount);
    });

    it("allows redemption even during Reg D lock-up (consumption is not resale)", async function () {
      await compliance.recordFirstPurchase(alice.address);
      const sessionId = ethers.encodeBytes32String("sess-002");
      await expect(
        token.connect(alice).redeemAtSite(tokenId, 5_000n, sessionId)
      ).to.not.be.reverted;
    });

    it("reverts when redeeming more than balance", async function () {
      const sessionId = ethers.encodeBytes32String("sess-003");
      await expect(
        token.connect(alice).redeemAtSite(tokenId, MINT_AMOUNT + 1n, sessionId)
      ).to.be.revertedWith("BaskPowerToken: insufficient balance");
    });

    it("reverts when a non-holder tries to redeem", async function () {
      const sessionId = ethers.encodeBytes32String("sess-004");
      await expect(
        token.connect(bob).redeemAtSite(tokenId, 1_000n, sessionId)
      ).to.be.revertedWith("BaskPowerToken: insufficient balance");
    });
  });

  describe("Transfer compliance", function () {
    let tokenId;

    beforeEach(async function () {
      tokenId = encodeTokenId(SITE_ID, TIER_MCS, VINTAGE);
      await token.connect(minter).mintCapacity(alice.address, tokenId, 50_000n, "0x");
    });

    it("blocks transfer to a non-KYC address", async function () {
      const [, , , , eve] = await ethers.getSigners();
      await expect(
        token.connect(alice).safeTransferFrom(alice.address, eve.address, tokenId, 1000n, "0x")
      ).to.be.revertedWith("BaskPowerToken: compliance check failed");
    });

    it("blocks transfer during the Reg D 12-month lock-up", async function () {
      await compliance.recordFirstPurchase(alice.address);
      await expect(
        token.connect(alice).safeTransferFrom(alice.address, bob.address, tokenId, 5000n, "0x")
      ).to.be.revertedWith("BaskPowerToken: compliance check failed");
    });

    it("allows transfer between accredited investors after lock-up expires", async function () {
      await compliance.recordFirstPurchase(alice.address);
      await time.increase(366 * 24 * 3600);

      // Re-extend bob's accreditation so it isn't expired after time travel
      const newExpiry = (await time.latest()) + 400 * 24 * 3600;
      await compliance.setAccreditation(bob.address, true, newExpiry);

      await token.connect(alice).safeTransferFrom(alice.address, bob.address, tokenId, 5000n, "0x");
      expect(await token.balanceOf(bob.address, tokenId)).to.equal(5000n);
    });

    it("blocks transfer to a sanctioned address", async function () {
      await compliance.setSanctioned(bob.address, true);
      await expect(
        token.connect(alice).safeTransferFrom(alice.address, bob.address, tokenId, 1000n, "0x")
      ).to.be.revertedWith("BaskPowerToken: compliance check failed");
    });
  });

  describe("Capacity accounting", function () {
    it("tracks remaining mintable capacity", async function () {
      const tokenId = encodeTokenId(SITE_ID, TIER_MCS, VINTAGE);
      expect(await token.capacityRemaining(tokenId)).to.equal(MAX_CAP);

      await token.connect(minter).mintCapacity(alice.address, tokenId, 30_000n, "0x");
      expect(await token.capacityRemaining(tokenId)).to.equal(MAX_CAP - 30_000n);
    });

    it("admin can update max capacity", async function () {
      const tokenId = encodeTokenId(SITE_ID, TIER_MCS, VINTAGE);
      await token.setMaxCapacity(tokenId, 20_000_000n);
      expect(await token.maxCapacity(tokenId)).to.equal(20_000_000n);
    });
  });

  describe("Registry integration", function () {
    it("registered IND-001 with correct tier config", async function () {
      const site = await registry.getSite(SITE_ID);
      expect(site.name).to.contain("IND-001");

      const tier = await registry.getTier(SITE_ID, TIER_MCS);
      expect(tier.maxCapacityUnits).to.equal(MAX_CAP);
      expect(tier.chargerCount).to.equal(3);
      expect(tier.chargerKw).to.equal(500);
    });
  });
});
