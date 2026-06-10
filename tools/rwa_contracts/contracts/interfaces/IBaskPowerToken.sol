// SPDX-License-Identifier: MIT
pragma solidity ^0.8.24;

import "@openzeppelin/contracts/token/ERC1155/IERC1155.sol";

/// @title IBaskPowerToken
/// @notice ERC-1155 RWA token representing Bask Node power capacity rights.
/// TokenId encoding: bits[255:224]=siteId, bits[223:208]=tierId, bits[207:192]=vintageYear
///
/// Cross-site / cross-tier trades ("flex-point" swaps) are executed as atomic
/// two-leg transfers through BaskMarketplace.settleOrder — there is no
/// single-call transferBetweenTiers; exchange rates live in the marketplace.
interface IBaskPowerToken is IERC1155 {
    // --- Events ---

    event CapacityMinted(address indexed to, uint256 indexed tokenId, uint256 amount);
    event CapacityRedeemed(address indexed by, uint256 indexed tokenId, uint256 amount, bytes32 sessionId);

    // --- Mint ---

    /// @notice Mint capacity tokens. Requires regulatory proof (KYC/accreditation attestation).
    /// @param to Recipient address
    /// @param tokenId Encoded (siteId, tierId, vintageYear)
    /// @param amount Amount of capacity units to mint (1 unit = 1 kWh)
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

    // --- Views ---

    /// @notice Remaining mintable capacity for a token type (site capacity − already minted)
    function capacityRemaining(uint256 tokenId) external view returns (uint256);

    /// @notice Circulating supply of a token type (minted − burned)
    function totalSupply(uint256 tokenId) external view returns (uint256);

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
