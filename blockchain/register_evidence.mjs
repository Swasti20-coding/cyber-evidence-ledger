
import { ethers } from "ethers";
import fs from "fs";

const evidenceId = Number(process.argv[2]);
const fileHash = process.argv[3];

if (
    !Number.isSafeInteger(evidenceId) ||
    evidenceId <= 0 ||
    !/^[a-fA-F0-9]{64}$/.test(fileHash || "")
) {
    console.error("Invalid evidence ID or SHA-256 hash");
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

const privateKey = "0xac0974bec39a17e36ba4a6b4d238ff944bacb478cbed5efcae784d7bf4f2ff80";

const wallet = new ethers.Wallet(privateKey, provider);

const contract = new ethers.Contract(
    deployment.contractAddress,
    artifact.abi,
    wallet
);

const transaction = await contract.registerEvidence(
    evidenceId,
    fileHash
);

const receipt = await transaction.wait();

if (receipt.status !== 1) {
    throw new Error("Blockchain transaction failed");
}

console.log(transaction.hash);