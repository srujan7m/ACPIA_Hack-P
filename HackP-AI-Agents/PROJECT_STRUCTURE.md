# HAC'KP 2026 — Project Structure

## Tech Stack Summary

| Layer | Technology | Purpose |
|-------|-----------|---------|
| Frontend | Next.js 15, React 19, TypeScript | Investigation dashboard |
| Backend API | FastAPI (Python 3.12) | REST + WebSocket server |
| Agent Runtime | LangGraph, NVIDIA NIM SDK | 45-agent orchestration |
| Task Queue | Celery + Redis | Async agent execution |
| Primary DB | PostgreSQL 17 | Investigations, tasks, audit |
| Document DB | MongoDB 7 | Agent findings (per-agent collections) |
| Graph DB | Neo4j 5 | Entity relationships, CASE ontology |
| Vector DB | Qdrant 1.9 | Semantic search, embeddings |
| Cache/PubSub | Redis 7 | State, locking, agent events |
| Object Storage | MinIO | Evidence files, media, APKs |
| Android Ingestor | Kotlin, ADB | Root + non-root evidence extraction |
| Infra | Docker Compose | All services local |

---

## Root Directory

```
hackp-2026/
├── android-ingestor/          # Android evidence extraction app
├── ai-platform/               # Backend + Agent runtime
├── frontend/                  # Next.js investigation dashboard
├── infra/                     # Docker, DB init scripts
├── docs/                      # All .md architecture docs
├── .env.example
├── docker-compose.yml
├── Makefile
└── README.md
```

---

## 1. android-ingestor/ (Kotlin)

```
android-ingestor/
├── app/
│   ├── src/main/
│   │   ├── java/com/hackp/ingestor/
│   │   │   ├── MainActivity.kt
│   │   │   ├── core/
│   │   │   │   ├── AdbBridge.kt            # ADB shell command execution
│   │   │   │   ├── RootDetector.kt          # Root detection + su binary check
│   │   │   │   ├── FileManager.kt           # File copy, checksum, zip creation
│   │   │   │   └── ManifestBuilder.kt       # manifest.json generator
│   │   │   ├── collectors/
│   │   │   │   ├── DeviceCollector.kt       # Agent 7: getprop, build props
│   │   │   │   ├── TelephonyCollector.kt    # Agents 12-14: SMS, calls, contacts
│   │   │   │   ├── AppCollector.kt          # Agents 8, 43: packages, APKs
│   │   │   │   ├── BrowserCollector.kt      # Agent 25: Chrome, Firefox DBs
│   │   │   │   ├── LocationCollector.kt     # Agent 27: GPS, WiFi, cell
│   │   │   │   ├── MediaCollector.kt        # Agents 19-21: DCIM, thumbnails
│   │   │   │   ├── NetworkCollector.kt      # Agent 39: WiFi, VPN, interfaces
│   │   │   │   ├── SecurityCollector.kt     # Agent 38: Settings.Secure
│   │   │   │   ├── EmailCollector.kt        # Agent 18: Gmail, Outlook DBs
│   │   │   │   ├── FinanceCollector.kt      # Agent 41: UPI, banking apps
│   │   │   │   ├── LogCollector.kt          # Agents 40, 42: logcat, dumpsys
│   │   │   │   ├── NotificationCollector.kt # Agent 28: notification logs
│   │   │   │   └── MiscCollector.kt         # Clipboard, calendar, notes
│   │   │   └── model/
│   │   │       ├── EvidenceManifest.kt      # manifest.json data class
│   │   │       ├── CollectionResult.kt      # Per-collector result
│   │   │       └── CollectorConfig.kt       # Collection settings
│   │   └── res/
│   │       └── layout/
│   │           └── activity_main.xml
│   ├── build.gradle.kts
│   └── AndroidManifest.xml
├── gradle/
└── settings.gradle.kts
```

---

## 2. ai-platform/ (Python FastAPI)

