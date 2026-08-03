# AI Platform — Complete Architecture Diagram

## System Overview

```
┌─────────────────────────────────────────────────────────────────────────────┐
│                              AI PLATFORM                                    │
│                         HAC'KP 2026 — ACPIA                                │
├─────────────────────────────────────────────────────────────────────────────┤
│                                                                             │
│  ┌──────────────┐    ┌──────────────┐    ┌──────────────┐                  │
│  │   Frontend   │◄──►│   FastAPI    │◄──►│   Celery     │                  │
│  │  Next.js 15  │    │   REST API   │    │   Workers    │                  │
│  │  Port 3000   │    │   Port 8000  │    │   8 threads  │                  │
│  └──────┬───────┘    └──────┬───────┘    └──────┬───────┘                  │
│         │ WebSocket         │ REST               │                          │
│         │ SSE               │                    │                          │
│         ▼                   ▼                    ▼                          │
│  ┌─────────────────────────────────────────────────────────────────┐       │
│  │                     ORCHESTRATION LAYER                         │       │
│  │                                                                 │       │
│  │  ┌─────────────┐  ┌──────────────┐  ┌─────────────────────┐   │       │
│  │  │ Orchestrator│  │   Pipeline   │  │  Agent Spawner      │   │       │
│  │  │ (7 Steps)   │  │  (Parallel   │  │  (Dynamic Instance  │   │       │
│  │  │             │  │   Tracks)    │  │   Creation)         │   │       │
│  │  └─────────────┘  └──────────────┘  └─────────────────────┘   │       │
│  │                                                                 │       │
│  │  ┌─────────────┐  ┌──────────────┐  ┌─────────────────────┐   │       │
│  │  │   Triggers  │  │  Event Bus   │  │  Data Access Layer  │   │       │
│  │  │  (Firing    │  │  (Redis      │  │  (Cross-Agent       │   │       │
│  │  │   Rules)    │  │   Pub/Sub)   │  │   Reads)            │   │       │
│  │  └─────────────┘  └──────────────┘  └─────────────────────┘   │       │
│  └─────────────────────────────────────────────────────────────────┘       │
│                                      │                                      │
│                                      ▼                                      │
│  ┌─────────────────────────────────────────────────────────────────┐       │
│  │                       AGENT LAYER (45 Agents)                    │       │
│  │                                                                 │       │
│  │  Step 1          Step 2              Step 3                     │       │
│  │  ┌─────┐    ┌─────────────────┐   ┌──────────────────────┐    │       │
│  │  │ 11  │    │ 7  8  9  10     │   │ 13 15 16 17 18       │    │       │
│  │  │Hash │    │ 12 14           │   │ 19 20 21 22 23       │    │       │
│  │  └─────┘    │ 38 39 40 42 43  │   │ 24 25 26 27 28       │    │       │
│  │             │ (19 agents       │   │ 38 44 (17 agents     │    │       │
│  │             │  parallel)       │   │  parallel)            │    │       │
│  │             └─────────────────┘   └──────────────────────┘    │       │
│  │                                                                 │       │
│  │  Step 4              Step 5            Step 6        Step 7     │       │
│  │  ┌─────────┐    ┌───────────┐    ┌─────────┐    ┌─────────┐  │       │
│  │  │ 29→30→31│    │ 32 33 34  │    │ 35 36 37│    │   45    │  │       │
│  │  │ (chain) │    │ (parallel)│    │(parallel)│    │External │  │       │
│  │  └─────────┘    └───────────┘    └─────────┘    └─────────┘  │       │
│  └─────────────────────────────────────────────────────────────────┘       │
│                                      │                                      │
│                                      ▼                                      │
│  ┌─────────────────────────────────────────────────────────────────┐       │
│  │                      NVIDIA NIM API LAYER                       │       │
│  │                                                                 │       │
│  │  ┌─────────────────┐  ┌───────────────┐  ┌────────────────┐   │       │
│  │  │  Chat Models    │  │Embed Models   │  │ Audio Models   │   │       │
│  │  │ Tier 1: Ultra   │  │ Tier 4:       │  │ Tier 5:        │   │       │
│  │  │ Tier 2: Nano    │  │  Embed        │  │  Whisper V3    │   │       │
│  │  │ Tier 3: Maverick│  │  Rerank       │  │  Parakeet      │   │       │
│  │  └─────────────────┘  └───────────────┘  └────────────────┘   │       │
│  └─────────────────────────────────────────────────────────────────┘       │
│                                      │                                      │
│                                      ▼                                      │
│  ┌─────────────────────────────────────────────────────────────────┐       │
│  │                    PROMPTS LAYER (45 .md files)                  │       │
│  │                                                                 │       │
│  │  prompts/                                                      │       │
│  │  ├── 01_decision.md              ← Agent 1 (Chief)             │       │
│  │  ├── foundational/               ← Agents 7-14                 │       │
│  │  │   ├── 07_device_profile.md                                  │       │
│  │  │   ├── 08_app_intel.md                                       │       │
│  │  │   ├── 09_file_system.md                                     │       │
│  │  │   ├── 10_metadata_forensics.md                              │       │
│  │  │   ├── 11_hash_integrity.md                                  │       │
│  │  │   ├── 12_sms_intel.md                                       │       │
│  │  │   └── 14_contacts_intel.md                                  │       │
│  │  ├── communication/              ← Agents 13-28, 44            │       │
│  │  ├── entity/                     ← Agents 29-31                │       │
│  │  ├── pattern/                    ← Agents 32-34                │       │
│  │  ├── reporting/                  ← Agents 35-37                │       │
│  │  ├── security/                   ← Agents 38-43                │       │
│  │  └── external/                   ← Agent 45                    │       │
│  │                                                                 │       │
│  │  Chief Agent can inject dynamic extra_instructions per query    │       │
│  └─────────────────────────────────────────────────────────────────┘       │
│                                      │                                      │
│                                      ▼                                      │
│  ┌─────────────────────────────────────────────────────────────────┐       │
│  │                      STORAGE LAYER (6 DBs)                      │       │
│  │                                                                 │       │
│  │  ┌──────────┐ ┌──────────┐ ┌──────────┐ ┌──────────┐         │       │
│  │  │PostgreSQL│ │ MongoDB  │ │  Neo4j   │ │  Qdrant  │         │       │
│  │  │ 5432     │ │ 27017    │ │  7687    │ │  6333    │         │       │
│  │  │          │ │          │ │          │ │          │         │       │
│  │  │ Invest-  │ │ Agent    │ │ Entity   │ │ Vector   │         │       │
│  │  │ igations │ │ Findings │ │ Graph    │ │ Search   │         │       │
│  │  │ Tasks    │ │ (per-    │ │ CASE/UCO │ │ Embed-   │         │       │
│  │  │ Audit    │ │  agent)  │ │ Ontology │ │ dings    │         │       │
│  │  └──────────┘ └──────────┘ └──────────┘ └──────────┘         │       │
│  │                                                                 │       │
│  │  ┌──────────┐ ┌──────────┐                                     │       │
│  │  │  Redis   │ │  MinIO   │                                     │       │
│  │  │  6379    │ │  9000    │                                     │       │
│  │  │          │ │          │                                     │       │
│  │  │ State    │ │ Evidence │                                     │       │
│  │  │ Cache    │ │ Files    │                                     │       │
│  │  │ Pub/Sub  │ │ Media    │                                     │       │
│  │  │ Locks    │ │ APKs     │                                     │       │
│  │  └──────────┘ └──────────┘                                     │       │
│  └─────────────────────────────────────────────────────────────────┘       │
│                                                                             │
└─────────────────────────────────────────────────────────────────────────────┘
```

