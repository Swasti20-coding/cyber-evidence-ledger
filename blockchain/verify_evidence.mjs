
import { ethers } from "ethers";
import fs from "fs";

const evidenceId = Number(process.argv[2]);

if (!Number.isSafeInteger(evidenceId) || evidenceId <= 0) {
    console.error("Invalid evidence ID");
    process.exit(1);
}

const deployment = JSON.parse(
    fs.readFileSync("./deployment.json", "utf8")
);

const artifact = JSON.parse(
    fs.readFileSync(
        "./artifacts/contracts/EvidenceLedger.sol/EvidenceLedger.json",
        "utf8"
    )
);

const provider = new ethers.JsonRpcProvider(
    "http://127.0.0.1:8545"
);

const contract = new ethers.Contract(
    deployment.contractAddress,
    artifact.abi,
    provider
);

const evidence = await contract.getEvidence(evidenceId);

console.log(evidence[1]);
