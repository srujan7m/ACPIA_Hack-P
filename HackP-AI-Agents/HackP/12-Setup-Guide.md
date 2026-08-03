# Setup Guide

> How to set up ACPIA AI Platform locally

## Prerequisites

- Python 3.14+
- Docker & Docker Compose
- NVIDIA NIM API key

## Quick Start

### 1. Clone Repository
```bash
git clone https://github.com/your-org/hackp.git
cd hackp/ai-platform
```

### 2. Install Dependencies
```bash
pip install -r requirements.txt
```

### 3. Configure Environment
```bash
cp .env.example .env
```

Edit `.env` and add your API key:
```bash
NIM_API_KEY=nvapi-your-key-here
```

### 4. Start Databases
```bash
docker-compose up -d
```

### 5. Start Server
```bash
python run.py
```

### 6. Open Dashboard
```
http://localhost:8000
```

---

## Manual Setup (without Docker)

### PostgreSQL
```bash
# Install PostgreSQL
# Create database
psql -U postgres -c "CREATE DATABASE acpia;"
```

### MongoDB
```bash
# Install MongoDB
# Start service
mongod --dbpath /data/db
```

### Neo4j
```bash
# Install Neo4j
# Start service
neo4j start
```

### Qdrant
```bash
# Install Qdrant
qdrant
```

### Redis
```bash
# Install Redis
redis-server
```

### MinIO
```bash
# Install MinIO
minio server /data
```

---

## Environment Variables

See [[13-Environment-Variables]] for full reference.

### Required
```bash
NIM_API_KEY=nvapi-your-key-here
```

### Optional (with defaults)
```bash
# Databases
POSTGRES_HOST=localhost
POSTGRES_PORT=5432
POSTGRES_DB=acpia
POSTGRES_USER=acpia
POSTGRES_PASSWORD=acpia_secret

# Security
API_KEY=           # Leave empty for dev mode
CORS_ORIGINS=http://localhost:8000

# Pipeline
MAX_CONCURRENT_AGENTS=8
AGENT_TIMEOUT_SECONDS=300
```

---

## Verification

### Check Health
```bash
curl http://localhost:8000/health
```

### Check Agents
```bash
curl http://localhost:8000/api/agents
```

### Create Test Investigation
```bash
curl -X POST http://localhost:8000/api/investigations \
  -H "Content-Type: application/json" \
  -d '{"title": "Test Case"}'
```

---

## Troubleshooting

### Port Already in Use
```bash
# Find process using port 8000
netstat -ano | findstr :8000
# Kill process
taskkill /PID <process_id> /F
```

### Database Connection Failed
```bash
# Check Docker containers
docker ps
# Restart specific container
docker-compose restart postgres
```

### NIM API Error
```bash
# Verify API key
echo $NIM_API_KEY
# Test NIM connection
curl -H "Authorization: Bearer $NIM_API_KEY" \
  https://integrate.api.nvidia.com/v1/models
```

---

*See also: [[14-Docker-Deployment]]*
