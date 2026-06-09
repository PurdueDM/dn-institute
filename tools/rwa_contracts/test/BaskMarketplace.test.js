const { expect } = require("chai");
const { ethers, upgrades } = require("hardhat");
const { time } = require("@nomicfoundation/hardhat-network-helpers");

describe("BaskMarketplace", function () {
  let registry, compliance, token, marketplace;
  let admin, alice, bob, treasury;

  const SITE_ID = 1;
  const TIER_MCS = 0;
  const VINTAGE = 2026;
  const PLATFORM_FEE_BPS = 250; // 2.5%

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
        { name: "seller",          type: "address"  },
        { name: "buyer",           type: "address"  },
        { name: "fromTokenId",     type: "uint256"  },
        { name: "toTokenId",       type: "uint256"  },
        { name: "fromAmount",      type: "uint256"  },
        { name: "toAmount",        type: "uint256"  },
        { name: "platformFeeBps",  type: "uint256"  },
        { name: "nonce",           type: "uint256"  },
        { name: "deadline",        type: "uint256"  },
      ],
    };
    return signer.signTypedData(domain, types, order);
  }

  beforeEach(async function () {
    [admin, alice, bob, treasury] = await ethers.getSigners();

    // Deploy contracts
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

    const Marketplace = await ethers.getContractFactory("BaskMarketplace");
    marketplace       = await upgrades.deployProxy(
      Marketplace,
      [await token.getAddress(), treasury.address, PLATFORM_FEE_BPS, admin.address],
      { kind: "uups" }
    );

    // Roles
    await token.grantRole(await token.MINTER_ROLE(), admin.address);
    await token.grantRole(await token.SETTLER_ROLE(), await marketplace.getAddress());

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

    // KYC + accredit alice and bob
    const expiry = (await time.latest()) + 400 * 24 * 3600;
    await compliance.setKyc(alice.address, true);
    await compliance.setKyc(bob.address, true);
    await compliance.setAccreditation(alice.address, true, expiry);
    await compliance.setAccreditation(bob.address, true, expiry);

    // Mint 100k kWh to alice, fast-forward past Reg D lockup
    await token.mintCapacity(alice.address, SITE_ID, TIER_MCS, VINTAGE, 100_000n, "0x");
    await time.increase(366 * 24 * 3600);
  });

  describe("Order settlement", function () {
    it("settles a matched order with valid signatures", async function () {
      const tokenId = encodeTokenId(SITE_ID, TIER_MCS, VINTAGE);
      const order   = await buildOrder();
      const sellerSig = await signOrder(order, alice);
      const buyerSig  = await signOrder(order, bob);

      const aliceBefore   = await token.balanceOf(alice.address, tokenId);
      const treasuryBefore = await token.balanceOf(treasury.address, tokenId);

      await expect(marketplace.settleOrder(order, sellerSig, buyerSig))
        .to.emit(marketplace, "OrderFilled");

      // Alice transferred 10_000; 2.5% fee = 250 to treasury; 9750 to bob
      const fee = (order.fromAmount * BigInt(PLATFORM_FEE_BPS)) / 10_000n;
      expect(await token.balanceOf(alice.address, tokenId))
        .to.equal(aliceBefore - order.fromAmount);
      expect(await token.balanceOf(bob.address, tokenId))
        .to.equal(order.fromAmount - fee);
      expect(await token.balanceOf(treasury.address, tokenId))
        .to.equal(treasuryBefore + fee);
    });

    it("reverts if order is replayed", async function () {
      const order = await buildOrder();
      const sellerSig = await signOrder(order, alice);
      const buyerSig  = await signOrder(order, bob);

      await marketplace.settleOrder(order, sellerSig, buyerSig);
      await expect(marketplace.settleOrder(order, sellerSig, buyerSig))
        .to.be.revertedWith("BaskMarketplace: already filled");
    });

    it("reverts if deadline has passed", async function () {
      const pastDeadline = BigInt((await time.latest()) - 1);
      const order = await buildOrder({ deadline: pastDeadline });
      const sellerSig = await signOrder(order, alice);
      const buyerSig  = await signOrder(order, bob);

      await expect(marketplace.settleOrder(order, sellerSig, buyerSig))
        .to.be.revertedWith("BaskMarketplace: order expired");
    });

    it("reverts if seller signature is invalid", async function () {
      const order = await buildOrder();
      const wrongSig = await signOrder(order, bob);  // bob signing as alice
      const buyerSig = await signOrder(order, bob);

      await expect(marketplace.settleOrder(order, wrongSig, buyerSig))
        .to.be.revertedWith("BaskMarketplace: invalid seller sig");
    });

    it("reverts if platform fee bps does not match contract", async function () {
      const order = await buildOrder({ platformFeeBps: 100n });  // wrong fee
      const sellerSig = await signOrder(order, alice);
      const buyerSig  = await signOrder(order, bob);

      await expect(marketplace.settleOrder(order, sellerSig, buyerSig))
        .to.be.revertedWith("BaskMarketplace: fee mismatch");
    });
  });

  describe("Order cancellation", function () {
    it("seller can cancel an open order", async function () {
      const order = await buildOrder();
      await expect(marketplace.connect(alice).cancelOrder(order))
        .to.emit(marketplace, "OrderCancelled");
    });

    it("non-seller cannot cancel", async function () {
      const order = await buildOrder();
      await expect(marketplace.connect(bob).cancelOrder(order))
        .to.be.revertedWith("BaskMarketplace: not seller");
    });
  });

  describe("Admin", function () {
    it("admin can update platform fee", async function () {
      await marketplace.connect(admin).setPlatformFee(300);
      expect(await marketplace.platformFeeBps()).to.equal(300);
    });

    it("cannot set fee above 5%", async function () {
      await expect(marketplace.connect(admin).setPlatformFee(501))
        .to.be.revertedWith("BaskMarketplace: fee too high");
    });
  });
});
