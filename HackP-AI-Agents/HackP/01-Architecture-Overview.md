# Architecture Overview

> System architecture for ACPIA AI Platform

## System Diagram

```
┌─────────────────────────────────────────────────────────────────┐
│                        FRONTEND                                  │
│                    (HTML Dashboard)                              │
│         Pipeline Progress │ Agent Grid │ Findings               │
└────────────────────────────┬────────────────────────────────────┘
                             │ WebSocket + REST
┌────────────────────────────▼────────────────────────────────────┐
│                       FASTAPI SERVER                              │
│  ┌──────────┐  ┌──────────┐  ┌──────────┐  ┌──────────┐       │
│  │ REST API │  │ WebSocket│  │  Static  │  │   Auth   │       │
│  └────┬─────┘  └────┬─────┘  └────┬─────┘  └──────────┘       │
└───────┼──────────────┼─────────────┼────────────────────────────┘
        │              │             │
┌───────▼──────────────▼─────────────▼────────────────────────────┐
│                      ORCHESTRATOR                                │
│         7-Step Pipeline │ 45 Agents │ Chief Agent               │
└───────┬──────────────┬─────────────┬────────────────────────────┘
        │              │             │
┌───────▼──────────────▼─────────────▼────────────────────────────┐
│                       NIM CLIENT                                 │
│    Chat │ Vision │ Embeddings │ Audio │ Classification          │
└───────┬──────────────┬─────────────┬────────────────────────────┘
        │              │             │
┌───────▼──────────────▼─────────────▼────────────────────────────┐
│                    STORAGE LAYER                                 │
│  ┌──────────┐  ┌──────────┐  ┌──────────┐  ┌──────────┐       │
│  │PostgreSQL│  │ MongoDB  │  │  Neo4j   │  │  Qdrant  │       │
│  │ (Tasks)  │  │(Findings)│  │ (Graph)  │  │ (Vectors)│       │
│  └──────────┘  └──────────┘  └──────────┘  └──────────┘       │
│  ┌──────────┐  ┌──────────┐                                    │
│  │  Redis   │  │  MinIO   │                                    │
│  │(State)   │  │ (Files)  │                                    │
│  └──────────┘  └──────────┘                                    │
└─────────────────────────────────────────────────────────────────┘
```

## Component Responsibilities

### FastAPI Server
- Serves REST API endpoints
- Manages WebSocket connections
- Serves static frontend files
- Enforces authentication

### Orchestrator
- Manages 7-step pipeline execution
- Coordinates 45 agents
- Handles parallel/sequential execution
- Publishes events to Redis

### NIM Client
- Routes requests to correct NVIDIA NIM endpoint
- Manages per-tier API keys
- Handles retries and timeouts

### Storage Layer
- **PostgreSQL**: Investigations, tasks, audit log
- **MongoDB**: Agent findings (per-agent collections)
- **Neo4j**: Entity relationship graph
- **Qdrant**: Vector embeddings for semantic search
- **Redis**: Agent state, caching, pub/sub events
- **MinIO**: Evidence file storage (S3-compatible)

## Data Flow

```
1. Evidence Upload → MinIO + PostgreSQL
2. Pipeline Start → Redis pub/sub
3. Agent Execution → NIM API
4. Finding Storage → MongoDB + Qdrant
5. Entity Extraction → Neo4j
6. Progress Update → Redis → WebSocket → Frontend
7. Report Generation → MongoDB
```

## Scaling Considerations

| Component | Current | Production |
|-----------|---------|------------|
| Workers | 1 | Multiple (Kubernetes) |
| Agents | 45 | 45 (fixed) |
| Concurrency | 8 | Configurable |
| Database | Single | Clustered |
| Cache | Single Redis | Redis Cluster |

---

*See also: [[ADR-001-Technology-Stack]]*
