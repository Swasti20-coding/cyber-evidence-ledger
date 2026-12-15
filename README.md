# Cyber Evidence Ledger (CEL)

## Blockchain-Based Digital Evidence Integrity Verification System

Cyber Evidence Ledger (CEL) is a web-based application designed to help maintain the integrity of digital evidence using cryptographic hashing and blockchain technology.

The system uses the SHA-256 hashing algorithm to generate a unique hash for uploaded evidence files and stores the hash on a local Ethereum-compatible blockchain. This allows users to verify whether digital evidence has been modified by comparing its current hash with the hash originally registered on the blockchain.

## Key Features

- **Evidence Upload:** Upload digital evidence files through a web interface.
- **SHA-256 Hashing:** Generate cryptographic hashes to identify evidence files.
- **Blockchain Registration:** Store evidence hashes on a blockchain using a Solidity smart contract.
- **Integrity Verification:** Recalculate file hashes and compare them with the registered blockchain records.
- **Text Comparison:** Perform line-by-line comparison for supported text files.
- **Tamper Detection:** Identify changes to evidence by detecting hash mismatches.

## Technologies Used

| Component | Technology |
|---|---|
| Backend | Python, Flask |
| Frontend | HTML, CSS, JavaScript |
| Smart Contract | Solidity |
| Blockchain Environment | Hardhat |
| Blockchain Interaction | ethers.js |
| Cryptographic Hashing | SHA-256 |
| Blockchain Network | Local Ethereum-compatible network |

## System Workflow

1. The user uploads a digital evidence file through the web application.
2. The backend processes the uploaded file and generates its SHA-256 hash.
3. The hash is registered on the blockchain through the EvidenceLedger smart contract.
4. When verification is requested, the system calculates the file's hash again.
5. The newly generated hash is compared with the previously registered blockchain hash.
6. The system reports whether the evidence integrity check passes or detects a mismatch.

## Project Architecture

The application consists of three main components:

- **Web Application:** Provides the interface for uploading and verifying digital evidence.
- **Flask Backend:** Handles file processing, SHA-256 hashing, and communication with the blockchain.
- **Blockchain Layer:** Uses a Solidity smart contract deployed in a local Hardhat environment to register and retrieve evidence hashes.

## Installation and Setup

### Prerequisites

- Python
- Node.js and npm
- Hardhat
- A web browser

### Backend Setup

1. Clone the repository:

   ```bash
   git clone <repository-url>
   cd <repository-folder>
   ```

2. Create and activate a Python virtual environment:

   ```bash
   python -m venv venv
   ```

   Linux/macOS:

   ```bash
   source venv/bin/activate
   ```

   Windows:

   ```bash
   venv\Scripts\activate
   ```

3. Install the Python dependencies using the project's requirements file:

   ```bash
   pip install -r requirements.txt
   ```

### Blockchain Setup

1. Install the Node.js dependencies:

   ```bash
   npm install
   ```

2. Start the local Hardhat blockchain:

   ```bash
   npx hardhat node
   ```

3. Deploy the EvidenceLedger smart contract using the project's deployment script and Hardhat configuration.

4. Configure the application with the deployed contract address and local blockchain connection.

### Run the Application

Start the Flask application using the project's configured entry point. For a standard Flask entry point named `app.py`:

```bash
python app.py
```

Open the local application address displayed in the terminal in your web browser.

*Note: Commands and configuration may need adjustment according to the actual repository structure.*

## Security and Limitations

- The project uses SHA-256 hashing to check whether evidence files have changed.
- Blockchain registration provides a tamper-resistant record of registered hashes within the configured network.
- The current implementation uses a local Hardhat blockchain environment.
- Text comparison is supported for compatible text files.
- The project is an academic proof of concept and is not a complete production-grade digital forensic evidence management platform.
- Blockchain hash registration alone does not establish the authenticity, origin, or legal admissibility of evidence.

## Future Enhancements

- Integration with a public or permissioned blockchain network.
- Role-based authentication and access control.
- Improved evidence metadata management.
- Support for additional file formats and forensic analysis tools.
- Enhanced audit trails and reporting capabilities.

## Author

**Swastishikha Pradhan**

Computer Science and Engineering | Cyber Security

GitHub: [Swasti20-coding](https://github.com/Swasti20-coding)

---

*Cyber Evidence Ledger – Strengthening Digital Evidence Integrity Through Blockchain Technology.*
