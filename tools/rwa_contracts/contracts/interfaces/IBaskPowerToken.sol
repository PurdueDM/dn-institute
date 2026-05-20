// SPDX-License-Identifier: MIT
pragma solidity ^0.8.20;

import "@openzeppelin/contracts/token/ERC1155/IERC1155.sol";

/// @title IBaskPowerToken
/// @notice ERC-1155 RWA token representing Bask Node power capacity rights.
/// TokenId encoding: bits[255:224]=siteId, bits[223:208]=tierId, bits[207:192]=vintageYear
interface IBaskPowerToken is IERC1155 {
    // --- Events ---

    event CapacityMinted(address indexed to, uint256 indexed tokenId, uint256 amount);
    event CapacityRedeemed(address indexed by, uint256 indexed tokenId, uint256 amount, bytes32 sessionId);
    event CapacityTransferred(address indexed by, uint256 fromTokenId, uint256 toTokenId, uint256 fromAmount, uint256 toAmount);

    // --- Mint ---

    /// @notice Mint capacity tokens. Requires regulatory proof (KYC/accreditation attestation).
    /// @param to Recipient address
    /// @param tokenId Encoded (siteId, tierId, vintageYear)
    /// @param amount Amount of capacity units to mint (1 unit = 1 MWh for MCS/Rapid/L2; 1 kWh for DC)
    /// @param regulatoryProof Signed attestation from BaskCompliance oracle
    function mintCapacity(
        address to,
        uint256 tokenId,
        uint256 amount,
        bytes calldata regulatoryProof
    ) external;

    // --- Redeem ---

    /// @notice Burn tokens to redeem capacity at the designated site.
    /// @param tokenId Token to redeem
    /// @param amount Amount to redeem
    /// @param sessionId Off-chain charging session ID for SCADA reconciliation
    function redeemAtSite(
        uint256 tokenId,
        uint256 amount,
        bytes32 sessionId
    ) external;

    // --- Flex-point trade ---

    /// @notice Trade tokens between sites/tiers via marketplace exchange rate.
    /// @param fromTokenId Source token
    /// @param toTokenId Destination token
    /// @param fromAmount Amount of source tokens to trade
    /// @return toAmount Amount of destination tokens received
    function transferBetweenTiers(
        uint256 fromTokenId,
        uint256 toTokenId,
        uint256 fromAmount
    ) external returns (uint256 toAmount);

    // --- Views ---

    /// @notice Remaining mintable capacity for a token type (site capacity − already minted)
    function capacityRemaining(uint256 tokenId) external view returns (uint256);

    /// @notice Decode tokenId into human-readable components
    function decodeTokenId(uint256 tokenId)
        external
        pure
        returns (uint32 siteId, uint16 tierId, uint16 vintageYear);

    /// @notice Encode components into a tokenId
    function encodeTokenId(uint32 siteId, uint16 tierId, uint16 vintageYear)
        external
        pure
        returns (uint256 tokenId);
}