```
ai-platform/
├── app/
│   ├── main.py                         # FastAPI app, lifespan, CORS
│   ├── config.py                       # Settings, env vars, NIM endpoints
│   │
│   ├── api/                            # REST + WebSocket routes
│   │   ├── __init__.py
│   │   ├── router.py                   # Top-level router
│   │   ├── investigations.py           # CRUD investigations
│   │   ├── evidence.py                 # Upload/download evidence packages
│   │   ├── agents.py                   # Agent status, control, spawn
│   │   ├── findings.py                 # Query agent findings
│   │   ├── reports.py                  # Generate/download reports
│   │   ├── search.py                   # Semantic search across findings
│   │   └── websocket.py                # Real-time event stream
│   │
│   ├── agents/                         # 45 agent implementations
│   │   ├── __init__.py
│   │   ├── base.py                     # BaseAgent class (abstract)
│   │   ├── decision.py                 # Agent 1: Chief orchestrator
│   │   ├── registry.py                 # Agent registry + dependency graph
│   │   │
│   │   ├── control/                    # Agents 2-6: Control/Orchestration
│   │   │   ├── __init__.py
│   │   │   ├── investigation_planner.py # Agent 2: Task planning
│   │   │   ├── agent_routing.py         # Agent 3: Agent selection
│   │   │   ├── evidence_context.py      # Agent 4: RAG evidence retrieval
│   │   │   ├── investigation_state.py   # Agent 5: State tracking
│   │   │   └── verification.py          # Agent 6: Critic/verifier
│   │   │
│   │   ├── foundational/               # Step 2 agents (parallel)
│   │   │   ├── __init__.py
│   │   │   ├── device_profile.py       # Agent 7
│   │   │   ├── app_intel.py            # Agent 8
│   │   │   ├── file_system.py          # Agent 9
│   │   │   ├── metadata_forensics.py   # Agent 10
│   │   │   ├── hash_integrity.py       # Agent 11
│   │   │   ├── sms_intel.py            # Agent 12
│   │   │   └── contacts_intel.py       # Agent 14
│   │   │
│   │   ├── communication/              # Step 3 agents (parallel)
│   │   │   ├── __init__.py
│   │   │   ├── call_intel.py           # Agent 13
│   │   │   ├── messaging_apps.py       # Agent 15
│   │   │   ├── conversation.py         # Agent 16
│   │   │   ├── language.py             # Agent 17
│   │   │   ├── email_intel.py          # Agent 18
│   │   │   ├── image_forensics.py      # Agent 19
│   │   │   ├── ocr.py                  # Agent 20
│   │   │   ├── video_intel.py          # Agent 21
│   │   │   ├── audio_transcription.py  # Agent 22
│   │   │   ├── speaker_analysis.py     # Agent 23
│   │   │   ├── synthetic_detector.py   # Agent 24
│   │   │   ├── browser.py              # Agent 25
│   │   │   ├── search_intent.py        # Agent 26
│   │   │   ├── location_intel.py       # Agent 27
│   │   │   ├── activity_patterns.py    # Agent 28
│   │   │   ├── voice_assistant.py      # Agent 44
│   │   │   ├── accessibility.py        # Agent 38 (partial)
│   │   │   └── notification_intel.py   # Agent 28 (partial)
│   │   │
│   │   ├── entity/                     # Step 4 agents (sequential chain)
│   │   │   ├── __init__.py
│   │   │   ├── entity_extraction.py    # Agent 29
│   │   │   ├── entity_resolution.py    # Agent 30
│   │   │   └── relationship_graph.py   # Agent 31
│   │   │
│   │   ├── pattern/                    # Step 5 agents (parallel)
│   │   │   ├── __init__.py
│   │   │   ├── cross_correlation.py    # Agent 32
│   │   │   ├── timeline.py             # Agent 33
│   │   │   └── anomaly_detection.py    # Agent 34
│   │   │
│   │   ├── reporting/                  # Step 6 agents (parallel)
│   │   │   ├── __init__.py
│   │   │   ├── risk_assessment.py      # Agent 35
│   │   │   ├── investigation_gaps.py   # Agent 36
│   │   │   └── report_generator.py     # Agent 37
│   │   │
│   │   ├── security/                   # Security agents
│   │   │   ├── __init__.py
│   │   │   ├── security_analysis.py    # Agent 38
│   │   │   ├── network_forensics.py    # Agent 39
│   │   │   ├── system_logs.py          # Agent 40
│   │   │   ├── financial_forensics.py  # Agent 41
│   │   │   ├── deleted_evidence.py     # Agent 42
│   │   │   └── apk_analysis.py         # Agent 43
│   │   │
│   │   └── external/                   # Step 7 agents
│   │       ├── __init__.py
│   │       └── data_requests.py        # Agent 45
│   │
│   ├── core/                           # Core engine
│   │   ├── __init__.py
│   │   ├── orchestrator.py             # Pipeline executor (7 steps)
│   │   ├── pipeline.py                 # Step definitions, parallel tracks
│   │   ├── agent_spawner.py            # Dynamic instance spawning
│   │   ├── context.py                  # AgentContext (evidence path, params)
│   │   ├── triggers.py                 # Trigger evaluation engine
│   │   └── events.py                   # Event bus (Redis pub/sub)
│   │
│   ├── nim/                            # NVIDIA NIM integration
│   │   ├── __init__.py
│   │   ├── client.py                   # NIM API client (chat, embed, audio)
│   │   ├── models.py                   # Model registry (Tier 1-6)
│   │   └── structured.py              # JSON structured output parser
│   │
│   ├── prompts/                        # System prompts (one .md per agent)
│   │   ├── 01_decision.md              # Agent 1: Chief orchestrator
│   │   ├── foundational/               # Step 2 agent prompts
│   │   │   ├── 07_device_profile.md
│   │   │   ├── 08_app_intel.md
│   │   │   ├── 09_file_system.md
│   │   │   ├── 10_metadata_forensics.md
│   │   │   ├── 11_hash_integrity.md
│   │   │   ├── 12_sms_intel.md
│   │   │   └── 14_contacts_intel.md
│   │   ├── communication/              # Step 3 agent prompts
│   │   │   ├── 13_call_intel.md
│   │   │   ├── 15_messaging_apps.md
│   │   │   ├── 16_conversation.md
│   │   │   ├── 17_language.md
│   │   │   ├── 18_email_intel.md
│   │   │   ├── 19_image_forensics.md
│   │   │   ├── 20_ocr.md
│   │   │   ├── 21_video_intel.md
│   │   │   ├── 22_audio_transcription.md
│   │   │   ├── 23_speaker_analysis.md
│   │   │   ├── 24_synthetic_detector.md
│   │   │   ├── 25_browser.md
│   │   │   ├── 26_search_intent.md
│   │   │   ├── 27_location_intel.md
│   │   │   ├── 28_activity_patterns.md
│   │   │   └── 44_voice_assistant.md
│   │   ├── entity/                     # Step 4 agent prompts
│   │   │   ├── 29_entity_extraction.md
│   │   │   ├── 30_entity_resolution.md
│   │   │   └── 31_relationship_graph.md
│   │   ├── pattern/                    # Step 5 agent prompts
│   │   │   ├── 32_cross_correlation.md
│   │   │   ├── 33_timeline.md
│   │   │   └── 34_anomaly_detection.md
│   │   ├── reporting/                  # Step 6 agent prompts
│   │   │   ├── 35_risk_assessment.md
│   │   │   ├── 36_investigation_gaps.md
│   │   │   └── 37_report_generator.md
│   │   ├── security/                   # Security agent prompts
│   │   │   ├── 38_security_analysis.md
│   │   │   ├── 39_network_forensics.md
│   │   │   ├── 40_system_logs.md
│   │   │   ├── 41_financial_forensics.md
│   │   │   ├── 42_deleted_evidence.md
│   │   │   └── 43_apk_analysis.md
│   │   └── external/                   # Step 7 agent prompts
│   │       └── 45_data_requests.md
│   │
│   ├── storage/                        # Database layer
│   │   ├── __init__.py
│   │   ├── postgresql.py               # Investigations, tasks, audit
│   │   ├── mongodb.py                  # Agent findings (per-agent collection)
│   │   ├── neo4j_client.py             # Entity graph (CASE/UCO ontology)
│   │   ├── qdrant_client.py            # Vector embeddings
│   │   ├── redis_client.py             # State, locks, pub/sub
│   │   └── minio_client.py             # Evidence file storage
│   │
│   ├── models/                         # Pydantic schemas
│   │   ├── __init__.py
│   │   ├── investigation.py            # InvestigationCreate, InvestigationDB
│   │   ├── evidence.py                 # EvidencePackage, Manifest
│   │   ├── agent.py                    # AgentTask, AgentState, Finding
│   │   ├── findings.py                 # AgentFinding (MongoDB document)
│   │   ├── graph.py                    # EntityNode, EntityEdge (Neo4j)
│   │   └── report.py                   # ReportTemplate, ReportSection
│   │
│   └── utils/
│       ├── __init__.py
│       ├── hash.py                     # SHA-256, evidence integrity
│       ├── timestamp.py                # Timeline normalization
│       └── logger.py                   # Structured logging
│
├── tests/
│   ├── test_agents/
│   ├── test_api/
│   ├── test_storage/
│   └── conftest.py
│
├── alembic/                            # PostgreSQL migrations
│   ├── env.py
│   └── versions/
│
├── scripts/
│   ├── init_mongodb.py                 # Create agent collections + indexes
│   ├── init_neo4j.py                   # CASE/UCO schema + constraints
│   ├── init_qdrant.py                  # Create collections + index config
│   ├── seed_demo.py                    # Load demo evidence package
│   └── run_pipeline.py                 # CLI: run pipeline on evidence
│
├── pyproject.toml                      # Python deps (uv/pip)
├── Dockerfile
└── .env.example
```

