// SPDX-License-Identifier: MIT
pragma solidity ^0.8.24;

import "@openzeppelin/contracts-upgradeable/proxy/utils/Initializable.sol";
import "@openzeppelin/contracts-upgradeable/proxy/utils/UUPSUpgradeable.sol";
import "@openzeppelin/contracts-upgradeable/access/AccessControlUpgradeable.sol";
import "@openzeppelin/contracts-upgradeable/utils/ReentrancyGuardUpgradeable.sol";
import "@openzeppelin/contracts-upgradeable/utils/PausableUpgradeable.sol";
import "@openzeppelin/contracts/utils/cryptography/ECDSA.sol";
import "@openzeppelin/contracts/utils/cryptography/EIP712.sol";
import "../interfaces/IBaskPowerToken.sol";

/**
 * @title BaskMarketplace
 * @notice On-chain settlement for the Bask flex-point trading system.
 *
 * Architecture: off-chain order matching (centralized for speed) + on-chain settlement
 * (for trust and auditability). Both parties sign a matched order off-chain using
 * EIP-712 structured data. The settlement contract validates signatures and executes
 * the atomic token swap.
 *
 * Platform fee: 2.5% of notional trade value, collected in USDC, forwarded to treasury.
 */
contract BaskMarketplace is
    Initializable,
    UUPSUpgradeable,
    AccessControlUpgradeable,
    ReentrancyGuardUpgradeable,
    PausableUpgradeable,
    EIP712
{
    using ECDSA for bytes32;

    bytes32 public constant UPGRADER_ROLE = keccak256("UPGRADER_ROLE");
    bytes32 public constant SETTLER_ROLE = keccak256("SETTLER_ROLE");

    // EIP-712 typehash for order struct
    bytes32 public constant ORDER_TYPEHASH = keccak256(
        "Order(address seller,address buyer,uint256 fromTokenId,uint256 toTokenId,"
        "uint256 fromAmount,uint256 toAmount,uint256 platformFeeBps,uint256 nonce,uint256 deadline)"
    );

    IBaskPowerToken public powerToken;
    address public treasury;
    uint256 public platformFeeBps; // basis points; 250 = 2.5%

    // Decay rate: 500 basis points per year (5% / year)
    uint256 public constant DECAY_BPS_PER_YEAR = 500;
    uint256 public constant BPS_BASE = 10_000;

    // Nonce tracking per address to prevent replay
    mapping(address => uint256) public nonces;

    // Filled orders (hash → filled)
    mapping(bytes32 => bool) public filledOrders;

    struct Order {
        address seller;
        address buyer;
        uint256 fromTokenId;   // seller's token
        uint256 toTokenId;     // buyer's token (or 0 for USDC purchase)
        uint256 fromAmount;    // kWh of seller's token
        uint256 toAmount;      // kWh of buyer's token (after exchange rate)
        uint256 platformFeeBps;
        uint256 nonce;
        uint256 deadline;
    }

    event OrderFilled(
        bytes32 indexed orderHash,
        address indexed seller,
        address indexed buyer,
        uint256 fromTokenId,
        uint256 toTokenId,
        uint256 fromAmount,
        uint256 toAmount,
        uint256 platformFee
    );

    event OrderCancelled(bytes32 indexed orderHash, address indexed canceller);

    constructor() EIP712("BaskMarketplace", "1") {
        _disableInitializers();
    }

    function initialize(
        address _powerToken,
        address _treasury,
        uint256 _platformFeeBps,
        address admin
    ) public initializer {
        __UUPSUpgradeable_init();
        __AccessControl_init();
        __ReentrancyGuard_init();
        __Pausable_init();

        powerToken = IBaskPowerToken(_powerToken);
        treasury = _treasury;
        platformFeeBps = _platformFeeBps;

        _grantRole(DEFAULT_ADMIN_ROLE, admin);
        _grantRole(UPGRADER_ROLE, admin);
        _grantRole(SETTLER_ROLE, admin);
    }

    /**
     * @notice Settle a matched order. Both seller and buyer must have signed the Order struct.
     * @param order The matched order
     * @param sellerSig EIP-712 signature from the seller
     * @param buyerSig EIP-712 signature from the buyer
     */
    function settleOrder(
        Order calldata order,
        bytes calldata sellerSig,
        bytes calldata buyerSig
    ) external nonReentrant whenNotPaused {
        require(block.timestamp <= order.deadline, "BaskMarketplace: order expired");
        require(order.platformFeeBps == platformFeeBps, "BaskMarketplace: fee mismatch");

        bytes32 orderHash = _hashOrder(order);
        require(!filledOrders[orderHash], "BaskMarketplace: already filled");

        // Verify both signatures
        address recoveredSeller = orderHash.recover(sellerSig);
        address recoveredBuyer = orderHash.recover(buyerSig);
        require(recoveredSeller == order.seller, "BaskMarketplace: invalid seller sig");
        require(recoveredBuyer == order.buyer, "BaskMarketplace: invalid buyer sig");

        // Check nonces match
        require(order.nonce == nonces[order.seller], "BaskMarketplace: invalid nonce");
        nonces[order.seller]++;

        filledOrders[orderHash] = true;

        // Apply decay to from/to amounts
        uint256 decayedFromAmount = _applyDecay(order.fromTokenId, order.fromAmount);
        uint256 decayedToAmount = _applyDecay(order.toTokenId, order.toAmount);

        // Execute atomic swap: seller transfers fromToken → buyer; buyer transfers toToken → seller
        // Platform fee deducted from seller's transfer (fromAmount includes fee allocation)
        uint256 feeAmount = (decayedFromAmount * order.platformFeeBps) / BPS_BASE;
        uint256 sellerNetAmount = decayedFromAmount - feeAmount;

        // Transfer seller's tokens: net to buyer, fee to treasury
        IERC1155(address(powerToken)).safeTransferFrom(
            order.seller, order.buyer, order.fromTokenId, sellerNetAmount, ""
        );
        if (feeAmount > 0) {
            IERC1155(address(powerToken)).safeTransferFrom(
                order.seller, treasury, order.fromTokenId, feeAmount, ""
            );
        }

        // Transfer buyer's tokens to seller (if token-for-token swap)
        if (order.toTokenId != 0 && decayedToAmount > 0) {
            IERC1155(address(powerToken)).safeTransferFrom(
                order.buyer, order.seller, order.toTokenId, decayedToAmount, ""
            );
        }

        emit OrderFilled(
            orderHash,
            order.seller,
            order.buyer,
            order.fromTokenId,
            order.toTokenId,
            sellerNetAmount,
            decayedToAmount,
            feeAmount
        );
    }

    /**
     * @notice Cancel an order by marking its hash as filled. Only the seller can cancel.
     */
    function cancelOrder(Order calldata order) external {
        require(msg.sender == order.seller, "BaskMarketplace: not seller");
        bytes32 orderHash = _hashOrder(order);
        require(!filledOrders[orderHash], "BaskMarketplace: already filled");
        filledOrders[orderHash] = true;
        nonces[order.seller]++;
        emit OrderCancelled(orderHash, msg.sender);
    }

    /**
     * @dev Apply annual decay to token amount based on vintage year.
     * Tokens issued in earlier years have proportionally less value.
     * Formula: amount × 0.95^(currentYear - vintageYear)
     */
    function _applyDecay(uint256 tokenId, uint256 amount) internal view returns (uint256) {
        (, , uint16 vintageYear) = powerToken.decodeTokenId(tokenId);
        uint256 currentYear = (block.timestamp / 365 days) + 1970;
        if (currentYear <= vintageYear) return amount;
        uint256 yearsElapsed = currentYear - vintageYear;
        // 0.95^n using BPS math: multiply by (9500/10000) per year
        uint256 result = amount;
        for (uint256 i = 0; i < yearsElapsed && i < 30; i++) {
            result = (result * (BPS_BASE - DECAY_BPS_PER_YEAR)) / BPS_BASE;
        }
        return result;
    }

    function _hashOrder(Order calldata order) internal view returns (bytes32) {
        return _hashTypedDataV4(keccak256(abi.encode(
            ORDER_TYPEHASH,
            order.seller,
            order.buyer,
            order.fromTokenId,
            order.toTokenId,
            order.fromAmount,
            order.toAmount,
            order.platformFeeBps,
            order.nonce,
            order.deadline
        )));
    }

    function setPlatformFee(uint256 _feeBps) external onlyRole(DEFAULT_ADMIN_ROLE) {
        require(_feeBps <= 500, "BaskMarketplace: fee too high"); // max 5%
        platformFeeBps = _feeBps;
    }

    function setTreasury(address _treasury) external onlyRole(DEFAULT_ADMIN_ROLE) {
        require(_treasury != address(0), "BaskMarketplace: zero address");
        treasury = _treasury;
    }

    function pause() external onlyRole(DEFAULT_ADMIN_ROLE) { _pause(); }
    function unpause() external onlyRole(DEFAULT_ADMIN_ROLE) { _unpause(); }

    function _authorizeUpgrade(address newImpl) internal override onlyRole(UPGRADER_ROLE) {}
}

// Minimal IERC1155 interface for safeTransferFrom
interface IERC1155 {
    function safeTransferFrom(address from, address to, uint256 id, uint256 amount, bytes calldata data) external;
}
