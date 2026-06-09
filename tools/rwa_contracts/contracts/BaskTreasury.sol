// SPDX-License-Identifier: MIT
pragma solidity ^0.8.24;

import "@openzeppelin/contracts/governance/TimelockController.sol";

/**
 * @title BaskTreasury
 * @notice 48-hour timelock wrapping a Gnosis Safe 3-of-5 multisig.
 *
 * All critical contract actions (upgrades, fee changes, role transfers,
 * fund withdrawals) must be proposed, survive a 48-hour window, then
 * executed by the Safe. Any of the 5 Safe signers can cancel within
 * the window.
 *
 * Deployment steps (done outside this contract):
 *   1. Deploy Gnosis Safe at safe.global with 3-of-5 Boutwell signatories
 *   2. Deploy BaskTreasury with Safe address as both proposer and executor
 *   3. Transfer UPGRADER_ROLE on all Bask contracts to BaskTreasury
 *   4. Transfer DEFAULT_ADMIN_ROLE on all Bask contracts to BaskTreasury
 *
 * Emergency pause: inherits TimelockController's built-in CANCELLER_ROLE.
 * Any Safe signer can cancel a queued action before it executes.
 */
contract BaskTreasury is TimelockController {
    /**
     * @param minDelay  Minimum delay in seconds (172800 = 48 hours)
     * @param proposers Addresses that can propose actions (Gnosis Safe)
     * @param executors Addresses that can execute after delay (Gnosis Safe)
     * @param admin     Initial admin (renounced after setup — zero address for no admin)
     */
    constructor(
        uint256 minDelay,
        address[] memory proposers,
        address[] memory executors,
        address admin
    ) TimelockController(minDelay, proposers, executors, admin) {}
}