---

## 3. frontend/ (Next.js 15)

```
frontend/
├── src/
│   ├── app/
│   │   ├── layout.tsx                  # Root layout, providers
│   │   ├── page.tsx                    # Landing / recent investigations
│   │   ├── investigations/
│   │   │   ├── page.tsx                # Investigation list
│   │   │   └── [id]/
│   │   │       ├── page.tsx            # Investigation dashboard
│   │   │       ├── timeline/
│   │   │       │   └── page.tsx        # Timeline view
│   │   │       ├── entities/
│   │   │       │   └── page.tsx        # Entity relationship graph
│   │   │       ├── findings/
│   │   │       │   └── page.tsx        # All findings table
│   │   │       ├── evidence/
│   │   │       │   └── page.tsx        # Evidence browser
│   │   │       ├── report/
│   │   │       │   └── page.tsx        # Generated report view
│   │   │       └── graph/
│   │   │           └── page.tsx        # Neo4j graph visualization
│   │   ├── search/
│   │   │   └── page.tsx                # Semantic search across all
│   │   └── upload/
│   │       └── page.tsx                # Upload evidence package
│   │
│   ├── components/
│   │   ├── layout/
│   │   │   ├── Sidebar.tsx
│   │   │   ├── Header.tsx
│   │   │   └── Breadcrumb.tsx
│   │   ├── dashboard/
│   │   │   ├── PipelineProgress.tsx    # 7-step progress bar
│   │   │   ├── AgentStatusGrid.tsx     # 45-agent status cards
│   │   │   ├── RiskScoreCard.tsx       # Agent 35 output
│   │   │   ├── FindingsSummary.tsx     # Key findings feed
│   │   │   └── ActivityFeed.tsx        # Real-time agent events
│   │   ├── timeline/
│   │   │   ├── TimelineView.tsx        # Horizontal timeline
│   │   │   └── EventCard.tsx           # Single event node
│   │   ├── entities/
│   │   │   ├── EntityGraph.tsx         # Force-directed graph
│   │   │   └── EntityTable.tsx         # Entity list + search
│   │   ├── findings/
│   │   │   ├── FindingsTable.tsx       # Sortable/filterable table
│   │   │   └── FindingDetail.tsx       # Single finding modal
│   │   ├── evidence/
│   │   │   ├── FileExplorer.tsx        # Tree view of evidence
│   │   │   ├── ImageViewer.tsx         # Image forensics viewer
│   │   │   └── AudioPlayer.tsx         # Audio evidence player
│   │   ├── report/
│   │   │   ├── ReportBuilder.tsx       # Report section editor
│   │   │   └── ReportPreview.tsx       # PDF preview
│   │   └── shared/
│   │       ├── ConfidenceBadge.tsx     # Confidence score pill
│   │       ├── AgentBadge.tsx          # Agent ID + name chip
│   │       └── EvidenceLink.tsx        # Link to source evidence
│   │
│   ├── hooks/
│   │   ├── useWebSocket.ts             # WS connection + reconnect
│   │   ├── useInvestigation.ts         # Fetch investigation data
│   │   ├── useFindings.ts              # Fetch/query findings
│   │   └── usePipeline.ts              # Pipeline progress state
│   │
│   ├── lib/
│   │   ├── api.ts                      # REST API client
│   │   ├── ws.ts                       # WebSocket manager
│   │   └── utils.ts                    # Date formatting, helpers
│   │
│   └── types/
│       ├── investigation.ts
│       ├── finding.ts
│       ├── agent.ts
│       └── websocket.ts
│
├── public/
│   └── report-templates/
│       ├── executive-summary.hbs        # Handlebars templates
│       └── detailed-report.hbs
│
├── package.json
├── tsconfig.json
├── next.config.ts
├── Dockerfile
└── .env.example
```