---

## Detailed Component Interaction

```
                          ┌─────────────────┐
                          │    Frontend     │
                          │   (Next.js)     │
                          └────────┬────────┘
                                   │
                    WebSocket ─────┼───── REST API
                    SSE Push       │
                                   ▼
                          ┌─────────────────┐
                          │    FastAPI      │
                          │   (Port 8000)   │
                          │                 │
                          │  /api/invest-   │
                          │   igations      │
                          │  /api/evidence  │
                          │  /api/agents    │
                          │  /api/findings  │
                          │  /api/reports   │
                          │  /api/search    │
                          │  /ws            │
                          └────────┬────────┘
                                   │
                    ┌──────────────┼──────────────┐
                    │              │              │
                    ▼              ▼              ▼
           ┌──────────────┐ ┌──────────┐ ┌──────────────┐
           │  Evidence    │ │ Agent    │ │  Findings    │
           │  Upload      │ │ Control  │ │  Query       │
           │  Handler     │ │ Handler  │ │  Handler     │
           └──────┬───────┘ └────┬─────┘ └──────┬───────┘
                  │              │              │
                  ▼              ▼              ▼
           ┌──────────────────────────────────────────┐
           │              Orchestrator                 │
           │                                          │
           │  1. Receive evidence.zip                 │
           │  2. Extract manifest.json                │
           │  3. Upload to MinIO                      │
           │  4. Create investigation in PostgreSQL   │
           │  5. Start 7-step pipeline                │
           │  6. Spawn agents via Celery              │
           │  7. Monitor via Redis pub/sub            │
           │  8. Push events via WebSocket            │
           └────────────────────┬─────────────────────┘
                                │
          ┌─────────────────────┼─────────────────────┐
          │                     │                     │
          ▼                     ▼                     ▼
   ┌─────────────┐      ┌─────────────┐      ┌─────────────┐
   │  Celery     │      │  Celery     │      │  Celery     │
   │  Worker 1   │      │  Worker 2   │      │  Worker N   │
   │  (8 threads)│      │  (8 threads)│      │  (8 threads)│
   └──────┬──────┘      └──────┬──────┘      └──────┬──────┘
          │                     │                     │
          └─────────────────────┼─────────────────────┘
                                │
                                ▼
          ┌─────────────────────────────────────────────┐
          │                Agent Runtime                 │
          │                                             │
          │   ┌─────────────────────────────────────┐   │
          │   │           BaseAgent                  │   │
          │   │                                     │   │
          │   │  context.evidence_path               │   │
          │   │  context.data_access                 │   │
          │   │  context.nim_client                  │   │
          │   │  context.investigation_id            │   │
          │   │                                     │   │
          │   │  run(context) → AgentFinding         │   │
          │   └─────────────────────────────────────┘   │
          │                     │                       │
          │                     ▼                       │
          │   ┌─────────────────────────────────────┐   │
          │   │         Data Access Layer            │   │
          │   │                                     │   │
          │   │  get_findings(agent_id)             │   │
          │   │  graph_query(cypher)                │   │
          │   │  semantic_search(query)             │   │
          │   │  get_partial(agent_id)              │   │
          │   └─────────────────────────────────────┘   │
          └─────────────────────────────────────────────┘
                                │
                                ▼
          ┌─────────────────────────────────────────────┐
          │              Storage Manager                 │
          │                                             │
          │   save_finding(finding):                    │
          │     ├── MongoDB:   insert_one()            │
          │     ├── Qdrant:    upsert(vector)          │
          │     ├── Neo4j:     MERGE entities          │
          │     ├── PostgreSQL: UPDATE task status     │
          │     └── Redis:     PUBLISH event           │
          └─────────────────────────────────────────────┘
```

