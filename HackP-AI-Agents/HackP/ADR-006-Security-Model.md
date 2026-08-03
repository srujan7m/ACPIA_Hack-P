# ADR-006: Security Model

## Status
**Accepted** — 2026-07-30

## Context
Child protection data is extremely sensitive. Must ensure:
- No unauthorized access
- Audit trail for all actions
- No secrets in code
- Secure API communication

## Decision

### Authentication
```python
# API Key authentication (simple for hackathon)
API_KEY env var → X-API-Key header

# Skip auth for:
- /health (health check)
- / (frontend)
- /ws/* (WebSocket)
- /static/* (assets)

# Dev mode: no auth required if API_KEY not set
```

### CORS Policy
```python
# Restricted origins
CORS_ORIGINS = "http://localhost:8000"

# Never use:
allow_origins=["*"]  # REJECTED - security risk
```

### Secrets Management
```bash
# Environment variables only
NIM_API_KEY=...
POSTGRES_PASSWORD=...
NEO4J_PASSWORD=...

# Production validation
if not settings.DEBUG:
    if not settings.POSTGRES_PASSWORD:
        raise ValueError("POSTGRES_PASSWORD required")
```

### Input Validation
```python
# Investigation IDs: INV-{12 hex chars}
inv_id: str = Path(pattern=r"^INV-[A-F0-9]{12}$")

# Agent IDs: 1-45
agent_id: int = Path(ge=1, le=45)

# File upload: 100MB limit
MAX_UPLOAD_SIZE_MB = 100
```

### Cypher Injection Prevention
```python
ALLOWED_LABELS = {"Person", "Phone", "Email", ...}
label = labels.get(entity_type.lower(), "Entity")
if label not in ALLOWED_LABELS:
    label = "Entity"  # Safe default
```

### SQL Injection Prevention
```python
ALLOWED_UPDATE_COLUMNS = {"title", "description", "status", ...}
for k, v in data.items():
    if k not in ALLOWED_UPDATE_COLUMNS:
        raise ValueError(f"Invalid column: {k}")
```

### Audit Trail
```sql
CREATE TABLE audit_log (
    id SERIAL PRIMARY KEY,
    investigation_id TEXT,
    action TEXT NOT NULL,
    actor TEXT NOT NULL,
    details JSONB,
    created_at TIMESTAMP DEFAULT NOW()
);
```

## Consequences

### Positive
- Simple API key auth works for hackathon
- Input validation prevents injection attacks
- Audit log tracks all actions

### Negative
- No JWT/OAuth (would need for production)
- No role-based access control
- No rate limiting on API

## Production Recommendations
1. Add JWT authentication
2. Implement RBAC (admin, investigator, viewer)
3. Add rate limiting
4. Enable HTTPS
5. Add request signing

---

*Decision made by: HackP Team*
*Date: 2026-07-30*
