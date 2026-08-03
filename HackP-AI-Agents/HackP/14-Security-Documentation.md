# Security Documentation

> Security model and best practices

## Authentication

### API Key Authentication
```python
# Header
X-API-Key: your-api-key

# Environment variable
API_KEY=your-api-key

# Dev mode: no auth if API_KEY not set
```

### Skip Auth Endpoints
- `GET /health` — Health check
- `GET /` — Frontend
- `WS /ws/*` — WebSocket
- `GET /static/*` — Assets

---

## Input Validation

### Investigation IDs
```python
# Pattern: INV-{12 uppercase hex chars}
Pattern: r"^INV-[A-F0-9]{12}$"
Example: INV-A1B2C3D4E5F6
```

### Agent IDs
```python
# Range: 1-45
Range: ge=1, le=45
```

### File Uploads
```python
# Max size: 100MB
MAX_UPLOAD_SIZE_MB = 100
```

### Query Strings
```python
# Search query: 1-1000 characters
len(query) > 0 and len(query) <= 1000
```

---

## Injection Prevention

### Cypher Injection (Neo4j)
```python
ALLOWED_LABELS = {
    "Person", "Phone", "Email", "Location",
    "Device", "Account", "Message", "Call",
    "Organization", "Entity",
}

label = labels.get(entity_type.lower(), "Entity")
if label not in ALLOWED_LABELS:
    label = "Entity"  # Safe default
```

### SQL Injection (PostgreSQL)
```python
ALLOWED_UPDATE_COLUMNS = {
    "title", "description", "status", "evidence_hash",
    "victim_age", "primary_language", "suspect_count", "risk_score",
}

for k, v in data.items():
    if k not in ALLOWED_UPDATE_COLUMNS:
        raise ValueError(f"Invalid column: {k}")
```

---

## CORS Policy

```python
# Restricted origins
CORS_ORIGINS = "http://localhost:8000"

# Never use in production
allow_origins=["*"]  # SECURITY RISK
```

---

## Secrets Management

### Environment Variables Only
```bash
# Never commit .env file
echo ".env" >> .gitignore

# Use .env.example as template
cp .env.example .env
```

### Production Validation
```python
if not settings.DEBUG:
    missing = []
    if not settings.POSTGRES_PASSWORD:
        missing.append("POSTGRES_PASSWORD")
    if not settings.NEO4J_PASSWORD:
        missing.append("NEO4J_PASSWORD")
    if not settings.MINIO_ACCESS_KEY:
        missing.append("MINIO_ACCESS_KEY")
    if not settings.NIM_API_KEY:
        missing.append("NIM_API_KEY")
    if missing:
        raise ValueError(f"Missing required env vars: {', '.join(missing)}")
```

---

## Audit Trail

```sql
-- All actions logged
CREATE TABLE audit_log (
    id SERIAL PRIMARY KEY,
    investigation_id TEXT,
    action TEXT NOT NULL,
    actor TEXT NOT NULL,
    details JSONB,
    created_at TIMESTAMP DEFAULT NOW()
);
```

---

## Security Checklist

- [ ] API key configured for production
- [ ] CORS origins restricted
- [ ] Database passwords changed from defaults
- [ ] .env file in .gitignore
- [ ] HTTPS enabled (production)
- [ ] Rate limiting enabled (production)
- [ ] Input validation on all endpoints
- [ ] Audit logging enabled

---

## Production Recommendations

1. **JWT Authentication** — Replace API key with JWT tokens
2. **RBAC** — Role-based access control (admin, investigator, viewer)
3. **Rate Limiting** — Prevent abuse
4. **HTTPS** — Encrypt all traffic
5. **Request Signing** — Verify request integrity
6. **Encryption at Rest** — Encrypt sensitive data in databases
7. **Backup Strategy** — Regular backups of all databases

---

*See also: [[ADR-006-Security-Model]]*