---

## 4. infra/

```
infra/
├── docker-compose.yml                  # All services
├── docker-compose.dev.yml              # Dev overrides (hot reload)
│
├── postgresql/
│   ├── init.sql                        # Create DB, schemas, extensions
│   └── migrations/                     # Alembic output
│
├── mongodb/
│   ├── init.js                         # Create collections + indexes
│   └── seed.js                         # Demo data
│
├── neo4j/
│   ├── init.cypher                     # CASE/UCO ontology schema
│   └── constraints.cypher              # Unique indexes
│
├── qdrant/
│   └── init.json                       # Collection config
│
├── redis/
│   └── redis.conf                      # Max memory, eviction
│
├── minio/
│   └── init.sh                         # Create buckets
│
└── nginx/
    └── nginx.conf                      # Reverse proxy (prod)
```

---

## 5. docs/

```
docs/
├── AGENT_ARCHITECTURE.md               # 45-agent system design
├── AI_AGENT_IMPLEMENTATION_PLAN.md     # Execution pipeline plan
├── ANDROID_INGESTOR_DATA_COLLECTION.md # Evidence extraction spec
└── PROJECT_STRUCTURE.md                # This file
```

---

## Docker Compose (services)

```yaml
services:
  postgres:     # PostgreSQL 17 — investigations, tasks, audit
  mongodb:      # MongoDB 7 — agent findings
  neo4j:        # Neo4j 5 — entity graph
  qdrant:       # Qdrant 1.9 — vector search
  redis:        # Redis 7 — cache, pub/sub, Celery broker
  minio:        # MinIO — evidence file storage
  api:          # FastAPI — REST + WebSocket
  celery-worker: # Celery — async agent execution
  celery-beat:  # Celery Beat — scheduled tasks
  frontend:     # Next.js 15 — dashboard UI
```

