// SPDX-License-Identifier: MIT
pragma solidity ^0.8.20;

import "@openzeppelin/contracts-upgradeable/access/AccessControlUpgradeable.sol";
import "@openzeppelin/contracts-upgradeable/proxy/utils/Initializable.sol";
import "@openzeppelin/contracts-upgradeable/proxy/utils/UUPSUpgradeable.sol";

/// @title BaskRegistry
/// @notice Authoritative registry of Bask Node sites, tiers, and capacity limits.
contract BaskRegistry is Initializable, AccessControlUpgradeable, UUPSUpgradeable {
    bytes32 public constant REGISTRAR_ROLE = keccak256("REGISTRAR_ROLE");
    bytes32 public constant UPGRADER_ROLE = keccak256("UPGRADER_ROLE");

    enum SiteStatus { Pending, Active, Paused, Decommissioned }
    enum TierType { MCS, RapidDC, Level2, DataCenter }

    struct Site {
        uint32 siteId;
        string name;
        string location;       // "Whitestown, IN, USA"
        string coordinates;    // "40.0, -86.3"
        SiteStatus status;
        uint256 registeredAt;
    }

    struct TierConfig {
        TierType tierType;
        uint256 maxCapacityUnits;   // total MWh or kWh mintable per vintage year
        uint256 chargerCount;
        uint256 chargerKw;
        bool active;
    }

    mapping(uint32 => Site) public sites;
    // siteId => tierId => TierConfig
    mapping(uint32 => mapping(uint16 => TierConfig)) public tiers;
    uint32 public siteCount;

    event SiteRegistered(uint32 indexed siteId, string name, string location);
    event SiteStatusUpdated(uint32 indexed siteId, SiteStatus status);
    event TierConfigured(uint32 indexed siteId, uint16 tierId, TierType tierType, uint256 maxCapacity);

    /// @custom:oz-upgrades-unsafe-allow constructor
    constructor() { _disableInitializers(); }

    function initialize(address _admin) public initializer {
        __AccessControl_init();
        __UUPSUpgradeable_init();
        _grantRole(DEFAULT_ADMIN_ROLE, _admin);
        _grantRole(REGISTRAR_ROLE, _admin);
        _grantRole(UPGRADER_ROLE, _admin);
    }

    function registerSite(
        string calldata name,
        string calldata location,
        string calldata coordinates
    ) external onlyRole(REGISTRAR_ROLE) returns (uint32 siteId) {
        siteId = ++siteCount;
        sites[siteId] = Site({
            siteId: siteId,
            name: name,
            location: location,
            coordinates: coordinates,
            status: SiteStatus.Pending,
            registeredAt: block.timestamp
        });
        emit SiteRegistered(siteId, name, location);
    }

    function configureTier(
        uint32 siteId,
        uint16 tierId,
        TierType tierType,
        uint256 maxCapacityUnits,
        uint256 chargerCount,
        uint256 chargerKw
    ) external onlyRole(REGISTRAR_ROLE) {
        require(sites[siteId].siteId != 0, "BaskRegistry: site not found");
        tiers[siteId][tierId] = TierConfig({
            tierType: tierType,
            maxCapacityUnits: maxCapacityUnits,
            chargerCount: chargerCount,
            chargerKw: chargerKw,
            active: true
        });
        emit TierConfigured(siteId, tierId, tierType, maxCapacityUnits);
    }

    function updateSiteStatus(uint32 siteId, SiteStatus status)
        external onlyRole(REGISTRAR_ROLE)
    {
        require(sites[siteId].siteId != 0, "BaskRegistry: site not found");
        sites[siteId].status = status;
        emit SiteStatusUpdated(siteId, status);
    }

    function getSite(uint32 siteId) external view returns (Site memory) {
        return sites[siteId];
    }

    function getTier(uint32 siteId, uint16 tierId) external view returns (TierConfig memory) {
        return tiers[siteId][tierId];
    }

    function _authorizeUpgrade(address) internal override onlyRole(UPGRADER_ROLE) {}
}
