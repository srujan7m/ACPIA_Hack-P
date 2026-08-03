# Decision Log

> Track all project decisions with dates and reasoning

## 2026-07-30 — Initial Setup

### ADR-001: Technology Stack
- **Decision:** Python + FastAPI + 6 databases
- **Reason:** FastAPI async support, MongoDB for flexible findings, Neo4j for graph queries
- **Alternatives:** Single PostgreSQL (rejected), Pinecone (rejected)

### ADR-002: Agent Design
- **Decision:** 45 agents with SimpleAnalysisAgent base class
- **Reason:** Reduces code duplication by 70%, standardized findings
- **Impact:** 30+ agents use template pattern

### ADR-003: Database Strategy
- **Decision:** 6 databases (PostgreSQL, MongoDB, Neo4j, Qdrant, Redis, MinIO)
- **Reason:** Each optimized for specific access pattern
- **Trade-off:** Increased operational complexity

### ADR-004: NIM Model Tiers
- **Decision:** 6-tier model system with per-tier API keys
- **Reason:** Cost isolation, model selection per agent capability
- **Cost:** ~$0.30-0.50 per investigation

### ADR-005: Pipeline Steps
- **Decision:** 7-step pipeline with parallel/sequential execution
- **Reason:** Balance speed (parallel) with dependencies (sequential)
- **Timing:** ~6.5 minutes per investigation

### ADR-006: Security Model
- **Decision:** API key auth, input validation, audit trail
- **Reason:** Hackathon scope, production recommendations documented
- **Gap:** No JWT/RBAC (production recommendation)

---

## 2026-07-30 — Code Quality Fixes

### Critical Fixes (4)
1. **Hardcoded passwords** → Empty defaults, production validation
2. **CORS wildcard** → Restricted to configured origins
3. **Cypher injection** → Label whitelist validation
4. **SQL injection** → Column whitelist validation

### High Priority Fixes (7)
5. **Missing __init__.py** → Created for communication/, pattern/
6. **WebSocket duplicate Redis** → Reuse existing client
7. **Broken semantic search** → NIM embeddings + Qdrant
8. **Double JSON.loads crash** → Try/except wrapping
9. **NIMClient never closed** → Close on shutdown
10. **MinIO blocks event loop** → asyncio.to_thread wrapper
11. **AGENT_TIMEOUT not loaded** → Added env var read

### Medium Priority Fixes (9)
12. **print() → logging** → Structured logging in core files
13. **SimpleAnalysisAgent base class** → Template for common agents
14. **Hardcoded truncation limits** → MAX_INPUT_CHARS constant
15. **datetime.utcnow() deprecated** → datetime.now(timezone.utc)
16. **API input validation** → Path patterns, upload limits
17. **Qdrant/MinIO disconnect** → Added to manager
18. **Type hints fixed** → Optional[List[Dict]]
19. **Pipeline race condition** → asyncio.Lock per investigation
20. **Basic API auth** → API key middleware

### Low Priority Fixes (6)
21-26. Various small improvements

---

## 2026-07-30 — Requirements Fix

### Problem
- `asyncpg==0.29.0` and `pydantic==2.9.0` need C/Rust compilation on Python 3.14
- No pre-built wheels available

### Solution
- Changed to flexible version constraints (`>=`)
- Updated to `asyncpg>=0.31.0` and `pydantic>=2.13.0`

### Additional Fix
- Renamed `SystemLogsAgent` → `AppBehaviorAgent` in import

---

## Future Decisions (Not Yet Made)

### Production Deployment
- [ ] JWT authentication implementation
- [ ] RBAC role design
- [ ] Rate limiting strategy
- [ ] Monitoring and alerting
- [ ] Backup strategy

### Scaling
- [ ] Kubernetes deployment
- [ ] Database clustering
- [ ] Redis cluster mode
- [ ] MinIO distributed mode

### Features
- [ ] Android Ingestor app
- [ ] Next.js frontend
- [ ] Batch investigation processing
- [ ] Investigation templates

## 2026-08-01 — Neo4j Graph Enhancement

### ADR-007: Neo4j Graph Enhancement for Investigative Insights
- **Decision:** Replace meaningless CO_OCCURRED cliques with 5 semantic relationship types (HAS_PHONE, USES_APP, AT_LOCATION, CONTACTED, RELATED_TO) and enrich nodes/relationships with investigative metadata
- **Reason:** Transform Neo4j graph from noise to actionable intelligence for investigators
- **Impact:** 
  - Eliminated 28 meaningless relationships per investigation
  - Added 25 meaningful, evidence-based relationships
  - All nodes/relationships now show source evidence and confidence
  - Investigators can immediately see *why* entities are connected

---

*Last updated: 2026-07-30*