---

## Pipeline Execution Flow

```
STEP 1: Hash Verification
┌─────────────────────────────────────────────────────────────┐
│  Agent 11 (Hash Integrity)                                  │
│  ├── Read evidence.zip from MinIO                           │
│  ├── Compute SHA-256 for all files                          │
│  ├── Compare with manifest.json hashes                      │
│  └── Write → PostgreSQL (investigation.hash_status)         │
└─────────────────────────────────┬───────────────────────────┘
                                  │
                                  ▼
STEP 2: Foundational Analysis (19 agents, 3 parallel tracks)
┌─────────────────────────────────────────────────────────────┐
│                                                             │
│  Track A: Device & Media                                    │
│  ┌─────┐ ┌─────┐ ┌─────┐ ┌─────┐ ┌─────┐ ┌─────┐ ┌─────┐│
│  │  7  │ │  8  │ │  9  │ │ 10  │ │ 12  │ │ 14  │ │ 11  ││
│  │Devce│ │ Apps│ │Files│ │Meta │ │ SMS │ │Cncts│ │Hash ││
│  └──┬──┘ └──┬──┘ └──┬──┘ └──┬──┘ └──┬──┘ └──┬──┘ └──┬──┘│
│     │       │       │       │       │       │       │    │
│     ▼       ▼       ▼       ▼       ▼       ▼       ▼    │
│  ┌─────────────────────────────────────────────────────┐  │
│  │                MongoDB (per-agent collections)       │  │
│  └─────────────────────────────────────────────────────┘  │
│                                                             │
│  Track B: Security & Network                                │
│  ┌─────┐ ┌─────┐ ┌─────┐ ┌─────┐                         │
│  │ 38  │ │ 39  │ │ 40  │ │ 42  │                         │
│  │Secur│ │Net  │ │Logs │ │Deltd│                         │
│  └──┬──┘ └──┬──┘ └──┬──┘ └──┬──┘                         │
│     │       │       │       │                             │
│     ▼       ▼       ▼       ▼                             │
│  ┌─────────────────────────────────────────────────────┐  │
│  │                MongoDB (per-agent collections)       │  │
│  └─────────────────────────────────────────────────────┘  │
│                                                             │
│  Track C: Banking & APK                                     │
│  ┌─────┐ ┌─────┐                                          │
│  │ 41  │ │ 43  │                                          │
│  │Finan│ │ APK │                                          │
│  └──┬──┘ └──┬──┘                                          │
│     │       │                                             │
│     ▼       ▼                                             │
│  ┌─────────────────────────────────────────────────────┐  │
│  │                MongoDB (per-agent collections)       │  │
│  └─────────────────────────────────────────────────────┘  │
└─────────────────────────────────┬───────────────────────────┘
                                  │
                                  ▼
STEP 3: Communication & Media (17 agents, 3 parallel tracks)
┌─────────────────────────────────────────────────────────────┐
│                                                             │
│  Track A: Messaging                                         │
│  ┌─────┐ ┌─────┐ ┌─────┐ ┌─────┐ ┌─────┐                  │
│  │ 13  │ │ 15  │ │ 16  │ │ 17  │ │ 18  │                  │
│  │Calls│ │WApp │ │Convo│ │ Lang│ │Email│                  │
│  └──┬──┘ └──┬──┘ └──┬──┘ └──┬──┘ └──┬──┘                  │
│     │       │       │       │       │                     │
│     ▼       ▼       ▼       ▼       ▼                     │
│  ┌─────────────────────────────────────────────────────┐  │
│  │  Agent 13 reads Agent 14 contacts (from Step 2)     │  │
│  │  Agent 15 reads Agent 14 contacts (from Step 2)     │  │
│  │  Agent 16 reads Agents 12,13,15 (from Step 2-3)     │  │
│  │  Agent 17 reads Agents 12,15 (from Step 2-3)        │  │
│  └─────────────────────────────────────────────────────┘  │
│                                                             │
│  Track B: Media Analysis                                    │
│  ┌─────┐ ┌─────┐ ┌─────┐ ┌─────┐ ┌─────┐ ┌─────┐ ┌─────┐│
│  │ 19  │ │ 20  │ │ 21  │ │ 22  │ │ 23  │ │ 24  │ │ 44  ││
│  │Image│ │ OCR │ │Video│ │Audio│ │Speak│ │Synth│ │Voice││
│  └──┬──┘ └──┬──┘ └──┬──┘ └──┬──┘ └──┬──┘ └──┬──┘ └──┬──┘│
│     │       │       │       │       │       │       │    │
│     ▼       ▼       ▼       ▼       ▼       ▼       ▼    │
│  ┌─────────────────────────────────────────────────────┐  │
│  │                MongoDB + Qdrant (embeddings)         │  │
│  └─────────────────────────────────────────────────────┘  │
│                                                             │
│  Track C: Activity & Context                                │
│  ┌─────┐ ┌─────┐ ┌─────┐ ┌─────┐ ┌─────┐ ┌─────┐         │
│  │ 25  │ │ 26  │ │ 27  │ │ 28  │ │ 38  │ │ 44  │         │
│  │Brwsr│ │Srch │ │Locat│ │Activ│ │Acces│ │Voice│         │
│  └──┬──┘ └──┬──┘ └──┬──┘ └──┬──┘ └──┬──┘ └──┬──┘         │
│     │       │       │       │       │       │             │
│     ▼       ▼       ▼       ▼       ▼       ▼             │
│  ┌─────────────────────────────────────────────────────┐  │
│  │  Agent 28 reads Agents 7,8,12,13,14,15 (Step 2-3)  │  │
│  └─────────────────────────────────────────────────────┘  │
└─────────────────────────────────┬───────────────────────────┘
                                  │
                                  ▼
STEP 4: Entity Pipeline (Sequential Chain)
┌─────────────────────────────────────────────────────────────┐
│                                                             │
│  ┌─────┐    ┌─────┐    ┌─────┐                             │
│  │ 29  │───►│ 30  │───►│ 31  │                             │
│  │Extra│    │Reslv│    │Graph│                             │
│  │ct   │    │     │    │     │                             │
│  └─────┘    └─────┘    └─────┘                             │
│                                                             │
│  Agent 29: Extracts entities from ALL previous findings     │
│            → writes to MongoDB                              │
│                                                             │
│  Agent 30: Resolves duplicates across agents                │
│            → "Rahul" = "Rohit" = "+91-9876543210"          │
│            → writes canonical entity to MongoDB             │
│                                                             │
│  Agent 31: Builds semantic relationship graph               │
│            → writes to Neo4j with investigative metadata   │
│            → writes to Qdrant (entity embeddings)          │
│            → Creates 5 semantic relationship types:        │
│              HAS_PHONE, USES_APP, AT_LOCATION, CONTACTED,  │
│              RELATED_TO                                    │
│            → Enriches nodes/relationships with evidence,   │
│              confidence, source agent info                 │
│                                                             │
└─────────────────────────────────┬───────────────────────────┘
                                  │
                                  ▼
STEP 5: Pattern Detection (3 parallel)
┌─────────────────────────────────────────────────────────────┐
│                                                             │
│  ┌─────┐    ┌─────┐    ┌─────┐                             │
│  │ 32  │    │ 33  │    │ 34  │                             │
│  │Cross│    │Time-│    │Anom-│                             │
│  │Crrlt│    │line │    │aly  │                             │
│  └──┬──┘    └──┬──┘    └──┬──┘                             │
│     │          │          │                                │
│     ▼          ▼          ▼                                │
│  ┌─────────────────────────────────────────────────────┐  │
│  │  All 3 read from MongoDB (ALL previous findings)    │  │
│  │  Agent 32: Cross-source correlations                 │  │
│  │  Agent 33: Unified timeline from ALL timestamped     │  │
│  │  Agent 34: Behavioral anomalies vs patterns          │  │
│  └─────────────────────────────────────────────────────┘  │
│                                                             │
└─────────────────────────────────┬───────────────────────────┘
                                  │
                                  ▼
STEP 6: Risk & Report (3 parallel)
┌─────────────────────────────────────────────────────────────┐
│                                                             │
│  ┌─────┐    ┌─────┐    ┌─────┐                             │
│  │ 35  │    │ 36  │    │ 37  │                             │
│  │ Risk│    │ Gaps│    │ Rprt│                             │
│  └──┬──┘    └──┬──┘    └──┬──┘                             │
│     │          │          │                                │
│     ▼          ▼          ▼                                │
│  ┌─────────────────────────────────────────────────────┐  │
│  │  All 3 read from MongoDB (ALL previous findings)    │  │
│  │  Agent 35: Risk score (0-100) + justification        │  │
│  │  Agent 36: Missing evidence + data request drafts    │  │
│  │  Agent 37: Final report (HTML/Markdown/PDF)          │  │
│  └─────────────────────────────────────────────────────┘  │
│                                                             │
└─────────────────────────────────┬───────────────────────────┘
                                  │
                                  ▼
STEP 7: External Requests
┌─────────────────────────────────────────────────────────────┐
│                                                             │
│  ┌─────┐                                                   │
│  │ 45  │                                                   │
│  │Ext  │                                                   │
│  └──┬──┘                                                   │
│     │                                                      │
│     ▼                                                      │
│  ┌─────────────────────────────────────────────────────┐  │
│  │  Reads Agent 36 gaps                                │  │
│  │  Generates draft emails to:                         │  │
│  │    - ISPs (IP logs)                                 │  │
│  │    - Phone carriers (location data)                 │  │
│  │    - App companies (account data)                   │  │
│  │  ⚠️ NEVER sends without human approval              │  │
│  └─────────────────────────────────────────────────────┘  │
│                                                             │
└─────────────────────────────────────────────────────────────┘
```

