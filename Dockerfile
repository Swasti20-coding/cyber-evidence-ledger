
FROM node:24-bookworm-slim

# Install Python
RUN apt-get update && apt-get install -y --no-install-recommends \
    python3 python3-venv ca-certificates \
    && rm -rf /var/lib/apt/lists/*

# Set up Python virtual environment
RUN python3 -m venv /opt/venv
ENV PATH="/opt/venv/bin:${PATH}"

# Set project directory
WORKDIR /app

# Install Node dependencies
COPY blockchain/package*.json ./blockchain/
RUN cd blockchain && npm ci

# Copy project files
COPY . .

# Install Python dependencies
RUN pip install --no-cache-dir -r backend/requirements.txt

# Make startup script executable
RUN chmod +x /app/start.sh

EXPOSE 10000

CMD ["/app/start.sh"]
