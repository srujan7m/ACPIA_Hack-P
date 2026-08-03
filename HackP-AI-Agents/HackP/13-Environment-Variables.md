# Environment Variables

> Complete reference for all configuration options

## NVIDIA NIM

| Variable | Default | Description |
|----------|---------|-------------|
| `NIM_API_KEY` | `""` | Default API key (fallback) |
| `NIM_BASE_URL` | `https://integrate.api.nvidia.com/v1` | NIM API base URL |
| `NIM_API_KEY_REASONING` | `""` | Tier 1: ultra, super |
| `NIM_API_KEY_FAST` | `""` | Tier 2: nano, nano_tiny |
| `NIM_API_KEY_MULTIMODAL` | `""` | Tier 3: maverick, vision |
| `NIM_API_KEY_EMBEDDING` | `""` | Tier 4: embed, rerank |
| `NIM_API_KEY_AUDIO` | `""` | Tier 5: whisper, parakeet |
| `NIM_API_KEY_SPECIALIZED` | `""` | Tier 6: ocr, content_safety |

## PostgreSQL

| Variable | Default | Description |
|----------|---------|-------------|
| `POSTGRES_HOST` | `localhost` | Database host |
| `POSTGRES_PORT` | `5432` | Database port |
| `POSTGRES_DB` | `acpia` | Database name |
| `POSTGRES_USER` | `acpia` | Database user |
| `POSTGRES_PASSWORD` | `""` | Database password |

## MongoDB

| Variable | Default | Description |
|----------|---------|-------------|
| `MONGO_HOST` | `localhost` | Database host |
| `MONGO_PORT` | `27017` | Database port |
| `MONGO_DB` | `acpia` | Database name |

## Neo4j

| Variable | Default | Description |
|----------|---------|-------------|
| `NEO4J_URI` | `bolt://localhost:7687` | Connection URI |
| `NEO4J_USER` | `neo4j` | Database user |
| `NEO4J_PASSWORD` | `""` | Database password |

## Qdrant

| Variable | Default | Description |
|----------|---------|-------------|
| `QDRANT_HOST` | `localhost` | Database host |
| `QDRANT_PORT` | `6333` | Database port |

## Redis

| Variable | Default | Description |
|----------|---------|-------------|
| `REDIS_HOST` | `localhost` | Database host |
| `REDIS_PORT` | `6379` | Database port |
| `REDIS_DB` | `0` | Database number |

## MinIO

| Variable | Default | Description |
|----------|---------|-------------|
| `MINIO_ENDPOINT` | `localhost:9000` | Endpoint |
| `MINIO_ACCESS_KEY` | `""` | Access key |
| `MINIO_SECRET_KEY` | `""` | Secret key |
| `MINIO_BUCKET` | `acpia-evidence` | Bucket name |

## Application

| Variable | Default | Description |
|----------|---------|-------------|
| `DEBUG` | `true` | Debug mode |
| `HOST` | `0.0.0.0` | Server host |
| `PORT` | `8000` | Server port |

## Security

| Variable | Default | Description |
|----------|---------|-------------|
| `API_KEY` | `""` | API authentication key |
| `CORS_ORIGINS` | `http://localhost:8000` | Allowed CORS origins |

## Pipeline

| Variable | Default | Description |
|----------|---------|-------------|
| `MAX_CONCURRENT_AGENTS` | `8` | Max parallel agents |
| `AGENT_TIMEOUT_SECONDS` | `300` | Agent execution timeout |
| `MAX_UPLOAD_SIZE_MB` | `100` | Max file upload size |

---

## API Key Strategy

```
Resolution order for each model tier:
1. Try tier-specific key (e.g., NIM_API_KEY_REASONING)
2. Fall back to NIM_API_KEY

Example:
  NIM_API_KEY=global-key
  NIM_API_KEY_REASONING=tier1-key
  
  → ultra model uses tier1-key
  → nano model uses global-key
```

---

*See also: [[12-Setup-Guide]]*
