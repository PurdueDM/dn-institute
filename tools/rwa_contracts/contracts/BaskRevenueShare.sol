// SPDX-License-Identifier: MIT
pragma solidity ^0.8.24;

import "@openzeppelin/contracts-upgradeable/proxy/utils/Initializable.sol";
import "@openzeppelin/contracts-upgradeable/proxy/utils/UUPSUpgradeable.sol";
import "@openzeppelin/contracts-upgradeable/access/AccessControlUpgradeable.sol";
import "@openzeppelin/contracts-upgradeable/utils/ReentrancyGuardUpgradeable.sol";
import "@openzeppelin/contracts/token/ERC20/IERC20.sol";
import "@openzeppelin/contracts/token/ERC20/utils/SafeERC20.sol";
import "./interfaces/IBaskPowerToken.sol";

/**
 * @title BaskRevenueShare
 * @notice Distributes 30% of site gross revenue to token holders quarterly.
 *
 * Revenue flow:
 *   Charger payments (off-chain, Stripe/OCPP billing)
 *   → Finance Agent totals quarterly gross per site/tier
 *   → Finance Agent calls distribute() with USDC deposit
 *   → Token holders call claim() to receive proportional share
 *
 * Distribution math:
 *   holder_share = (holder_balance / total_supply) × gross_revenue × share_percent / 100
 */
