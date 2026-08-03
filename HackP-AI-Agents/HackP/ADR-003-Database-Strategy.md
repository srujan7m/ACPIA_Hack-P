# ADR-003: Database Strategy

## Status
**Accepted** — 2026-07-30

## Context
Each agent produces different types of findings. Need storage strategy that:
- Handles structured + unstructured data
- Supports fast writes (45 agents writing simultaneously)
- Enables semantic search across findings
- Maintains entity relationship graph

## Decision

### Database Assignment Matrix
| Database | What Goes In | Access Pattern |
|----------|--------------|----------------|
| **PostgreSQL** | Investigations, tasks, audit log | Read/Write balanced |
| **MongoDB** | Agent findings (per-agent collections) | Write-heavy |
| **Neo4j** | Entity nodes + relationships | Read-heavy (queries) |
| **Qdrant** | Finding embeddings (2048-dim) | Write once, search many |
| **Redis** | Agent state, pipeline progress, pub/sub | Ephemeral, fast |
| **MinIO** | Raw evidence files (ZIP, images, audio) | Write once, read many |

### MongoDB Collection Strategy
Each agent gets its own collection:
```
investigation_{id}/
├── device_profile      (Agent 7)
├── app_intel           (Agent 8)
├── file_system         (Agent 9)
├── sms_intel           (Agent 12)
├── call_intel          (Agent 13)
├── ... (40+ collections)
└── findings_index      (cross-agent index)
```

### Neo4j Ontology (CASE/UCO)
```
Person → Phone
Person → Email
Person → Device
Person → Location
Phone → Message
Phone → Call
Device → App
```

### Redis Key Patterns
```
agent:{inv_id}:{agent_id}:state     → "running" | "completed" | "failed"
pipeline:{inv_id}:progress          → {"step": 2, "status": "running"}
lock:{investigation_id}             → "1" (distributed lock)
partial:{inv_id}:{agent_id}         → JSON (intermediate results)
```

## Consequences

### Positive
- MongoDB handles diverse finding schemas without migration
- Neo4j enables complex relationship queries (e.g., "find all contacts connected to suspect")
- Qdrant enables semantic search ("find similar evidence")

### Negative
- 6 databases require 6 connection pools
- Need to keep data consistent across databases manually
- No ACID across databases (eventual consistency)

---

*Decision made by: HackP Team*
*Date: 2026-07-30*
