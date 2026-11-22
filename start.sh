
#!/usr/bin/env bash
set -e

echo "Starting local blockchain..."
cd blockchain

npx hardhat node --hostname 127.0.0.1 > /tmp/hardhat.log 2>&1 &
HARDHAT_PID=$!

echo "Waiting for blockchain..."
for i in {1..30}; do
    if node -e "fetch('http://127.0.0.1:8545').then(() => process.exit(0)).catch(() => process.exit(1))"; then
        break
    fi
    sleep 1
done

echo "Compiling smart contract..."
npx hardhat compile

echo "Deploying smart contract..."
node scripts/deploy.mjs

echo "Starting Flask application..."
cd ../backend

exec gunicorn --bind 0.0.0.0:${PORT:-10000} app:app
