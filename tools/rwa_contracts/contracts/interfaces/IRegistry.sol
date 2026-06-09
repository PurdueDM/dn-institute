// SPDX-License-Identifier: MIT
pragma solidity ^0.8.24;

/**
 * @title IRegistry
 * @notice Interface for the Bask site and tier registry.
 */
interface IRegistry {
    enum SiteStatus { PROPOSED, OPTION, ACTIVE, CLOSED }
    enum TierType   { MCS, RAPID_DC, LEVEL_2, DATA_CENTER }

    struct Site {
        uint32  siteId;
        string  name;
        string  physicalAddress;
        int256  latitude;
        int256  longitude;
        SiteStatus status;
        uint256 registeredAt;
    }

    struct TierConfig {
        uint8    tierId;
        TierType tierType;
        uint256  maxCapacityKwh;
        uint256  issuedKwh;
        uint256  redeemedKwh;
        uint256  pricePerKwh;
    }

    event SiteRegistered(uint32 indexed siteId, string name);
    event TierConfigured(uint32 indexed siteId, uint8 tierId, uint256 maxCapacityKwh);
    event SiteStatusUpdated(uint32 indexed siteId, SiteStatus status);

    function registerSite(Site calldata site) external;

    function configureTier(uint32 siteId, TierConfig calldata tier) external;

    function updateSiteStatus(uint32 siteId, SiteStatus status) external;

    function getSite(uint32 siteId) external view returns (Site memory);

    function getTierConfig(uint32 siteId, uint8 tierId) external view returns (TierConfig memory);

    function isSiteActive(uint32 siteId) external view returns (bool);
}
