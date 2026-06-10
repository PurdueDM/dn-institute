// SPDX-License-Identifier: MIT
pragma solidity ^0.8.24;

/**
 * @title IMarketplace
 * @notice Interface for the Bask flex-point trading marketplace.
 */
interface IMarketplace {
    struct Order {
        address seller;
        address buyer;
        uint256 fromTokenId;
        uint256 toTokenId;
        uint256 fromAmount;
        uint256 toAmount;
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

    function settleOrder(
        Order calldata order,
        bytes calldata sellerSig,
        bytes calldata buyerSig
    ) external;

    function cancelOrder(Order calldata order) external;

    function platformFeeBps() external view returns (uint256);

    function filledOrders(bytes32 orderHash) external view returns (bool);

    function nonces(address seller) external view returns (uint256);
}