contract BaskRevenueShare is
    Initializable,
    UUPSUpgradeable,
    AccessControlUpgradeable,
    ReentrancyGuardUpgradeable
{
    using SafeERC20 for IERC20;

    bytes32 public constant UPGRADER_ROLE = keccak256("UPGRADER_ROLE");
    bytes32 public constant DISTRIBUTOR_ROLE = keccak256("DISTRIBUTOR_ROLE");

    IBaskPowerToken public powerToken;
    IERC20 public usdc;

    uint256 public sharePercent; // default: 30

    // epoch → tokenId → total distribution amount (USDC, 6 decimals)
    mapping(uint256 => mapping(uint256 => uint256)) public epochDistributions;

    // epoch → tokenId → holder → claimed
    mapping(uint256 => mapping(uint256 => mapping(address => bool))) public claimed;

    // epoch → tokenId → total supply snapshot at distribution time
    mapping(uint256 => mapping(uint256 => uint256)) public epochTotalSupply;

    // Current epoch number (incremented on each distribution call)
    uint256 public currentEpoch;

    event Distributed(
        uint256 indexed epoch,
        uint256 indexed tokenId,
        uint256 grossRevenueUsd,
        uint256 distributionAmount,
        uint256 totalSupply
    );

    event Claimed(
        uint256 indexed epoch,
        uint256 indexed tokenId,
        address indexed holder,
        uint256 amount
    );

    constructor() { _disableInitializers(); }

    function initialize(
        address _powerToken,
        address _usdc,
        uint256 _sharePercent,
        address admin
    ) public initializer {
        __UUPSUpgradeable_init();
        __AccessControl_init();
        __ReentrancyGuard_init();

        powerToken = IBaskPowerToken(_powerToken);
        usdc = IERC20(_usdc);
        sharePercent = _sharePercent;

        _grantRole(DEFAULT_ADMIN_ROLE, admin);
        _grantRole(UPGRADER_ROLE, admin);
        _grantRole(DISTRIBUTOR_ROLE, admin);
    }

    /**
     * @notice Called by Finance Agent quarterly. Deposits USDC for distribution.
     * @param siteId Site identifier
     * @param tierId Tier identifier (0=MCS, 1=Rapid, 2=L2, 3=DC)
     * @param vintageYear Year tokens were issued
     * @param grossRevenueUsdCents Gross revenue in USD cents (× 100)
     * @param distributionAmount USDC amount to distribute (6 decimals)
     */
    function distribute(
        uint32 siteId,
        uint8 tierId,
        uint16 vintageYear,
        uint256 grossRevenueUsdCents,
        uint256 distributionAmount
    ) external onlyRole(DISTRIBUTOR_ROLE) {
        uint256 tokenId = powerToken.encodeTokenId(siteId, tierId, vintageYear);
        uint256 totalSupply = IERC1155Supply(address(powerToken)).totalSupply(tokenId);
        require(totalSupply > 0, "BaskRevenueShare: no supply for token");

        uint256 epoch = currentEpoch;
        epochDistributions[epoch][tokenId] = distributionAmount;
        epochTotalSupply[epoch][tokenId] = totalSupply;
        currentEpoch++;

        // Pull USDC from distributor
        usdc.safeTransferFrom(msg.sender, address(this), distributionAmount);

        emit Distributed(epoch, tokenId, grossRevenueUsdCents, distributionAmount, totalSupply);
    }

    /**
     * @notice Token holder claims their share for a given epoch.
     * @param epoch The distribution epoch to claim
     * @param tokenId The ERC-1155 tokenId to claim for
     */
    function claim(uint256 epoch, uint256 tokenId) external nonReentrant {
        require(!claimed[epoch][tokenId][msg.sender], "BaskRevenueShare: already claimed");
        require(epochDistributions[epoch][tokenId] > 0, "BaskRevenueShare: nothing to claim");

        uint256 holderBalance = IERC1155(address(powerToken)).balanceOf(msg.sender, tokenId);
        require(holderBalance > 0, "BaskRevenueShare: no balance");

        uint256 totalSupply = epochTotalSupply[epoch][tokenId];
        uint256 totalDist = epochDistributions[epoch][tokenId];
        uint256 holderShare = (holderBalance * totalDist) / totalSupply;

        require(holderShare > 0, "BaskRevenueShare: share rounds to zero");

        claimed[epoch][tokenId][msg.sender] = true;
        usdc.safeTransfer(msg.sender, holderShare);

        emit Claimed(epoch, tokenId, msg.sender, holderShare);
    }

    /**
     * @notice View claimable amount for a holder in a given epoch.
     */
    function getClaimable(
        address holder,
        uint256 epoch,
        uint256 tokenId
    ) external view returns (uint256) {
        if (claimed[epoch][tokenId][holder]) return 0;
        if (epochDistributions[epoch][tokenId] == 0) return 0;

        uint256 holderBalance = IERC1155(address(powerToken)).balanceOf(holder, tokenId);
        if (holderBalance == 0) return 0;

        uint256 totalSupply = epochTotalSupply[epoch][tokenId];
        uint256 totalDist = epochDistributions[epoch][tokenId];
        return (holderBalance * totalDist) / totalSupply;
    }

    /**
     * @notice Batch claim across multiple epochs and tokenIds.
     */
    function claimBatch(
        uint256[] calldata epochs,
        uint256[] calldata tokenIds
    ) external nonReentrant {
        require(epochs.length == tokenIds.length, "BaskRevenueShare: length mismatch");
        uint256 total = 0;
        for (uint256 i = 0; i < epochs.length; i++) {
            uint256 epoch = epochs[i];
            uint256 tokenId = tokenIds[i];
            if (claimed[epoch][tokenId][msg.sender]) continue;
            if (epochDistributions[epoch][tokenId] == 0) continue;
            uint256 holderBalance = IERC1155(address(powerToken)).balanceOf(msg.sender, tokenId);
            if (holderBalance == 0) continue;
            uint256 share = (holderBalance * epochDistributions[epoch][tokenId]) / epochTotalSupply[epoch][tokenId];
            if (share == 0) continue;
            claimed[epoch][tokenId][msg.sender] = true;
            total += share;
            emit Claimed(epoch, tokenId, msg.sender, share);
        }
        if (total > 0) usdc.safeTransfer(msg.sender, total);
    }

    function setSharePercent(uint256 _sharePercent) external onlyRole(DEFAULT_ADMIN_ROLE) {
        require(_sharePercent <= 100, "BaskRevenueShare: invalid percent");
        sharePercent = _sharePercent;
    }

    function _authorizeUpgrade(address newImpl) internal override onlyRole(UPGRADER_ROLE) {}
}

// Minimal interfaces
interface IERC1155 {
    function balanceOf(address account, uint256 id) external view returns (uint256);
}

interface IERC1155Supply {
    function totalSupply(uint256 id) external view returns (uint256);
}