---

## Data Flow: Evidence Package → Agent → Storage → Frontend

```
┌─────────────────────────────────────────────────────────────────────┐
│                    EVIDENCE PACKAGE LIFECYCLE                        │
├─────────────────────────────────────────────────────────────────────┤
│                                                                     │
│  ┌──────────┐      ┌──────────┐      ┌──────────┐                 │
│  │ evidence │      │ Upload   │      │  MinIO   │                 │
│  │   .zip   │─────►│ Handler  │─────►│ Bucket   │                 │
│  │          │      │ (FastAPI)│      │          │                 │
│  └──────────┘      └────┬─────┘      └──────────┘                 │
│                         │                                          │
│                         ▼                                          │
│                   ┌──────────┐                                     │
│                   │ manifest │                                     │
│                   │  .json   │                                     │
│                   └────┬─────┘                                     │
│                        │                                           │
│                        ▼                                           │
│              ┌──────────────────┐                                  │
│              │   Orchestrator   │                                  │
│              │                  │                                  │
│              │ 1. Validate hash │                                  │
│              │ 2. Create invest.│                                  │
│              │    in PostgreSQL │                                  │
│              │ 3. Start pipeline│                                  │
│              └────────┬─────────┘                                  │
│                       │                                            │
│                       ▼                                            │
│              ┌──────────────────┐                                  │
│              │  Celery Workers  │                                  │
│              │                  │                                  │
│              │  Task per agent  │                                  │
│              │  8 threads × N   │                                  │
│              └────────┬─────────┘                                  │
│                       │                                            │
│                       ▼                                            │
│              ┌──────────────────┐                                  │
│              │  Agent Runtime   │                                  │
│              │                  │                                  │
│              │  1. Read from    │                                  │
│              │     MinIO        │                                  │
│              │  2. Call NIM API │                                  │
│              │  3. Return       │                                  │
│              │     AgentFinding │                                  │
│              └────────┬─────────┘                                  │
│                       │                                            │
│                       ▼                                            │
│              ┌──────────────────┐                                  │
│              │ Storage Manager  │                                  │
│              │                  │                                  │
│              │ save_finding():  │                                  │
│              │  ├─ MongoDB      │                                  │
│              │  ├─ Qdrant       │                                  │
│              │  ├─ Neo4j        │                                  │
│              │  ├─ PostgreSQL   │                                  │
│              │  └─ Redis        │                                  │
│              └────────┬─────────┘                                  │
│                       │                                            │
│                       ▼                                            │
│              ┌──────────────────┐                                  │
│              │    Redis         │                                  │
│              │   Pub/Sub        │                                  │
│              │                  │                                  │
│              │ PUBLISH:         │                                  │
│              │ pipeline:events  │                                  │
│              └────────┬─────────┘                                  │
│                       │                                            │
│                       ▼                                            │
│              ┌──────────────────┐                                  │
│              │  WebSocket       │                                  │
│              │  Handler         │                                  │
│              │                  │                                  │
│              │ SUBSCRIBE:       │                                  │
│              │ pipeline:events  │                                  │
│              │                  │                                  │
│              │ BROADCAST:       │                                  │
│              │ ws://frontend    │                                  │
│              └────────┬─────────┘                                  │
│                       │                                            │
│                       ▼                                            │
│              ┌──────────────────┐                                  │
│              │    Frontend      │                                  │
│              │                  │                                  │
│              │ AgentStatusGrid  │                                  │
│              │ PipelineProgress │                                  │
│              │ ActivityFeed     │                                  │
│              │ FindingsTable    │                                  │
│              └──────────────────┘                                  │
│                                                                     │
└─────────────────────────────────────────────────────────────────────┘
```

