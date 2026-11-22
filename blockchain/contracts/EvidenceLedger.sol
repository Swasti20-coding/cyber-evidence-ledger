
// SPDX-License-Identifier: MIT
pragma solidity ^0.8.28;

contract EvidenceLedger {

    struct Evidence {
        uint256 evidenceId;
        string fileHash;
        address registeredBy;
        uint256 timestamp;
        bool exists;
    }

    mapping(uint256 => Evidence) private evidenceRecords;

    event EvidenceRegistered(
        uint256 indexed evidenceId,
        string fileHash,
        address indexed registeredBy,
        uint256 timestamp
    );

    function registerEvidence(
        uint256 _evidenceId,
        string memory _fileHash
    ) public {
        require(
            !evidenceRecords[_evidenceId].exists,
            "Evidence already registered"
        );

        require(bytes(_fileHash).length == 64, "Invalid SHA-256 hash");

        evidenceRecords[_evidenceId] = Evidence({
            evidenceId: _evidenceId,
            fileHash: _fileHash,
            registeredBy: msg.sender,
            timestamp: block.timestamp,
            exists: true
        });

        emit EvidenceRegistered(
            _evidenceId,
            _fileHash,
            msg.sender,
            block.timestamp
        );
    }

    function getEvidence(uint256 _evidenceId)
        public
        view
        returns (
            uint256,
            string memory,
            address,
            uint256
        )
    {
        require(
            evidenceRecords[_evidenceId].exists,
            "Evidence not found"
        );

        Evidence memory item = evidenceRecords[_evidenceId];

        return (
            item.evidenceId,
            item.fileHash,
            item.registeredBy,
            item.timestamp
        );
    }
}
