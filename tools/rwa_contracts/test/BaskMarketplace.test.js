const { expect } = require("chai");
const { ethers, upgrades } = require("hardhat");
const { time } = require("@nomicfoundation/hardhat-network-helpers");

describe("BaskMarketplace", function () {
  let registry, compliance, token, marketplace;
  let admin, alice, bob, treasury;

  const SITE_ID = 1;
  const TIER_MCS = 0;
  const VINTAGE = 2026;
  const PLATFORM_FEE_BPS = 250n; // 2.5%

  function encodeTokenId(siteId, tierId, vintageYear) {
    return (BigInt(siteId) << 32n) | (BigInt(tierId) << 16n) | BigInt(vintageYear);
  }

  async function buildOrder(overrides = {}) {
    const deadline = (await time.latest()) + 3600;
    return {
      seller: alice.address,
      buyer: bob.address,
      fromTokenId: encodeTokenId(SITE_ID, TIER_MCS, VINTAGE),
      toTokenId: 0n,
      fromAmount: 10_000n,
      toAmount: 0n,
      platformFeeBps: PLATFORM_FEE_BPS,
      nonce: 0n,
      deadline: BigInt(deadline),
      ...overrides,
    };
  }

  async function signOrder(order, signer) {
    const domain = {
      name: "BaskMarketplace",
      version: "1",
      chainId: (await ethers.provider.getNetwork()).chainId,
      verifyingContract: await marketplace.getAddress(),
    };
    const types = {
      Order: [
        { name: "seller",         type: "address" },
        { name: "buyer",          type: "address" },
        { name: "fromTokenId",    type: "uint256" },
        { name: "toTokenId",      type: "uint256" },
        { name: "fromAmount",     type: "uint256" },
        { name: "toAmount",       type: "uint256" },
        { name: "platformFeeBps", type: "uint256" },
        { name: "nonce",          type: "uint256" },
        { name: "deadline",       type: "uint256" },
      ],
    };
    return signer.signTypedData(domain, types, order);
  }

  beforeEach(async function () {
    [admin, alice, bob, treasury] = await ethers.getSigners();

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

    const Marketplace = await ethers.getContractFactory("BaskMarketplace");
    marketplace = await upgrades.deployProxy(
      Marketplace,
      [await token.getAddress(), treasury.address, PLATFORM_FEE_BPS, admin.address],
      { kind: "uups" }
    );

    await token.grantRole(await token.MINTER_ROLE(), admin.address);
    await token.grantRole(await token.SETTLER_ROLE(), await marketplace.getAddress());

    await registry.registerSite("Bask IND-001", "Whitestown, IN", "39.94,-86.36");
    await registry.configureTier(SITE_ID, TIER_MCS, 0, 1_000_000n, 3, 500);

    const tokenId = encodeTokenId(SITE_ID, TIER_MCS, VINTAGE);
    await token.setMaxCapacity(tokenId, 1_000_000n);

    // KYC + accredit alice, bob, AND the treasury (fee recipient on a Reg D tier)
    const expiry = (await time.latest()) + 400 * 24 * 3600;
    for (const who of [alice, bob, treasury]) {
      await compliance.setKyc(who.address, true);
      await compliance.setAccreditation(who.address, true, expiry);
    }

    // Mint 100k kWh to alice. No recordFirstPurchase ⇒ lock-up not started,
    // so secondary transfers are permitted (primary-market test scenario).
    await token.mintCapacity(alice.address, tokenId, 100_000n, "0x");

    // Both parties approve the marketplace as operator
    await token.connect(alice).setApprovalForAll(await marketplace.getAddress(), true);
    await token.connect(bob).setApprovalForAll(await marketplace.getAddress(), true);
  });

  describe("Order settlement", function () {
    it("settles a matched order with valid signatures and takes the 2.5% fee", async function () {
      const tokenId = encodeTokenId(SITE_ID, TIER_MCS, VINTAGE);
      const order = await buildOrder();
      const sellerSig = await signOrder(order, alice);
      const buyerSig = await signOrder(order, bob);

      const aliceBefore = await token.balanceOf(alice.address, tokenId);

      await expect(marketplace.settleOrder(order, sellerSig, buyerSig))
        .to.emit(marketplace, "OrderFilled");

      const fee = (order.fromAmount * PLATFORM_FEE_BPS) / 10_000n; // 250
      expect(await token.balanceOf(alice.address, tokenId)).to.equal(aliceBefore - order.fromAmount);
      expect(await token.balanceOf(bob.address, tokenId)).to.equal(order.fromAmount - fee);
      expect(await token.balanceOf(treasury.address, tokenId)).to.equal(fee);
    });

    it("rejects a replayed order", async function () {
      const order = await buildOrder();
      const sellerSig = await signOrder(order, alice);
      const buyerSig = await signOrder(order, bob);

      await marketplace.settleOrder(order, sellerSig, buyerSig);
      await expect(marketplace.settleOrder(order, sellerSig, buyerSig))
        .to.be.revertedWith("BaskMarketplace: already filled");
    });

    it("rejects an expired order", async function () {
      const order = await buildOrder({ deadline: BigInt((await time.latest()) - 1) });
      const sellerSig = await signOrder(order, alice);
      const buyerSig = await signOrder(order, bob);

      await expect(marketplace.settleOrder(order, sellerSig, buyerSig))
        .to.be.revertedWith("BaskMarketplace: order expired");
    });

    it("rejects an invalid seller signature", async function () {
      const order = await buildOrder();
      const wrongSig = await signOrder(order, bob); // bob signing as alice
      const buyerSig = await signOrder(order, bob);

      await expect(marketplace.settleOrder(order, wrongSig, buyerSig))
        .to.be.revertedWith("BaskMarketplace: invalid seller sig");
    });

    it("rejects a stale platform fee", async function () {
      const order = await buildOrder({ platformFeeBps: 100n });
      const sellerSig = await signOrder(order, alice);
      const buyerSig = await signOrder(order, bob);

      await expect(marketplace.settleOrder(order, sellerSig, buyerSig))
        .to.be.revertedWith("BaskMarketplace: fee mismatch");
    });

    it("rejects settlement when paused", async function () {
      await marketplace.pause();
      const order = await buildOrder();
      const sellerSig = await signOrder(order, alice);
      const buyerSig = await signOrder(order, bob);

      await expect(marketplace.settleOrder(order, sellerSig, buyerSig)).to.be.reverted;
    });
  });

  describe("Order cancellation", function () {
    it("seller can cancel an open order; it can no longer be settled", async function () {
      const order = await buildOrder();
      const sellerSig = await signOrder(order, alice);
      const buyerSig = await signOrder(order, bob);

      await expect(marketplace.connect(alice).cancelOrder(order))
        .to.emit(marketplace, "OrderCancelled");

      await expect(marketplace.settleOrder(order, sellerSig, buyerSig))
        .to.be.revertedWith("BaskMarketplace: already filled");
    });

    it("non-seller cannot cancel", async function () {
      const order = await buildOrder();
      await expect(marketplace.connect(bob).cancelOrder(order))
        .to.be.revertedWith("BaskMarketplace: not seller");
    });
  });

  describe("Admin", function () {
    it("admin can update platform fee within the 5% cap", async function () {
      await marketplace.setPlatformFee(300);
      expect(await marketplace.platformFeeBps()).to.equal(300);
    });

    it("cannot set fee above 5%", async function () {
      await expect(marketplace.setPlatformFee(501))
        .to.be.revertedWith("BaskMarketplace: fee too high");
    });

    it("non-admin cannot update the fee", async function () {
      await expect(marketplace.connect(alice).setPlatformFee(300)).to.be.reverted;
    });
  });
});