---

## Cross-Agent Data Access Pattern

```
┌─────────────────────────────────────────────────────────────────────┐
│                CROSS-AGENT DATA ACCESS                              │
├─────────────────────────────────────────────────────────────────────┤
│                                                                     │
│  Agent 13 (Call Intel) — Running                                    │
│  │                                                                  │
│  ├── Finds call spike                                               │
│  │                                                                  │
│  ├── context.data_access.get_findings(agent_id=15)                  │
│  │        │                                                         │
│  │        ▼                                                         │
│  │   ┌──────────────────┐                                           │
│  │   │   MongoDB        │                                           │
│  │   │                  │                                           │
│  │   │ investigation_   │                                           │
│  │   │ abc.whatsapp_    │                                           │
│  │   │ intel.findings   │                                           │
│  │   │                  │                                           │
│  │   │ {                │                                           │
│  │   │   threat_type:   │                                           │
│  │   │   "blackmail",   │                                           │
│  │   │   confidence:    │                                           │
│  │   │   0.94,          │                                           │
│  │   │   entities: [...]│                                           │
│  │   │ }                │                                           │
│  │   └──────────────────┘                                           │
│  │        │                                                         │
│  │        ▼                                                         │
│  │   Returns: Agent 15's threat findings                            │
│  │                                                                  │
│  ├── context.data_access.get_findings(agent_id=27)                  │
│  │        │                                                         │
│  │        ▼                                                         │
│  │   ┌──────────────────┐                                           │
│  │   │   MongoDB        │                                           │
│  │   │                  │                                           │
│  │   │ investigation_   │                                           │
│  │   │ abc.location_    │                                           │
│  │   │ intel.findings   │                                           │
│  │   │                  │                                           │
│  │   │ {                │                                           │
│  │   │   pattern:       │                                           │
│  │   │   "stalking",    │                                           │
│  │   │   locations:     │                                           │
│  │   │   [...]          │                                           │
│  │   │ }                │                                           │
│  │   └──────────────────┘                                           │
│  │        │                                                         │
│  │        ▼                                                         │
│  │   Returns: Agent 27's location findings                          │
│  │                                                                  │
│  ├── context.data_access.graph_query(Cypher)                        │
│  │        │                                                         │
│  │        ▼                                                         │
│  │   ┌──────────────────┐                                           │
│  │   │     Neo4j        │                                           │
│  │   │                  │                                           │
│  │   │ (Rahul)-[:KNOWS] │                                           │
│  │   │   →(Suspect)     │                                           │
│  │   │ (Suspect)-[:     │                                           │
│  │   │  CONTACTED]      │                                           │
│  │   │   →(Victim)      │                                           │
│  │   └──────────────────┘                                           │
│  │        │                                                         │
│  │        ▼                                                         │
│  │   Returns: Entity relationship subgraph                          │
│  │                                                                  │
│  ├── Returns enriched finding:                                      │
│  │   {                                                              │
│  │     "title": "Call spike + WhatsApp threats + location stalking",│
│  │     "confidence": 0.88,                                          │
│  │     "cross_references": ["F-WA-001", "F-LOC-003"]               │
│  │   }                                                              │
│  │                                                                  │
│  └── Storage layer saves to all databases                           │
│                                                                     │
└─────────────────────────────────────────────────────────────────────┘
```

