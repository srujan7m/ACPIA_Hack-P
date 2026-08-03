# ADR-001: Technology Stack

## Status
**Accepted** — 2026-07-30

## Context
HAC'KP 2026 hackathon requires building an AI-powered child protection investigation platform. Need to select technologies that:
- Work within hackathon timeframe (48 hours)
- Scale to 45 parallel agents
- Support real-time monitoring
- Integrate with NVIDIA NIM API

## Decision

### Backend
| Component | Choice | Reason |
|-----------|--------|--------|
| **Language** | Python 3.14 | Async support, ML ecosystem |
| **Framework** | FastAPI | Async, auto-docs, WebSocket support |
| **Server** | Uvicorn | Fast ASGI server |
| **Validation** | Pydantic v2 | Type safety, serialization |

### Database Stack (6 databases)
| Database | Purpose | Why |
|----------|---------|-----|
| **PostgreSQL** | Investigations, tasks, audit | ACID compliance, structured data |
| **MongoDB** | Agent findings (per-agent) | Schema flexibility, fast writes |
| **Neo4j** | Entity relationships | Graph queries, CASE/UCO ontology |
| **Qdrant** | Vector embeddings | Semantic search, similarity |
| **Redis** | State, caching, pub/sub | Real-time events, low latency |
| **MinIO** | Evidence files (S3) | Object storage, presigned URLs |

### AI/ML
| Component | Choice | Reason |
|-----------|--------|--------|
| **LLM Provider** | NVIDIA NIM | Hackathon sponsor, free tier |
| **Model Registry** | Custom | Central config, tier-based keys |
| **Prompts** | Markdown files | Easy to edit, version control |

## Consequences

### Positive
- FastAPI auto-generates OpenAPI docs
- MongoDB schema flexibility for diverse agent findings
- Neo4j ideal for entity relationship graphs
- Redis enables real-time WebSocket events

### Negative
- 6 databases increase operational complexity
- Need Docker Compose for local development
- MinIO requires additional storage management

## Alternatives Considered

1. **Single PostgreSQL** — Rejected: MongoDB better for unstructured findings
2. **Pinecone** — Rejected: Qdrant is open-source, self-hosted
3. **Celery** — Rejected: asyncio sufficient for hackathon scope

---

*Decision made by: HackP Team*
*Date: 2026-07-30*