---

## Development Workflow

```bash
# 1. Start all infrastructure
docker compose up -d postgres mongodb neo4j qdrant redis minio

# 2. Init databases
python infra/mongodb/init.js
python infra/neo4j/init.cypher
python infra/qdrant/init.json

# 3. Start backend
cd ai-platform && uvicorn app.main:app --reload

# 4. Start Celery worker
celery -A app.core.orchestrator worker -l info -c 8

# 5. Start frontend
cd frontend && npm run dev

# 6. Upload evidence & run pipeline
curl -X POST http://localhost:8000/api/evidence/upload \
  -F "file=@evidence.zip"
```

---

## Key Entry Points

| File | What it does |
|------|-------------|
| `ai-platform/app/main.py` | FastAPI app bootstrap |
| `ai-platform/app/core/orchestrator.py` | Runs 7-step pipeline |
| `ai-platform/app/core/pipeline.py` | Step definitions + parallel tracks |
| `ai-platform/app/agents/base.py` | BaseAgent abstract class |
| `ai-platform/app/agents/decision.py` | Agent 1 — Chief (dynamic prompt injection) |
| `ai-platform/app/nim/client.py` | NVIDIA NIM API calls |
| `ai-platform/app/nim/prompts.py` | Loads .md files from prompts/ directory |
| `ai-platform/prompts/` | 45 agent system prompts (.md files) |
| `ai-platform/app/storage/mongodb.py` | Agent findings CRUD |
| `ai-platform/app/api/websocket.py` | Real-time events to frontend |
| `android-ingestor/.../MainActivity.kt` | Android app entry |
| `frontend/src/app/layout.tsx` | Next.js app root |