---

## Database Responsibility Matrix

```
┌─────────────────┬───────────────────────────────────────────────────────┐
│    Database     │                    What Agents Write                   │
├─────────────────┼───────────────────────────────────────────────────────┤
│                 │                                                       │
│  PostgreSQL     │  • Investigation metadata (status, dates, hashes)     │
│                 │  • Agent task state (running/completed/failed)        │
│                 │  • Cross-reference links between findings             │
│                 │  • Audit trail (who did what when)                    │
│                 │  • Report generation metadata                         │
│                 │                                                       │
├─────────────────┼───────────────────────────────────────────────────────┤
│                 │                                                       │
│  MongoDB        │  • Agent findings (per-agent collection)              │
│                 │  • Finding data (flexible schema per agent)           │
│                 │  • Evidence metadata (file hashes, paths)             │
│                 │  • Entity extraction results                          │
│                 │  • Timeline events                                    │
│                 │  • Anomaly detection results                          │
│                 │                                                       │
├─────────────────┼───────────────────────────────────────────────────────┤
│                 │                                                       │
│  Neo4j          │  • Entity nodes (Person, Phone, Location, etc.)       │
│                 │  • Relationship edges (KNOWS, CONTACTED, etc.)        │
│                 │  • CASE/UCO ontology alignment                        │
│                 │  • Cross-agent entity correlations                    │
│                 │  • Investigation timeline graph                       │
│                 │                                                       │
├─────────────────┼───────────────────────────────────────────────────────┤
│                 │                                                       │
│  Qdrant         │  • Embedding vectors (2048-dim) per finding           │
│                 │  • Payload (agent_id, finding_id, text preview)       │
│                 │  • Entity embeddings for semantic search              │
│                 │  • Image/audio description embeddings                 │
│                 │                                                       │
├─────────────────┼───────────────────────────────────────────────────────┤
│                 │                                                       │
│  Redis          │  • Agent state locks (TTL-based)                      │
│                 │  • Pipeline progress events (pub/sub)                 │
│                 │  • Findings cache (60s TTL)                           │
│                 │  • WebSocket broadcast queue                          │
│                 │  • Partial results from running agents                │
│                 │                                                       │
├─────────────────┼───────────────────────────────────────────────────────┤
│                 │                                                       │
│  MinIO          │  • Raw evidence files (read-only for agents)          │
│                 │  • Media files (images, audio, video)                 │
│                 │  • Extracted APK binaries                             │
│                 │  • Generated reports (PDF, HTML)                      │
│                 │                                                       │
└─────────────────┴───────────────────────────────────────────────────────┘
```

