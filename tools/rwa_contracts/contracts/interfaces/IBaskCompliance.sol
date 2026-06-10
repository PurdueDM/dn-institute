// SPDX-License-Identifier: MIT
pragma solidity ^0.8.24;

/// @title IBaskCompliance
/// @notice Minimal interface the token contract uses to gate every transfer.
interface IBaskCompliance {
    /// @notice Primary compliance gate, called before every mint/burn/transfer.
    /// @param from Sender (address(0) for mints)
    /// @param to Recipient (address(0) for burns)
    /// @param tokenId The ERC-1155 token being transferred
    /// @return allowed Whether the transfer is permitted
    /// @return reason Human-readable rejection reason (empty if allowed)
    function isTransferAllowed(
        address from,
        address to,
        uint256 tokenId
    ) external view returns (bool allowed, string memory reason);
}
