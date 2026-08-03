# ACPIA AI Platform — Complete Codebase Documentation

> **127 source files** | **79 Python files** | **40 prompt files** | **6 databases** | **45 agents**

---

## Table of Contents

1. [Project Overview](#project-overview)
2. [Directory Structure](#directory-structure)
3. [Root Files](#root-files)
4. [Core Application (`app/`)](#core-application)
5. [API Layer (`app/api/`)](#api-layer)
6. [Core Engine (`app/core/`)](#core-engine)
7. [NIM Integration (`app/nim/`)](#nim-integration)
8. [Storage Layer (`app/storage/`)](#storage-layer)
9. [Data Models (`app/models/`)](#data-models)
10. [Agent System (`app/agents/`)](#agent-system)
11. [Agent Categories](#agent-categories)
12. [Prompt Files (`prompts/`)](#prompt-files)
13. [Frontend (`frontend/`)](#frontend)
14. [Configuration & Deployment](#configuration--deployment)
15. [Data Flow](#data-flow)
16. [How It All Works](#how-it-all-works)

---

## Project Overview

ACPIA (Agentic Child Protection Investigation Assistant) is an AI-powered platform built for HAC'KP 2026. It analyzes evidence from seized Android devices using a pipeline of 45 specialized AI agents powered by NVIDIA NIM API models.

**Core Concept:** Upload evidence → 45 agents analyze in parallel → Get comprehensive findings with risk assessment and entity graph.

---

## Directory Structure

```
ai-platform/
│
├── .env                          # Environment variables (secrets)
├── .env.example                  # Template for .env
├── Dockerfile                    # Docker container definition
├── docker-compose.yml            # Multi-container orchestration
├── requirements.txt              # Python dependencies
├── run.py                        # Local development server
│
├── app/                          # Main Python application
│   ├── __init__.py
│   ├── config.py                 # Settings from environment
│   ├── main.py                   # FastAPI entry point
│   │
│   ├── api/                      # HTTP/WebSocket endpoints
│   │   ├── __init__.py
│   │   ├── router.py             # REST API routes
│   │   └── websocket.py          # Real-time event streaming
│   │
│   ├── core/                     # Pipeline orchestration
│   │   ├── __init__.py
│   │   └── orchestrator.py       # 7-step pipeline executor
│   │
│   ├── nim/                      # NVIDIA NIM integration
│   │   ├── __init__.py
│   │   ├── client.py             # API client (chat, vision, audio, embed)
│   │   ├── models.py             # Model registry (14 models, 6 tiers)
│   │   └── prompts.py            # Prompt loader + Chief Agent injection
│   │
│   ├── storage/                  # Database connections
│   │   ├── __init__.py
│   │   ├── manager.py            # Connection manager for all 6 DBs
│   │   ├── postgresql.py         # Investigations, tasks, audit
│   │   ├── mongodb.py            # Agent findings (per-agent collections)
│   │   ├── neo4j_client.py       # Entity relationship graph
│   │   ├── qdrant_client.py      # Vector embeddings for search
│   │   ├── redis_client.py       # State, caching, pub/sub
│   │   ├── minio_client.py       # Evidence file storage (S3)
│   │   └── data_access.py        # Cross-agent data reading layer
│   │
│   ├── models/                   # Pydantic schemas
│   │   ├── __init__.py
│   │   └── schemas.py            # Data validation models
│   │
│   ├── agents/                   # 45 AI agents
│   │   ├── __init__.py           # Imports all agents for registration
│   │   ├── base.py               # BaseAgent + SimpleAnalysisAgent
│   │   ├── registry.py           # Agent registration decorator
│   │   ├── decision.py           # Agent 1 (Chief)
│   │   │
│   │   ├── control/              # Agents 2-6
│   │   ├── foundational/         # Agents 7-14
│   │   ├── communication/        # Agents 13, 15-28, 44
│   │   ├── entity/               # Agents 29-31
│   │   ├── pattern/              # Agents 32-34
│   │   ├── reporting/            # Agents 35-37
│   │   ├── security/             # Agents 38-43
│   │   └── external/             # Agent 45
│   │
│   └── utils/
│       └── __init__.py
│
├── prompts/                      # 40 agent system prompts (.md)
│   ├── 01_decision.md
│   ├── foundational/             # 7 prompt files
│   ├── communication/            # 16 prompt files
│   ├── entity/                   # 3 prompt files
│   ├── pattern/                  # 3 prompt files
│   ├── reporting/                # 3 prompt files
│   ├── security/                 # 6 prompt files
│   └── external/                 # 1 prompt file
│
├── frontend/
│   └── index.html                # Dashboard UI (445 lines)
│
├── scripts/                      # (empty)
└── infra/                        # (empty)
```

---

## Root Files

### `.env` / `.env.example`
**Purpose:** Environment variables for all configuration.

```bash
# NVIDIA NIM API (required)
NIM_API_KEY=nvapi-your-key-here

# Per-tier keys (optional, falls back to NIM_API_KEY)
NIM_API_KEY_REASONING=
NIM_API_KEY_FAST=
NIM_API_KEY_MULTIMODAL=
NIM_API_KEY_EMBEDDING=
NIM_API_KEY_AUDIO=
NIM_API_KEY_SPECIALIZED=

# Databases
POSTGRES_HOST=localhost
POSTGRES_PASSWORD=
NEO4J_PASSWORD=
MINIO_ACCESS_KEY=
MINIO_SECRET_KEY=

# Security
API_KEY=                    # Leave empty for dev mode
CORS_ORIGINS=http://localhost:8000

# Pipeline
MAX_CONCURRENT_AGENTS=8
AGENT_TIMEOUT_SECONDS=300
```

### `requirements.txt`
**Purpose:** Python dependencies.

```
fastapi>=0.115.0           # Web framework
uvicorn[standard]>=0.30.0  # ASGI server
python-multipart>=0.0.9    # File uploads
python-dotenv>=1.0.0       # .env loading
asyncpg>=0.31.0            # PostgreSQL async driver
motor>=3.5.0               # MongoDB async driver
neo4j>=5.23.0              # Neo4j driver
qdrant-client>=1.9.0       # Qdrant vector DB
redis[hiredis]>=5.0.0      # Redis async driver
minio>=7.2.0               # MinIO S3 client
httpx>=0.27.0              # HTTP client for NIM API
pydantic>=2.13.0           # Data validation
```

### `run.py`
**Purpose:** Local development server entry point.

**What it does:**
1. Loads `.env` file via `python-dotenv`
2. Validates `NIM_API_KEY` is set
3. Shows configured API keys (masked)
4. Shows database connection info
5. Starts `uvicorn` on port 8000 with hot reload

**How to use:**
```bash
cd ai-platform
python run.py
```

### `Dockerfile`
**Purpose:** Docker container definition.

```dockerfile
FROM python:3.12-slim
WORKDIR /app
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt
COPY . .
EXPOSE 8000
CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000", "--reload"]
```

**What it does:**
- Uses Python 3.12 slim image
- Installs dependencies
- Copies application code
- Runs uvicorn on port 8000

### `docker-compose.yml`
**Purpose:** Multi-container orchestration for all 6 databases.

**Services:**
| Service | Image | Port | Purpose |
|---------|-------|------|---------|
| postgres | postgres:16 | 5432 | Investigations, tasks |
| mongo | mongo:7 | 27017 | Agent findings |
| neo4j | neo4j:5 | 7474, 7687 | Entity graph |
| qdrant | qdrant/qdrant | 6333 | Vector search |
| redis | redis:7-alpine | 6379 | State, pub/sub |
| minio | minio/minio | 9000, 9001 | File storage |

---

## Core Application

### `app/__init__.py`
**Purpose:** Empty package marker.

### `app/config.py`
**Purpose:** Load all settings from environment variables.

**What it does:**
1. Defines `Settings` dataclass with all config fields
2. Loads values from environment via `get_settings()`
3. Provides computed properties:
   - `postgres_url` — Full PostgreSQL connection string
   - `mongo_url` — Full MongoDB connection string
   - `redis_url` — Full Redis connection string
   - `cors_origins_list` — Parsed CORS origins list
   - `max_upload_size_bytes` — Upload limit in bytes
4. Validates required credentials in production mode

**Key classes:**
```python
@dataclass
class Settings:
    APP_NAME: str = "ACPIA — AI Platform"
    POSTGRES_PASSWORD: str = ""      # No hardcoded defaults
    NEO4J_PASSWORD: str = ""
    MINIO_ACCESS_KEY: str = ""
    NIM_API_KEY: str = ""
    API_KEY: str = ""                # Empty = no auth (dev mode)
    MAX_CONCURRENT_AGENTS: int = 8
    # ... 30+ fields
```

### `app/main.py`
**Purpose:** FastAPI application entry point.

**What it does:**
1. Creates FastAPI app with lifespan management
2. Adds CORS middleware (restricted origins)
3. Adds API key authentication middleware
4. Includes REST API router (`/api`)
5. Includes WebSocket router
6. Serves static frontend files
7. Provides `/health` endpoint

**Startup sequence:**
```python
@asynccontextmanager
async def lifespan(app: FastAPI):
    # 1. Connect all 6 databases
    storage = StorageManager(settings)
    await storage.connect()
    
    # 2. Create orchestrator
    orchestrator = Orchestrator(storage, settings)
    
    yield
    
    # 3. Close connections
    await orchestrator.close()
    await storage.disconnect()
```

**Middleware:**
```python
# Auth middleware — skip for health, frontend, WebSocket
@app.middleware("http")
async def auth_middleware(request, call_next):
    if request.url.path in ("/health", "/") or request.url.path.startswith("/ws"):
        return await call_next(request)
    if not settings.API_KEY:  # Dev mode
        return await call_next(request)
    if request.headers.get("X-API-Key") != settings.API_KEY:
        return JSONResponse(status_code=401, ...)
```

---

## API Layer

### `app/api/__init__.py`
**Purpose:** Empty package marker.

### `app/api/router.py`
**Purpose:** All REST API endpoints.

**Endpoints:**

| Method | Path | Function | Description |
|--------|------|----------|-------------|
| `GET` | `/api/investigations` | `list_investigations` | List all investigations |
| `POST` | `/api/investigations` | `create_investigation` | Create new investigation |
| `GET` | `/api/investigations/{inv_id}` | `get_investigation` | Get investigation details |
| `POST` | `/api/investigations/{inv_id}/run` | `run_pipeline` | Start analysis pipeline |
| `POST` | `/api/evidence/upload` | `upload_evidence` | Upload evidence ZIP |
| `GET` | `/api/evidence/{inv_id}/files` | `list_evidence_files` | List evidence files |
| `GET` | `/api/agents` | `list_agents` | List all 45 agents |
| `GET` | `/api/agents/{agent_id}/status` | `get_agent_status` | Get agent state |
| `GET` | `/api/findings/{inv_id}` | `get_findings` | Get findings |
| `GET` | `/api/findings/{inv_id}/{finding_id}` | `get_finding` | Get single finding |
| `POST` | `/api/findings/{inv_id}/search` | `search_findings` | Semantic search |
| `GET` | `/api/graph/{inv_id}` | `get_graph` | Get entity graph |
| `GET` | `/api/pipeline/{inv_id}/progress` | `get_pipeline_progress` | Pipeline status |
| `GET` | `/api/pipeline/{inv_id}/tasks` | `get_pipeline_tasks` | Agent tasks |

**Input validation:**
```python
# Investigation ID: INV-{12 hex chars}
inv_id: str = Path(pattern=r"^INV-[A-F0-9]{12}$")

# Agent ID: 1-45
agent_id: int = Path(ge=1, le=45)

# File upload: 100MB limit
MAX_UPLOAD_SIZE_MB = 100
```

### `app/api/websocket.py`
**Purpose:** Real-time event streaming via WebSocket.

**What it does:**
1. Manages WebSocket connections per investigation
2. Listens to Redis pub/sub for pipeline events
3. Broadcasts events to connected clients

**Connection flow:**
```python
@websocket_router.websocket("/ws/{investigation_id}")
async def websocket_endpoint(websocket, investigation_id, request):
    await manager.connect(websocket, investigation_id)
    
    # Reuse existing Redis client
    redis = request.app.state.storage.redis.client
    
    # Listen to Redis events
    pubsub = redis.pubsub()
    await pubsub.subscribe("pipeline:events")
    
    async for message in pubsub.listen():
        data = json.loads(message["data"])
        if data.get("investigation_id") == investigation_id:
            await manager.broadcast(investigation_id, data)
```

**Events received:**
- `pipeline.started` — Pipeline started
- `pipeline.progress` — Step completed
- `pipeline.completed` — Pipeline finished
- `agent.started` — Agent started
- `agent.completed` — Agent finished
- `agent.failed` — Agent error

---

## Core Engine

### `app/core/__init__.py`
**Purpose:** Empty package marker.

### `app/core/orchestrator.py`
**Purpose:** Runs the 7-step pipeline with 45 agents.

**What it does:**
1. Manages pipeline execution for each investigation
2. Coordinates parallel/sequential agent execution
3. Handles timeouts and failures
4. Publishes events to Redis
5. Stores findings in MongoDB
6. Manages distributed locks per investigation

**Key class:**
```python
class Orchestrator:
    def __init__(self, storage, settings):
        self.storage = storage
        self.settings = settings
        self.nim = NIMClient(settings)
        self.running_pipelines = {}
        self._locks = {}  # Per-investigation locks
    
    async def run_pipeline(self, investigation_id):
        # 1. Acquire lock
        # 2. Run 7 steps
        # 3. Publish events
        # 4. Store findings
        # 5. Release lock
```

**Pipeline steps:**
```python
PIPELINE_STEPS = {
    1: {"name": "Hash Verification", "agents": [11]},
    2: {"name": "Foundational Analysis", "agents": [7,8,9,10,12,14,18,19,20,21,24,25,26,27,38,39,40,42,43]},
    3: {"name": "Communication & Audio", "agents": [13,15,16,17,22,23,28,44]},
    4: {"name": "Entity Pipeline", "agents": [29,30,31]},
    5: {"name": "Pattern Detection", "agents": [32,33,34]},
    6: {"name": "Risk & Report", "agents": [35,36,37]},
    7: {"name": "External Requests", "agents": [45]},
}
```

**Concurrency control:**
```python
semaphore = asyncio.Semaphore(MAX_CONCURRENT_AGENTS)  # 8

async def _run_parallel(self, agent_ids):
    async def limited(coro):
        async with semaphore:
            return await coro
    
    results = await asyncio.gather(
        *[limited(self._run_single_agent(a)) for a in agent_ids],
        return_exceptions=True,
    )
```

**Single agent execution:**
```python
async def _run_single_agent(self, investigation_id, agent_id, previous_findings):
    # 1. Get agent class from registry
    agent_class = AGENT_REGISTRY[agent_id]
    agent = agent_class(nim_client=self.nim)
    
    # 2. Create task in PostgreSQL
    task_id = f"TASK-{investigation_id}-{agent_id}-{uuid}"
    await self.storage.postgres.create_task(...)
    
    # 3. Generate Chief Agent instructions
    extra_instructions = generate_chief_instructions(
        agent_id, investigation_context, previous_findings
    )
    
    # 4. Create data access layer
    data_access = DataAccessLayer(storage, investigation_id, nim)
    
    # 5. Run agent with timeout
    finding = await asyncio.wait_for(
        agent.run(context),
        timeout=self.settings.AGENT_TIMEOUT_SECONDS,
    )
    
    # 6. Save finding to MongoDB
    await self.storage.mongo.save_finding(investigation_id, finding)
    
    # 7. Publish completion event
    await self.storage.redis.publish_event("pipeline:events", {...})
```

---

## NIM Integration

### `app/nim/__init__.py`
**Purpose:** Empty package marker.

### `app/nim/models.py`
**Purpose:** Central model registry for all NVIDIA NIM models.

**What it does:**
1. Defines `NIMModel` dataclass with model config
2. Defines 6 model tiers (reasoning, fast, multimodal, embedding, audio, specialized)
3. Maps each agent to its model
4. Provides helper functions for model lookup
5. Tracks cost estimation per model

**Model registry:**
```python
MODELS = {
    # Tier 1: Reasoning (expensive)
    "ultra": NIMModel(
        model_id="nvidia/llama-3.1-nemotron-ultra-253b-v1",
        endpoint=NIPEndpoint.CHAT,
        tier=ModelTier.TIER_1_REASONING,
        api_key_env="NIM_API_KEY_REASONING",
        max_tokens=4096,
        temperature=0.3,
    ),
    "super": NIMModel(
        model_id="nvidia/nemotron-3-super-120b-a12b",
        ...
    ),
    
    # Tier 2: Fast (most agents)
    "nano": NIMModel(...),
    "nano_tiny": NIMModel(...),
    
    # Tier 3: Multimodal (vision)
    "maverick": NIMModel(...),
    "vision": NIMModel(...),
    
    # Tier 4: Embeddings
    "embed": NIMModel(...),
    "rerank": NIMModel(...),
    
    # Tier 5: Audio
    "whisper": NIMModel(...),
    "parakeet": NIMModel(...),
    "diarize": NIMModel(...),
    
    # Tier 6: Specialized
    "ocr": NIMModel(...),
    "content_safety": NIMModel(...),
}
```

**Agent-to-model mapping:**
```python
AGENT_MODELS = {
    1: "ultra",      # Decision Agent → Most capable
    2: "super",      # Investigation Planner → Strong reasoning
    3: "nano_tiny",  # Agent Routing → Simple classification
    4: "embed",      # Evidence Context → Embeddings
    5: None,         # Investigation State → No LLM
    6: "super",      # Verification → Strong reasoning
    7: "nano",       # Device Profile → Fast
    19: "maverick",  # Image Forensics → Vision
    22: "whisper",   # Audio Transcription → Speech
    23: "diarize",   # Speaker Analysis → Diarization
    20: "ocr",       # OCR → Specialized
    # ... all 45 agents mapped
}
```

**API key resolution:**
```python
def get_api_key_for_model(model, env_vars):
    # 1. Try tier-specific key
    key = env_vars.get(model.api_key_env)
    if key:
        return key
    
    # 2. Fall back to default
    return env_vars.get("NIM_API_KEY", "")
```

### `app/nim/client.py`
**Purpose:** HTTP client for NVIDIA NIM API.

**What it does:**
1. Routes requests to correct NIM endpoint based on model type
2. Manages per-tier API keys
3. Handles chat, vision, embeddings, audio, reranking, classification
4. Provides `chat_with_agent()` for agent-specific calls

**API methods:**
```python
class NIMClient:
    # Chat completions (Tier 1, 2, 3, 6)
    async def chat(model, messages, temperature, max_tokens) -> str
    
    # Agent-specific chat (loads prompt automatically)
    async def chat_with_agent(agent_id, user_message, extra_instructions) -> str
    
    # Vision (Tier 3)
    async def vision(model, messages, image_url, image_base64) -> str
    
    # Embeddings (Tier 4)
    async def embed(texts, model) -> List[List[float]]
    async def embed_single(text, model) -> List[float]
    
    # Reranking (Tier 4)
    async def rerank(query, documents, model, top_n) -> List[Dict]
    
    # Audio (Tier 5)
    async def transcribe(audio_data, filename, language, model) -> str
    async def diarize(audio_data, filename) -> List[Dict]
    
    # Classification (Tier 6)
    async def classify(text, model) -> Dict
    
    # Auto-route by agent ID
    async def call_by_agent(agent_id, user_message, extra_instructions) -> str
```

**Endpoint routing:**
```python
if model_config.endpoint == NIPEndpoint.VISION:
    return await self.vision(...)
elif model_config.endpoint == NIPEndpoint.EMBEDDINGS:
    return await self.embed_single(...)
elif model_config.endpoint == NIPEndpoint.AUDIO_TRANSCRIPTION:
    return "Audio requires audio data, not text"
else:
    return await self.chat(...)
```

### `app/nim/prompts.py`
**Purpose:** Load agent prompts from markdown files.

**What it does:**
1. Maps agent IDs to prompt files
2. Loads prompts from `prompts/` directory
3. Caches prompts with `@lru_cache`
4. Generates dynamic instructions from Chief Agent

**Agent-to-prompt mapping:**
```python
AGENT_PROMPT_FILES = {
    1: "01_decision.md",
    7: "foundational/07_device_profile.md",
    8: "foundational/08_app_intel.md",
    # ... 40 mappings total
}
```

**Prompt loading:**
```python
@lru_cache(maxsize=None)
def load_prompt(agent_id: int) -> str:
    file_path = PROMPTS_DIR / AGENT_PROMPT_FILES[agent_id]
    with open(file_path, "r", encoding="utf-8") as f:
        return f.read()
```

**Chief Agent dynamic injection:**
```python
def generate_chief_instructions(agent_id, investigation_context, previous_findings):
    instructions = []
    
    # Factor 1: Previous threat findings
    high_threats = [f for f in previous_findings if f.get("threat_level") in ("high", "critical")]
    if high_threats:
        instructions.append(f"URGENT: {len(high_threats)} high-level threats detected.")
    
    # Factor 2: Victim age
    if investigation_context.get("victim_age", 18) < 14:
        instructions.append("CRITICAL: Victim is under 14. Heightened scrutiny required.")
    
    # Factor 3: Suspect count
    # Factor 4: Language context
    # Factor 5: Evidence types
    # Factor 6: Agent-specific guidance
    
    return "\n".join(instructions)
```

---

## Storage Layer

### `app/storage/__init__.py`
**Purpose:** Empty package marker.

### `app/storage/manager.py`
**Purpose:** Initialize and manage all 6 database connections.

**What it does:**
1. Creates storage instances for each database
2. Manages connection lifecycle (connect/disconnect)
3. Provides unified access via `StorageManager` instance

```python
class StorageManager:
    def __init__(self, settings):
        self.postgres: PostgresStorage
        self.mongo: MongoStorage
        self.neo4j: Neo4jStorage
        self.qdrant: QdrantStorage
        self.redis: RedisStorage
        self.minio: MinioStorage
    
    async def connect(self):
        # Connect all 6 databases
    
    async def disconnect(self):
        # Close all connections
```

### `app/storage/postgresql.py`
**Purpose:** Investigations, tasks, audit trail.

**Tables:**
- `investigations` — Case metadata
- `agent_tasks` — Agent execution tracking
- `cross_references` — Finding relationships
- `audit_log` — Action audit trail

**Key methods:**
```python
class PostgresStorage:
    async def create_investigation(data) -> Dict
    async def get_investigation(inv_id) -> Optional[Dict]
    async def list_investigations(limit) -> List[Dict]
    async def update_investigation(inv_id, data)
    async def create_task(data) -> Dict
    async def update_task(task_id, state, finding_id, error)
    async def get_tasks(inv_id) -> List[Dict]
```

**Security:** Column whitelist prevents SQL injection:
```python
ALLOWED_UPDATE_COLUMNS = {"title", "description", "status", ...}
```

### `app/storage/mongodb.py`
**Purpose:** Agent findings storage (per-agent collections).

**Structure:**
```
investigation_{INV_ID}/
├── device_profile      (Agent 7)
├── app_intel           (Agent 8)
├── sms_intel           (Agent 12)
├── ... (40+ collections)
└── findings_index      (cross-agent index)
```

**Key methods:**
```python
class MongoStorage:
    async def save_finding(investigation_id, finding) -> Dict
    async def get_findings(investigation_id, agent_id, finding_type, limit) -> List[Dict]
    async def get_finding(investigation_id, finding_id) -> Optional[Dict]
    async def get_partial_findings(investigation_id, agent_id) -> List[Dict]
```

### `app/storage/neo4j_client.py`
**Purpose:** Entity relationship graph (CASE/UCO ontology).

**Node types:**
- Person, Phone, Email, Location, Device, Account, Message, Call, Organization

**Key methods:**
```python
class Neo4jStorage:
    async def create_entity(entity) -> Dict
    async def create_relationship(rel) -> Dict
    async def get_entity_graph(investigation_id, depth) -> Dict
    async def query_cypher(query, params) -> List[Dict]
```

**Security:** Label whitelist prevents Cypher injection:
```python
ALLOWED_LABELS = {"Person", "Phone", "Email", "Location", "Device", ...}
```

### `app/storage/qdrant_client.py`
**Purpose:** Vector embeddings for semantic search.

**Collection:** `agent_findings` (2048-dim vectors)

**Key methods:**
```python
class QdrantStorage:
    async def upsert_finding(finding_id, vector, payload)
    async def search(query_vector, investigation_id, agent_ids, limit) -> List[Dict]
```

### `app/storage/redis_client.py`
**Purpose:** State management, caching, pub/sub.

**Key patterns:**
```
agent:{inv_id}:{agent_id}:state    → "running" | "completed" | "failed"
pipeline:{inv_id}:progress         → {"step": 2, "status": "running"}
lock:{investigation_id}            → "1" (distributed lock)
partial:{inv_id}:{agent_id}        → JSON (intermediate results)
```

**Key methods:**
```python
class RedisStorage:
    async def set_agent_state(investigation_id, agent_id, state)
    async def get_agent_state(investigation_id, agent_id) -> Optional[str]
    async def publish_event(channel, event)
    async def subscribe(*channels) -> PubSub
    async def acquire_lock(investigation_id) -> bool
    async def release_lock(investigation_id)
```

### `app/storage/minio_client.py`
**Purpose:** Evidence file storage (S3-compatible).

**Structure:**
```
acpia-evidence/
└── INV-A1B2C3D4E5F6/
    ├── evidence.zip
    ├── manifest.json
    └── ... (extracted files)
```

**Key methods:**
```python
class MinioStorage:
    async def upload_file(investigation_id, file_path, data)
    async def download_file(investigation_id, file_path) -> Optional[bytes]
    async def list_files(investigation_id) -> List[Dict]
    async def delete_file(investigation_id, file_path)
    async def get_presigned_url(investigation_id, file_path) -> Optional[str]
```

**Async:** All sync MinIO calls wrapped with `asyncio.to_thread()`.

### `app/storage/data_access.py`
**Purpose:** Cross-agent data reading layer.

**What it does:**
Provides read-only access to all agent findings for cross-agent correlation.

```python
class DataAccessLayer:
    async def get_findings(agent_id, finding_type, limit) -> List[Dict]
    async def get_all_findings(limit) -> List[Dict]
    async def graph_query(query, params) -> List[Dict]
    async def get_entity_graph(depth) -> Dict
    async def semantic_search(query_text, agent_ids, limit) -> List[Dict]
    async def cross_reference(finding_ids) -> List[Dict]
```

---

## Data Models

### `app/models/__init__.py`
**Purpose:** Empty package marker.

### `app/models/schemas.py`
**Purpose:** Pydantic data validation models.

**Key models:**
```python
# Investigation
class InvestigationCreate(BaseModel):
    title: str
    description: str = ""
    victim_age: Optional[int] = None
    primary_language: str = "english"
    suspect_count: int = 0

# Finding
class AgentFinding(BaseModel):
    finding_id: str          # F-{agent_id}-{uuid}
    agent_id: int
    agent_name: str
    investigation_id: str
    finding_type: str
    title: str
    confidence: float
    data: Dict[str, Any]
    evidence_ids: List[str]
    source_paths: List[str]
    limitations: str
    model_version: str
    created_at: str

# Graph
class EntityNode(BaseModel):
    id: str
    label: str
    properties: Dict[str, Any]

class EntityEdge(BaseModel):
    source: str
    target: str
    type: str
    properties: Dict[str, Any]
```

---

## Agent System

### `app/agents/__init__.py`
**Purpose:** Import all agents to trigger registration.

**What it does:**
- Imports all 45 agent classes
- Each import triggers `@register_agent` decorator
- Populates `AGENT_REGISTRY` dict

```python
from app.agents.decision import DecisionAgent
from app.agents.control.investigation_planner import InvestigationPlannerAgent
from app.agents.foundational.device_profile import DeviceProfileAgent
# ... 42 more imports
```

### `app/agents/base.py`
**Purpose:** Base classes for all agents.

**Key classes:**

```python
class AgentContext:
    """Context passed to every agent run."""
    investigation_id: str
    evidence_path: str
    nim_client: NIMClient
    data_access: DataAccessLayer
    previous_findings: List[Dict]
    extra_prompt: str  # Chief Agent injection
    
    def get_file(path: str) -> Optional[str]
    def set_file(path: str, content: Any)

class BaseAgent(ABC):
    """Abstract base class for all agents."""
    agent_id: int
    agent_name: str
    model: str
    description: str
    
    @abstractmethod
    async def run(context: AgentContext) -> AgentFinding
    
    async def call_nim(user_message, context) -> str
    def create_finding(finding_type, title, confidence, data, ...) -> AgentFinding

class SimpleAnalysisAgent(BaseAgent):
    """Template for common agent pattern: load → prompt → NIM → parse."""
    source_files: Dict[str, str]  # name → path
    finding_type: str
    instructions: str
    
    def _load_files(context) -> Dict[str, str]
    def _build_user_prompt(data) -> str
    async def run(context) -> AgentFinding
```

**MAX_INPUT_CHARS = 4000** — Consistent truncation limit.

### `app/agents/registry.py`
**Purpose:** Agent registration system.

```python
AGENT_REGISTRY: dict[int, type[BaseAgent]] = {}

def register_agent(agent_class):
    """Decorator to register an agent."""
    AGENT_REGISTRY[agent_class.agent_id] = agent_class
    return agent_class

def get_all_agents() -> dict[int, dict]:
    """Get info about all registered agents."""
```

### `app/agents/decision.py`
**Purpose:** Agent 1 — Chief Investigation Agent.

**What it does:**
- Orchestrates all specialist agents
- Synthesizes findings into summary
- Runs standalone analysis (not in pipeline)

**Model:** `ultra` (most capable reasoning)

---

## Agent Categories

### Control Agents (2-6)

| File | Agent | Purpose |
|------|-------|---------|
| `control/investigation_planner.py` | Agent 2 | Task decomposition, priority planning |
| `control/agent_routing.py` | Agent 3 | Route evidence to appropriate agents |
| `control/evidence_context.py` | Agent 4 | RAG-based evidence context retrieval |
| `control/investigation_state.py` | Agent 5 | Deterministic state tracking (no LLM) |
| `control/verification.py` | Agent 6 | Cross-validate findings |

### Foundational Agents (7-14)

| File | Agent | Purpose |
|------|-------|---------|
| `foundational/device_profile.py` | Agent 7 | Device metadata analysis |
| `foundational/app_intel.py` | Agent 8 | Installed app analysis |
| `foundational/file_system.py` | Agent 9 | File system forensics |
| `foundational/metadata_forensics.py` | Agent 10 | File metadata extraction |
| `foundational/hash_integrity.py` | Agent 11 | Evidence integrity verification (Step 1 gate) |
| `foundational/sms_intel.py` | Agent 12 | SMS message analysis |
| `foundational/contacts_intel.py` | Agent 14 | Contact list analysis |

### Communication Agents (13, 15-18, 25-28, 44)

| File | Agent | Purpose |
|------|-------|---------|
| `communication/call_intel.py` | Agent 13 | Call log analysis |
| `communication/messaging_apps.py` | Agent 15 | WhatsApp, Telegram analysis |
| `communication/conversation.py` | Agent 16 | Conversation thread analysis |
| `communication/language.py` | Agent 17 | Malayalam/Hindi/English detection |
| `communication/email_intel.py` | Agent 18 | Email content analysis |
| `communication/browser.py` | Agent 25 | Browser history analysis |
| `communication/search_intent.py` | Agent 26 | Search query analysis |
| `communication/location_intel.py` | Agent 27 | Location data analysis |
| `communication/activity_patterns.py` | Agent 28 | User activity timeline |
| `communication/voice_assistant.py` | Agent 44 | Voice assistant data analysis |

### Content Analysis Agents (19-24)

| File | Agent | Model | Purpose |
|------|-------|-------|---------|
| `communication/image_forensics.py` | Agent 19 | maverick | Image content analysis |
| `communication/ocr.py` | Agent 20 | ocr | Text extraction from images |
| `communication/video_intel.py` | Agent 21 | maverick | Video content analysis |
| `communication/audio_transcription.py` | Agent 22 | whisper | Speech-to-text |
| `communication/speaker_analysis.py` | Agent 23 | diarize | Speaker identification |
| `communication/synthetic_detector.py` | Agent 24 | maverick | AI-generated content detection |

### Entity Pipeline Agents (29-31)

| File | Agent | Purpose |
|------|-------|---------|
| `entity/entity_extraction.py` | Agent 29 | Extract entities from findings |
| `entity/entity_resolution.py` | Agent 30 | Deduplicate/link entities |
| `entity/relationship_graph.py` | Agent 31 | Build entity relationships |

### Pattern Detection Agents (32-34)

| File | Agent | Purpose |
|------|-------|---------|
| `pattern/cross_correlation.py` | Agent 32 | Cross-agent finding correlation |
| `pattern/timeline.py` | Agent 33 | Event timeline construction |
| `pattern/anomaly_detection.py` | Agent 34 | Unusual pattern detection |

### Reporting Agents (35-37)

| File | Agent | Purpose |
|------|-------|---------|
| `reporting/risk_assessment.py` | Agent 35 | Calculate risk score |
| `reporting/investigation_gaps.py` | Agent 36 | Identify missing evidence |
| `reporting/report_generator.py` | Agent 37 | Generate investigation report |

### Security Agents (38-43)

| File | Agent | Purpose |
|------|-------|---------|
| `security/security_analysis.py` | Agent 38 | Security threat detection |
| `security/network_forensics.py` | Agent 39 | Network traffic analysis |
| `security/system_logs.py` | Agent 40 | App behavior intelligence |
| `security/financial_forensics.py` | Agent 41 | Financial transaction analysis |
| `security/deleted_evidence.py` | Agent 42 | Recover deleted data |
| `security/apk_analysis.py` | Agent 43 | APK binary analysis |

### External Agents (45)

| File | Agent | Purpose |
|------|-------|---------|
| `external/data_requests.py` | Agent 45 | Draft external requests (human approval required) |

---

## Prompt Files

### `prompts/01_decision.md`
**Purpose:** System prompt for Agent 1 (Chief).

**Content:** Instructions for orchestrating specialist agents, synthesizing findings, and providing investigation summary.

### `prompts/foundational/`
**Purpose:** Prompts for Agents 7-14.

**Files:**
- `07_device_profile.md` — Device metadata analysis instructions
- `08_app_intel.md` — Installed app analysis instructions
- `09_file_system.md` — File system forensics instructions
- `10_metadata_forensics.md` — File metadata extraction instructions
- `11_hash_integrity.md` — Evidence integrity verification instructions
- `12_sms_intel.md` — SMS message analysis instructions
- `14_contacts_intel.md` — Contact list analysis instructions

### `prompts/communication/`
**Purpose:** Prompts for Agents 13, 15-28, 44.

**16 files** covering call analysis, messaging apps, conversations, language detection, email, image forensics, OCR, video, audio transcription, speaker analysis, synthetic detection, browser, search, location, activity patterns, and voice assistant.

### `prompts/entity/`
**Purpose:** Prompts for Agents 29-31.

**Files:**
- `29_entity_extraction.md` — Entity extraction instructions
- `30_entity_resolution.md` — Entity deduplication instructions
- `31_relationship_graph.md` — Relationship graph construction instructions

### `prompts/pattern/`
**Purpose:** Prompts for Agents 32-34.

**Files:**
- `32_cross_correlation.md` — Cross-agent correlation instructions
- `33_timeline.md` — Timeline construction instructions
- `34_anomaly_detection.md` — Anomaly detection instructions

### `prompts/reporting/`
**Purpose:** Prompts for Agents 35-37.

**Files:**
- `35_risk_assessment.md` — Risk calculation instructions
- `36_investigation_gaps.md` — Gap identification instructions
- `37_report_generator.md` — Report generation instructions

### `prompts/security/`
**Purpose:** Prompts for Agents 38-43.

**Files:**
- `38_security_analysis.md` — Security threat detection instructions
- `39_network_forensics.md` — Network analysis instructions
- `40_system_logs.md` — App behavior analysis instructions
- `41_financial_forensics.md` — Financial analysis instructions
- `42_deleted_evidence.md` — Deleted data recovery instructions
- `43_apk_analysis.md` — APK analysis instructions

### `prompts/external/`
**Purpose:** Prompt for Agent 45.

**Files:**
- `45_data_requests.md` — External data request drafting instructions

---

## Frontend

### `frontend/index.html`
**Purpose:** Single-page dashboard UI (445 lines).

**What it does:**
1. Displays pipeline progress (7 steps)
2. Shows agent status grid (45 agents)
3. Lists findings in table format
4. Shows entity relationship graph
5. Displays investigation timeline
6. Provides evidence upload interface
7. Real-time updates via WebSocket

**Sections:**
- **Dashboard** — Stats, pipeline progress, activity feed
- **Upload Evidence** — File upload + manual creation
- **Agents** — 45-agent status grid
- **Findings** — Findings table with filters
- **Graph** — Entity relationship canvas
- **Timeline** — Investigation timeline

**WebSocket integration:**
```javascript
ws = new WebSocket(`ws://${location.host}/ws/${invId}`);
ws.onmessage = (event) => {
    const msg = JSON.parse(event.data);
    handleWSMessage(msg);  // Update UI in real-time
};
```

---

## Configuration & Deployment

### Environment Variables
See `app/config.py` for all 30+ configuration options.

### Docker Deployment
```bash
# Start all databases
docker-compose up -d

# Start application
python run.py
```

### Manual Deployment
```bash
# Install dependencies
pip install -r requirements.txt

# Configure environment
cp .env.example .env
# Edit .env with your NIM_API_KEY

# Start databases (or use Docker)
# PostgreSQL, MongoDB, Neo4j, Qdrant, Redis, MinIO

# Start server
python run.py
```

---

## Data Flow

```
1. Evidence Upload
   User → Frontend → POST /api/evidence/upload → MinIO + PostgreSQL

2. Pipeline Start
   User → POST /api/investigations/{id}/run → Orchestrator

3. Step Execution
   Orchestrator → Agent.run() → NIM API → Finding

4. Finding Storage
   Finding → MongoDB + Qdrant (embeddings) + Neo4j (entities)

5. Event Publishing
   Orchestrator → Redis pub/sub → WebSocket → Frontend

6. Report Generation
   Agent 35-37 → Risk score + gaps + report → MongoDB
```

---

## How It All Works

### Startup
1. `run.py` loads `.env` and starts `uvicorn`
2. `main.py` lifespan connects all 6 databases
3. `main.py` creates `Orchestrator` instance
4. Frontend served from `frontend/index.html`

### Investigation Flow
1. User uploads evidence ZIP via frontend
2. `POST /api/evidence/upload` stores in MinIO
3. `POST /api/investigations/{id}/run` starts pipeline
4. `Orchestrator.run_pipeline()` executes 7 steps
5. Each step runs agents (parallel or sequential)
6. Each agent calls NIM API with its prompt
7. Findings stored in MongoDB + Qdrant
8. Events published to Redis → WebSocket → Frontend
9. Frontend updates in real-time

### Agent Execution
1. `Orchestrator` looks up agent in `AGENT_REGISTRY`
2. Creates `AgentContext` with evidence, NIM client, data access
3. Generates Chief Agent dynamic instructions
4. Calls `agent.run(context)` with timeout
5. Agent loads files from evidence package
6. Agent builds prompt with file data
7. Agent calls NIM API via `self.call_nim()`
8. Agent parses response and creates `AgentFinding`
9. Finding saved to MongoDB and embeddings to Qdrant

---

*Total: 127 source files | 79 Python | 40 prompts | 1 HTML | 5 config*
*Last updated: 2026-07-30*
