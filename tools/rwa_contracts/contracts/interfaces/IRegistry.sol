// SPDX-License-Identifier: MIT
pragma solidity ^0.8.24;

/// @title IRegistry
/// @notice Interface for the Bask site and tier registry.
interface IRegistry {
    enum SiteStatus { Pending, Active, Paused, Decommissioned }
    enum TierType   { MCS, RapidDC, Level2, DataCenter }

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
        uint256 maxCapacityUnits;   // total kWh mintable per vintage year
        uint256 chargerCount;
        uint256 chargerKw;
        bool active;
    }

    event SiteRegistered(uint32 indexed siteId, string name, string location);
    event SiteStatusUpdated(uint32 indexed siteId, SiteStatus status);
    event TierConfigured(uint32 indexed siteId, uint16 tierId, TierType tierType, uint256 maxCapacity);

    function registerSite(
        string calldata name,
        string calldata location,
        string calldata coordinates
    ) external returns (uint32 siteId);

    function configureTier(
        uint32 siteId,
        uint16 tierId,
        TierType tierType,
        uint256 maxCapacityUnits,
        uint256 chargerCount,
        uint256 chargerKw
    ) external;

    function updateSiteStatus(uint32 siteId, SiteStatus status) external;

    function getSite(uint32 siteId) external view returns (Site memory);

    function getTier(uint32 siteId, uint16 tierId) external view returns (TierConfig memory);

    function siteCount() external view returns (uint32);
}
