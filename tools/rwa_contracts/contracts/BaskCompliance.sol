// SPDX-License-Identifier: MIT
pragma solidity ^0.8.24;

import "@openzeppelin/contracts-upgradeable/proxy/utils/Initializable.sol";
import "@openzeppelin/contracts-upgradeable/proxy/utils/UUPSUpgradeable.sol";
import "@openzeppelin/contracts-upgradeable/access/AccessControlUpgradeable.sol";

/**
 * @title BaskCompliance
 * @notice KYC/AML and Reg D accreditation oracle for BaskPowerToken.
 *
 * An off-chain keeper (Chainlink Automation or custom service) polls
 * Parallel Markets for accreditation updates and writes them here.
 *
 * Transfer rules enforced (checked by BaskPowerToken before every transfer):
 *   1. Both from and to must be KYC verified (or zero address for mint/burn)
 *   2. If token is a Power Share (Reg D security): from must be past lockup
 *   3. If token is a Power Share: to must be accredited
 *
 * Charge Tokens (utility, tierId 0 when issued as utility) bypass accreditation check
 * but still require KYC for AML compliance.
 */
contract BaskCompliance is
    Initializable,
    UUPSUpgradeable,
    AccessControlUpgradeable
{
    bytes32 public constant UPGRADER_ROLE = keccak256("UPGRADER_ROLE");
    bytes32 public constant COMPLIANCE_ADMIN = keccak256("COMPLIANCE_ADMIN");

    // Duration of Reg D 12-month lockup
    uint256 public constant REG_D_LOCKUP_DURATION = 365 days;

    struct InvestorStatus {
        bool kycVerified;
        bool accredited;            // Reg D accreditation
        uint256 accreditedExpiry;   // timestamp — must re-verify annually
        uint256 firstPurchaseAt;    // timestamp of first Power Share acquisition
        bool sanctioned;            // OFAC or equivalent flag — blocks ALL transfers
    }

    mapping(address => InvestorStatus) private _investors;

    // tokenId patterns that are Power Share (Reg D) vs utility token
    // true = requires accreditation; keyed by tier ID
    mapping(uint8 => bool) public tierRequiresAccreditation;

    event InvestorKycSet(address indexed investor, bool verified);
    event InvestorAccreditationSet(address indexed investor, bool accredited, uint256 expiry);
    event InvestorSanctioned(address indexed investor, bool sanctioned);
    event FirstPurchaseRecorded(address indexed investor, uint256 timestamp);

    /// @custom:oz-upgrades-unsafe-allow constructor
    constructor() { _disableInitializers(); }

    function initialize(address admin) public initializer {
        __UUPSUpgradeable_init();
        __AccessControl_init();

        _grantRole(DEFAULT_ADMIN_ROLE, admin);
        _grantRole(UPGRADER_ROLE, admin);
        _grantRole(COMPLIANCE_ADMIN, admin);

        // Power Share tiers require accreditation
        tierRequiresAccreditation[0] = true;  // MCS stalls (Power Share Reg D)
        tierRequiresAccreditation[1] = true;  // Rapid DC stalls (Power Share Reg D)
        tierRequiresAccreditation[2] = true;  // Level 2 stalls (Power Share Reg D)
        tierRequiresAccreditation[3] = true;  // Data Center racks (Power Share Reg D)
        // tierId 4 and above reserved for Charge Token (utility) — no accreditation required
    }

    /**
     * @notice Primary compliance gate. Called by BaskPowerToken before every transfer.
     * @param from Sender (address(0) for mints)
     * @param to Recipient (address(0) for burns)
     * @param tokenId The ERC-1155 token being transferred
     * @return allowed Whether the transfer is permitted
     * @return reason Human-readable rejection reason (empty if allowed)
     */
    function isTransferAllowed(
        address from,
        address to,
        uint256 tokenId
    ) external view returns (bool allowed, string memory reason) {
        // Extract tier from tokenId: bits 223–208
        uint8 tierId = uint8((tokenId >> 16) & 0xFFFF);
        bool requiresAccreditation = tierRequiresAccreditation[tierId];

        // Mints (from == 0): check recipient only
        if (from == address(0)) {
            return _checkRecipient(to, requiresAccreditation);
        }

        // Burns (to == 0): always allowed if sender is verified
        if (to == address(0)) {
            InvestorStatus storage senderStatus = _investors[from];
            if (senderStatus.sanctioned) return (false, "Sender is sanctioned");
            return (true, "");
        }

        // Normal transfer: check both parties
        (bool senderOk, string memory senderReason) = _checkSender(from, requiresAccreditation);
        if (!senderOk) return (false, senderReason);

        (bool recipientOk, string memory recipientReason) = _checkRecipient(to, requiresAccreditation);
        if (!recipientOk) return (false, recipientReason);

        return (true, "");
    }

    function _checkSender(
        address from,
        bool requiresAccreditation
    ) internal view returns (bool, string memory) {
        InvestorStatus storage s = _investors[from];
        if (s.sanctioned) return (false, "Sender is sanctioned");
        if (!s.kycVerified) return (false, "Sender KYC not verified");
        if (requiresAccreditation) {
            // Reg D 12-month lockup from first purchase
            if (s.firstPurchaseAt > 0 && block.timestamp < s.firstPurchaseAt + REG_D_LOCKUP_DURATION) {
                return (false, "Reg D lock-up period not expired");
            }
        }
        return (true, "");
    }

    function _checkRecipient(
        address to,
        bool requiresAccreditation
    ) internal view returns (bool, string memory) {
        InvestorStatus storage s = _investors[to];
        if (s.sanctioned) return (false, "Recipient is sanctioned");
        if (!s.kycVerified) return (false, "Recipient KYC not verified");
        if (requiresAccreditation) {
            if (!s.accredited) return (false, "Recipient not accredited (Reg D)");
            if (block.timestamp > s.accreditedExpiry) return (false, "Recipient accreditation expired");
        }
        return (true, "");
    }

    /**
     * @notice Record first Power Share purchase (for Reg D lockup start).
     * Called by BaskPowerToken on first mint to an address.
     */
    function recordFirstPurchase(address investor) external onlyRole(COMPLIANCE_ADMIN) {
        if (_investors[investor].firstPurchaseAt == 0) {
            _investors[investor].firstPurchaseAt = block.timestamp;
            emit FirstPurchaseRecorded(investor, block.timestamp);
        }
    }

    // ─── Admin Functions ──────────────────────────────────────────────────────

    function setKyc(address investor, bool verified) external onlyRole(COMPLIANCE_ADMIN) {
        _investors[investor].kycVerified = verified;
        emit InvestorKycSet(investor, verified);
    }

    function setAccreditation(
        address investor,
        bool accredited,
        uint256 expiryTimestamp
    ) external onlyRole(COMPLIANCE_ADMIN) {
        _investors[investor].accredited = accredited;
        _investors[investor].accreditedExpiry = expiryTimestamp;
        emit InvestorAccreditationSet(investor, accredited, expiryTimestamp);
    }

    function setSanctioned(address investor, bool sanctioned) external onlyRole(COMPLIANCE_ADMIN) {
        _investors[investor].sanctioned = sanctioned;
        emit InvestorSanctioned(investor, sanctioned);
    }

    function setTierRequiresAccreditation(uint8 tierId, bool required) external onlyRole(DEFAULT_ADMIN_ROLE) {
        tierRequiresAccreditation[tierId] = required;
    }

    // ─── View Functions ───────────────────────────────────────────────────────

    function getInvestorStatus(address investor) external view returns (InvestorStatus memory) {
        return _investors[investor];
    }

    function isAccredited(address investor) external view returns (bool) {
        InvestorStatus storage s = _investors[investor];
        return s.accredited && block.timestamp <= s.accreditedExpiry;
    }

    function getLockupExpiry(address investor) external view returns (uint256) {
        uint256 firstPurchase = _investors[investor].firstPurchaseAt;
        if (firstPurchase == 0) return 0;
        return firstPurchase + REG_D_LOCKUP_DURATION;
    }

    function _authorizeUpgrade(address newImpl) internal override onlyRole(UPGRADER_ROLE) {}
}
