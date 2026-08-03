# Docker Deployment

> Docker Compose configuration for local development

## docker-compose.yml

```yaml
version: '3.8'

services:
  postgres:
    image: postgres:16
    environment:
      POSTGRES_DB: acpia
      POSTGRES_USER: acpia
      POSTGRES_PASSWORD: acpia_secret
    ports:
      - "5432:5432"
    volumes:
      - postgres_data:/var/lib/postgresql/data

  mongo:
    image: mongo:7
    ports:
      - "27017:27017"
    volumes:
      - mongo_data:/data/db

  neo4j:
    image: neo4j:5
    environment:
      NEO4J_AUTH: neo4j/acpia_secret
    ports:
      - "7474:7474"  # Browser
      - "7687:7687"  # Bolt
    volumes:
      - neo4j_data:/data

  qdrant:
    image: qdrant/qdrant:latest
    ports:
      - "6333:6333"
      - "6334:6334"
    volumes:
      - qdrant_data:/qdrant/storage

  redis:
    image: redis:7-alpine
    ports:
      - "6379:6379"
    volumes:
      - redis_data:/data

  minio:
    image: minio/minio:latest
    command: server /data --console-address ":9001"
    environment:
      MINIO_ROOT_USER: minioadmin
      MINIO_ROOT_PASSWORD: minioadmin
    ports:
      - "9000:9000"
      - "9001:9001"
    volumes:
      - minio_data:/data

volumes:
  postgres_data:
  mongo_data:
  neo4j_data:
  qdrant_data:
  redis_data:
  minio_data:
```

## Commands

### Start All Services
```bash
docker-compose up -d
```

### Start Specific Service
```bash
docker-compose up -d postgres
```

### View Logs
```bash
docker-compose logs -f
```

### Stop All Services
```bash
docker-compose down
```

### Stop and Remove Volumes
```bash
docker-compose down -v
```

## Service Ports

| Service | Port | Console |
|---------|------|---------|
| PostgreSQL | 5432 | psql |
| MongoDB | 27017 | mongosh |
| Neo4j | 7474 (browser), 7687 (bolt) | http://localhost:7474 |
| Qdrant | 6333, 6334 | http://localhost:6333/dashboard |
| Redis | 6379 | redis-cli |
| MinIO | 9000 (API), 9001 (console) | http://localhost:9001 |

## Verification

```bash
# Check all containers running
docker-compose ps

# Test PostgreSQL
psql -h localhost -U acpia -d acpia -c "SELECT 1;"

# Test MongoDB
mongosh --eval "db.runCommand({ping:1})"

# Test Redis
redis-cli ping

# Test MinIO
curl http://localhost:9000/minio/health/live
```

---

*See also: [[12-Setup-Guide]]*
