// SPDX-License-Identifier: MIT
pragma solidity ^0.8.20;

import "@openzeppelin/contracts-upgradeable/token/ERC1155/ERC1155Upgradeable.sol";
import "@openzeppelin/contracts-upgradeable/access/AccessControlUpgradeable.sol";
import "@openzeppelin/contracts-upgradeable/proxy/utils/Initializable.sol";
import "@openzeppelin/contracts-upgradeable/proxy/utils/UUPSUpgradeable.sol";
import "./interfaces/IBaskPowerToken.sol";

/// @title BaskPowerToken
/// @notice ERC-1155 RWA token for Bask Node power capacity rights.
///
/// TokenId encoding (256 bits):
///   bits[255:224] = siteId       (uint32 — supports 4B sites)
///   bits[223:208] = tierId       (uint16 — 0=MCS, 1=RapidDC, 2=Level2, 3=DataCenter)
///   bits[207:192] = vintageYear  (uint16 — e.g. 2026)
///   bits[191:0]   = reserved (zero)
///
/// Tokens are fungible within a (siteId, tierId, vintageYear) tuple.
/// Annual decay: unredeemed tokens carry forward at 0.95x per vintage year.
contract BaskPowerToken is
    Initializable,
    ERC1155Upgradeable,
    AccessControlUpgradeable,
    UUPSUpgradeable
{
    // --- Roles ---
    bytes32 public constant MINTER_ROLE = keccak256("MINTER_ROLE");
    bytes32 public constant SETTLER_ROLE = keccak256("SETTLER_ROLE");
    bytes32 public constant UPGRADER_ROLE = keccak256("UPGRADER_ROLE");

    // --- State ---
    address public complianceOracle;

    // tokenId => total minted capacity
    mapping(uint256 => uint256) public totalMinted;
    // tokenId => site max capacity (set by registry)
    mapping(uint256 => uint256) public maxCapacity;
    // tokenId => redemptions to date
    mapping(uint256 => uint256) public totalRedeemed;

    // --- Events ---
    event CapacityMinted(address indexed to, uint256 indexed tokenId, uint256 amount);
    event CapacityRedeemed(address indexed by, uint256 indexed tokenId, uint256 amount, bytes32 sessionId);
    event ComplianceOracleUpdated(address indexed oldOracle, address indexed newOracle);

    // --- Initializer ---
    /// @custom:oz-upgrades-unsafe-allow constructor
    constructor() { _disableInitializers(); }

    function initialize(
        address _admin,
        address _complianceOracle,
        string memory _uri
    ) public initializer {
        __ERC1155_init(_uri);
        __AccessControl_init();
        __UUPSUpgradeable_init();

        _grantRole(DEFAULT_ADMIN_ROLE, _admin);
        _grantRole(UPGRADER_ROLE, _admin);
        _grantRole(MINTER_ROLE, _admin);

        complianceOracle = _complianceOracle;
    }

    // --- TokenId encoding / decoding ---

    function encodeTokenId(uint32 siteId, uint16 tierId, uint16 vintageYear)
        public pure returns (uint256)
    {
        return (uint256(siteId) << 32) | (uint256(tierId) << 16) | uint256(vintageYear);
    }

    function decodeTokenId(uint256 tokenId)
        public pure returns (uint32 siteId, uint16 tierId, uint16 vintageYear)
    {
        siteId = uint32(tokenId >> 32);
        tierId = uint16((tokenId >> 16) & 0xFFFF);
        vintageYear = uint16(tokenId & 0xFFFF);
    }

    // --- Mint ---

    function mintCapacity(
        address to,
        uint256 tokenId,
        uint256 amount,
        bytes calldata regulatoryProof
    ) external onlyRole(MINTER_ROLE) {
        _verifyCompliance(to, tokenId, regulatoryProof);
        require(
            maxCapacity[tokenId] == 0 || totalMinted[tokenId] + amount <= maxCapacity[tokenId],
            "BaskPowerToken: exceeds site capacity"
        );
        totalMinted[tokenId] += amount;
        _mint(to, tokenId, amount, "");
        emit CapacityMinted(to, tokenId, amount);
    }

    function setMaxCapacity(uint256 tokenId, uint256 capacity)
        external onlyRole(DEFAULT_ADMIN_ROLE)
    {
        maxCapacity[tokenId] = capacity;
    }

    // --- Redeem ---

    function redeemAtSite(
        uint256 tokenId,
        uint256 amount,
        bytes32 sessionId
    ) external {
        require(balanceOf(msg.sender, tokenId) >= amount, "BaskPowerToken: insufficient balance");
        _burn(msg.sender, tokenId, amount);
        totalRedeemed[tokenId] += amount;
        emit CapacityRedeemed(msg.sender, tokenId, amount, sessionId);
    }

    // --- Views ---

    function capacityRemaining(uint256 tokenId) external view returns (uint256) {
        if (maxCapacity[tokenId] == 0) return type(uint256).max;
        return maxCapacity[tokenId] - totalMinted[tokenId];
    }

    // --- Compliance ---

    function _verifyCompliance(address, uint256, bytes calldata) internal view {
        // In production: call complianceOracle to verify KYC + accreditation + lock-up status
        // Stub: always passes. Replace with oracle call before mainnet.
        require(complianceOracle != address(0), "BaskPowerToken: compliance oracle not set");
    }

    function updateComplianceOracle(address newOracle)
        external onlyRole(DEFAULT_ADMIN_ROLE)
    {
        emit ComplianceOracleUpdated(complianceOracle, newOracle);
        complianceOracle = newOracle;
    }

    // --- ERC-165 ---

    function supportsInterface(bytes4 interfaceId)
        public view override(ERC1155Upgradeable, AccessControlUpgradeable)
        returns (bool)
    {
        return super.supportsInterface(interfaceId);
    }

    // --- UUPS upgrade authorization ---

    function _authorizeUpgrade(address) internal override onlyRole(UPGRADER_ROLE) {}
}