---

## API Endpoints

```
┌─────────────────────────────────────────────────────────────────────┐
│                      REST API (FastAPI)                              │
├─────────────────────────────────────────────────────────────────────┤
│                                                                     │
│  INVESTIGATIONS                                                     │
│  ├── GET    /api/investigations                    List all         │
│  ├── POST   /api/investigations                    Create new       │
│  ├── GET    /api/investigations/{id}               Get detail       │
│  ├── PATCH  /api/investigations/{id}               Update           │
│  └── DELETE /api/investigations/{id}               Delete           │
│                                                                     │
│  EVIDENCE                                                           │
│  ├── POST   /api/evidence/upload                   Upload .zip      │
│  ├── GET    /api/evidence/{id}/manifest            Get manifest     │
│  ├── GET    /api/evidence/{id}/files               List files       │
│  └── GET    /api/evidence/{id}/files/{path}        Download file    │
│                                                                     │
│  AGENTS                                                             │
│  ├── GET    /api/agents                            List all agents  │
│  ├── GET    /api/agents/{id}/status                Get status       │
│  ├── POST   /api/agents/{id}/rerun                 Rerun agent      │
│  ├── POST   /api/agents/spawn                      Spawn instance   │
│  └── GET    /api/agents/{id}/findings              Get findings     │
│                                                                     │
│  FINDINGS                                                           │
│  ├── GET    /api/findings                          List findings    │
│  ├── GET    /api/findings/{id}                     Get finding      │
│  ├── GET    /api/findings/search?q=                Semantic search  │
│  ├── GET    /api/findings/filter?agent_id=&type=   Filter           │
│  └── GET    /api/findings/cross-ref/{id}           Get cross-refs   │
│                                                                     │
│  REPORTS                                                            │
│  ├── GET    /api/reports                           List reports     │
│  ├── POST   /api/reports/generate                  Generate report  │
│  ├── GET    /api/reports/{id}                      Get report       │
│  └── GET    /api/reports/{id}/download             Download PDF     │
│                                                                     │
│  SEARCH                                                             │
│  └── POST   /api/search                            Global search    │
│                                                                     │
│  GRAPH                                                              │
│  ├── GET    /api/graph/{investigation_id}/entities Get entities     │
│  ├── GET    /api/graph/{investigation_id}/edges    Get edges        │
│  └── POST   /api/graph/{investigation_id}/query    Cypher query     │
│                                                                     │
│  WEBSOCKET                                                          │
│  └── WS     /ws/{investigation_id}                 Real-time events │
│                                                                     │
└─────────────────────────────────────────────────────────────────────┘
```

