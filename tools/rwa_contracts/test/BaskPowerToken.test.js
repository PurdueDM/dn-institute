const { expect } = require("chai");
const { ethers, upgrades } = require("hardhat");

describe("BaskPowerToken", function () {
  let registry, compliance, token;
  let admin, minter, settler, alice, bob;

  const SITE_ID = 1;
  const TIER_MCS = 0;
  const VINTAGE = 2026;

  function encodeTokenId(siteId, tierId, vintageYear) {
    return (BigInt(siteId) << 32n) | (BigInt(tierId) << 16n) | BigInt(vintageYear);
  }

  beforeEach(async function () {
    [admin, minter, settler, alice, bob] = await ethers.getSigners();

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
      [await registry.getAddress(), await compliance.getAddress(), admin.address],
      { kind: "uups" }
    );

    // Grant roles
    const MINTER_ROLE = await token.MINTER_ROLE();
    const SETTLER_ROLE = await token.SETTLER_ROLE();
    const COMPLIANCE_ADMIN = await compliance.COMPLIANCE_ADMIN();

    await token.connect(admin).grantRole(MINTER_ROLE, minter.address);
    await token.connect(admin).grantRole(SETTLER_ROLE, settler.address);
    await compliance.connect(admin).grantRole(COMPLIANCE_ADMIN, admin.address);

    // Register IND-001 site
    await registry.connect(admin).registerSite({
      siteId: SITE_ID,
      name: "Bask IND-001",
      physicalAddress: "I-65 Exit 130, Whitestown, IN",
      latitude: 39941000n,
      longitude: -86362000n,
      status: 2, // ACTIVE
      registeredAt: 0n,
    });

    // Configure MCS tier for IND-001
    await registry.connect(admin).configureTier(SITE_ID, {
      tierId: TIER_MCS,
      tierType: 0, // MCS
      maxCapacityKwh: ethers.parseUnits("10000000", 0), // 10M kWh
      issuedKwh: 0n,
      redeemedKwh: 0n,
      pricePerKwh: 5500n, // $0.55 = 5500 cents×100
    });

    // Set max capacity in token contract
    const tokenId = encodeTokenId(SITE_ID, TIER_MCS, VINTAGE);
    await token.connect(admin).setMaxCapacity(tokenId, ethers.parseUnits("10000000", 0));

    // KYC + accredit alice and bob
    await compliance.connect(admin).setKyc(alice.address, true);
    await compliance.connect(admin).setKyc(bob.address, true);
    const expiry = Math.floor(Date.now() / 1000) + 365 * 24 * 3600;
    await compliance.connect(admin).setAccreditation(alice.address, true, expiry);
    await compliance.connect(admin).setAccreditation(bob.address, true, expiry);
  });

  describe("Token ID encoding", function () {
    it("encodes and decodes tokenId correctly", async function () {
      const tokenId = encodeTokenId(SITE_ID, TIER_MCS, VINTAGE);
      const [decodedSite, decodedTier, decodedVintage] = await token.decodeTokenId(tokenId);
      expect(decodedSite).to.equal(SITE_ID);
      expect(decodedTier).to.equal(TIER_MCS);
      expect(decodedVintage).to.equal(VINTAGE);
    });

    it("encodeTokenId matches expected value", async function () {
      const onChain = await token.encodeTokenId(SITE_ID, TIER_MCS, VINTAGE);
      const offChain = encodeTokenId(SITE_ID, TIER_MCS, VINTAGE);
      expect(onChain).to.equal(offChain);
    });
  });

  describe("Minting", function () {
    it("allows minter to mint capacity tokens to accredited investor", async function () {
      const tokenId = encodeTokenId(SITE_ID, TIER_MCS, VINTAGE);
      const amount = ethers.parseUnits("100000", 0); // 100,000 kWh

      await expect(
        token.connect(minter).mintCapacity(alice.address, SITE_ID, TIER_MCS, VINTAGE, amount, "0x")
      )
        .to.emit(token, "CapacityMinted")
        .withArgs(alice.address, tokenId, amount);

      expect(await token.balanceOf(alice.address, tokenId)).to.equal(amount);
    });

    it("reverts if non-minter tries to mint", async function () {
      const amount = 100n;
      await expect(
        token.connect(alice).mintCapacity(alice.address, SITE_ID, TIER_MCS, VINTAGE, amount, "0x")
      ).to.be.reverted;
    });

    it("reverts if minting beyond maxCapacity", async function () {
      const tokenId = encodeTokenId(SITE_ID, TIER_MCS, VINTAGE);
      const maxCap = await token.maxCapacity(tokenId);
      const overCap = maxCap + 1n;

      await expect(
        token.connect(minter).mintCapacity(alice.address, SITE_ID, TIER_MCS, VINTAGE, overCap, "0x")
      ).to.be.revertedWith("BaskPowerToken: exceeds site capacity");
    });

    it("reverts minting to non-KYC address", async function () {
      const [, , , , , eve] = await ethers.getSigners();
      await expect(
        token.connect(minter).mintCapacity(eve.address, SITE_ID, TIER_MCS, VINTAGE, 1000n, "0x")
      ).to.be.revertedWith("BaskPowerToken: compliance check failed");
    });
  });

  describe("Redemption", function () {
    let tokenId;
    const mintAmount = 100_000n;

    beforeEach(async function () {
      tokenId = encodeTokenId(SITE_ID, TIER_MCS, VINTAGE);
      await token.connect(minter).mintCapacity(alice.address, SITE_ID, TIER_MCS, VINTAGE, mintAmount, "0x");
    });

    it("allows holder to redeem capacity (burns tokens)", async function () {
      const redeemAmount = 10_000n;

      await expect(token.connect(alice).redeemAtSite(SITE_ID, TIER_MCS, VINTAGE, redeemAmount))
        .to.emit(token, "CapacityRedeemed")
        .withArgs(alice.address, tokenId, redeemAmount);

      expect(await token.balanceOf(alice.address, tokenId)).to.equal(mintAmount - redeemAmount);
    });

    it("reverts if holder has insufficient balance", async function () {
      const tooMuch = mintAmount + 1n;
      await expect(
        token.connect(alice).redeemAtSite(SITE_ID, TIER_MCS, VINTAGE, tooMuch)
      ).to.be.reverted;
    });

    it("reverts if non-holder tries to redeem", async function () {
      await expect(
        token.connect(bob).redeemAtSite(SITE_ID, TIER_MCS, VINTAGE, 1000n)
      ).to.be.reverted;
    });
  });

  describe("Transfer compliance", function () {
    let tokenId;

    beforeEach(async function () {
      tokenId = encodeTokenId(SITE_ID, TIER_MCS, VINTAGE);
      await token.connect(minter).mintCapacity(alice.address, SITE_ID, TIER_MCS, VINTAGE, 50_000n, "0x");
    });

    it("blocks transfer to non-KYC address", async function () {
      const [, , , , , eve] = await ethers.getSigners();
      await expect(
        token.connect(alice).safeTransferFrom(alice.address, eve.address, tokenId, 1000n, "0x")
      ).to.be.revertedWith("BaskPowerToken: compliance check failed");
    });

    it("allows transfer between two accredited KYC investors after lockup", async function () {
      // Fast-forward past 12-month lockup
      await ethers.provider.send("evm_increaseTime", [366 * 24 * 3600]);
      await ethers.provider.send("evm_mine");

      await expect(
        token.connect(alice).safeTransferFrom(alice.address, bob.address, tokenId, 5000n, "0x")
      ).to.not.be.reverted;

      expect(await token.balanceOf(bob.address, tokenId)).to.equal(5000n);
    });

    it("blocks transfer during Reg D lockup period", async function () {
      // Record alice's first purchase
      await compliance.connect(admin).recordFirstPurchase(alice.address);

      // Try to transfer immediately (within 12 months)
      await expect(
        token.connect(alice).safeTransferFrom(alice.address, bob.address, tokenId, 5000n, "0x")
      ).to.be.revertedWith("BaskPowerToken: compliance check failed");
    });
  });

  describe("Max capacity", function () {
    it("allows admin to update max capacity", async function () {
      const tokenId = encodeTokenId(SITE_ID, TIER_MCS, VINTAGE);
      const newMax = 20_000_000n;
      await token.connect(admin).setMaxCapacity(tokenId, newMax);
      expect(await token.maxCapacity(tokenId)).to.equal(newMax);
    });
  });

  describe("Capacity remaining", function () {
    it("returns correct remaining capacity", async function () {
      const tokenId = encodeTokenId(SITE_ID, TIER_MCS, VINTAGE);
      const mintAmount = 30_000n;
      await token.connect(minter).mintCapacity(alice.address, SITE_ID, TIER_MCS, VINTAGE, mintAmount, "0x");

      const remaining = await token.capacityRemaining(alice.address, tokenId);
      expect(remaining).to.equal(mintAmount);
    });
  });
});
