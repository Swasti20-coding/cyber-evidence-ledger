
import { ethers } from "ethers";
import fs from "fs";

const provider = new ethers.JsonRpcProvider(
    "http://127.0.0.1:8545"
);

// Hardhat's first local development account.
// Never use this key on a real network.
const wallet = new ethers.Wallet(
    "0xac0974bec39a17e36ba4a6b4d238ff944bacb478cbed5efcae784d7bf4f2ff80",
    provider
);

// Load the compiled smart contract
const artifact = JSON.parse(
    fs.readFileSync(
        "./artifacts/contracts/EvidenceLedger.sol/EvidenceLedger.json",
        "utf8"
    )
);

async function main() {
    console.log("Deploying EvidenceLedger...");

    const factory = new ethers.ContractFactory(
        artifact.abi,
        artifact.bytecode,
        wallet
    );

    const contract = await factory.deploy();

    await contract.waitForDeployment();

    const address = await contract.getAddress();

    console.log("Contract deployed successfully!");
    console.log("Contract address:", address);

    fs.writeFileSync(
        "./deployment.json",
        JSON.stringify({ contractAddress: address }, null, 2)
    );

    console.log("Contract address saved to deployment.json");
}

main().catch((error) => {
    console.error(error);
    process.exitCode = 1;
});