---

## WebSocket Message Types

```
┌─────────────────────────────────────────────────────────────────────┐
│                   WEBSOCKET EVENTS                                   │
├─────────────────────────────────────────────────────────────────────┤
│                                                                     │
│  SERVER → CLIENT (push)                                             │
│  ├── pipeline.started          Pipeline execution began             │
│  ├── pipeline.progress        Step completion percentage            │
│  ├── pipeline.completed       All steps finished                    │
│  ├── pipeline.failed          Error in pipeline                     │
│  ├── agent.started            Agent began execution                 │
│  ├── agent.progress           Agent progress update                 │
│  ├── agent.completed          Agent finished successfully           │
│  ├── agent.failed             Agent execution error                 │
│  ├── finding.new              New finding saved                     │
│  ├── finding.updated          Finding updated                       │
│  ├── spawn.requested          Dynamic spawn requested               │
│  ├── spawn.completed          Dynamic spawn finished                │
│  ├── risk.scored              Risk assessment available             │
│  └── report.generated         Report ready for download             │
│                                                                     │
│  CLIENT → SERVER (subscribe)                                        │
│  ├── subscribe.investigation  Join investigation room               │
│  ├── unsubscribe.investigation Leave investigation room             │
│  ├── request.status           Get current pipeline status           │
│  └── request.findings         Get latest findings                   │
│                                                                     │
└─────────────────────────────────────────────────────────────────────┘
```

---

## Technology Stack Summary

```
┌─────────────────────────────────────────────────────────────────────┐
│                      TECHNOLOGY STACK                                │
├─────────────────────────────────────────────────────────────────────┤
│                                                                     │
│  ┌─────────────────┐  ┌─────────────────┐  ┌─────────────────┐    │
│  │    Frontend      │  │     Backend     │  │   Databases     │    │
│  │                  │  │                 │  │                 │    │
│  │  Next.js 15     │  │  FastAPI        │  │  PostgreSQL 17  │    │
│  │  React 19       │  │  Python 3.12    │  │  MongoDB 7      │    │
│  │  TypeScript     │  │  LangGraph      │  │  Neo4j 5        │    │
│  │  Tailwind CSS   │  │  Celery         │  │  Qdrant 1.9     │    │
│  │  D3.js          │  │  NVIDIA NIM SDK │  │  Redis 7        │    │
│  │  React Flow     │  │  Pydantic       │  │  MinIO          │    │
│  │                  │  │                 │  │                 │    │
│  └─────────────────┘  └─────────────────┘  └─────────────────┘    │
│                                                                     │
│  ┌─────────────────┐  ┌─────────────────┐  ┌─────────────────┐    │
│  │   AI Models     │  │   Infrastructure│  │   Monitoring    │    │
│  │   (NVIDIA NIM)  │  │                 │  │                 │    │
│  │                  │  │  Docker Compose │  │  Prometheus     │    │
│  │  nemotron-ultra │  │  Nginx          │  │  Grafana        │    │
│  │  nemotron-3     │  │  Traefik        │  │  Sentry         │    │
│  │  nemotron-nano  │  │  Let's Encrypt  │  │  Structured     │    │
│  │  llama-4        │  │                 │  │   Logging       │    │
│  │  nemotron-embed │  │                 │  │                 │    │
│  │  whisper-v3     │  │                 │  │                 │    │
│  │  parakeet       │  │                 │  │                 │    │
│  └─────────────────┘  └─────────────────┘  └─────────────────┘    │
│                                                                     │
└─────────────────────────────────────────────────────────────────────┘
```
