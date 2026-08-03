# ACPIA — Frontend Master Document

**HAC'KP 2026 — Agentic Child Protection Investigation Assistant**

---

## 1. Problem Statement & Our Approach

### 1.1 The Problem
Child protection investigations require rapid examination of massive digital evidence volumes from Android devices:
- **10,000+ files**, 4,000+ messages, 2,000+ images per device
- **Source fragmentation**: SMS, WhatsApp, Telegram, Email, Browser, GPS, Financial apps — all siloed
- **Manual correlation** of timestamps, locations, entities
- **No audit trail** — findings lack evidence provenance; court inadmissible
- **Tool gap**: Existing forensics tools (Cellebrite, Magnet) extract but don't *analyze*

### 1.2 Our Solution: Two-Product System
```
┌─────────────────────────────────────────────────────────────────┐
│                        PRODUCTS                                  │
├──────────────────────────────┬──────────────────────────────────┤
│   PRODUCT 1: ANDROID         │   PRODUCT 2: AI AGENT PLATFORM   │
│   INGESTOR                   │                                  │
│   Extracts data from         │   Analyzes evidence package      │
│   Android devices            │   through 45 specialized agents  │
│                              │   orchestrated by Decision Agent │
│   Output:                    │   Input:                         │
│   ├── evidence.zip           │   ├── evidence.zip               │
│   └── manifest.json          │   └── manifest.json              │
└──────────────────────────────┴──────────────────────────────────┘
```

### 1.3 Evidence Package Structure (Frontend Input)
```
evidence.zip
├── manifest.json              # Device metadata + file inventory + checksums
├── device/                    # Device system information
├── communication/             # SMS, MMS, calls, contacts
├── browser/                   # History, bookmarks, downloads
├── location/                  # GPS, WiFi, cell tower data
├── wifi/                      # Saved networks, scan results
├── bluetooth/                 # Paired devices
├── accounts/                  # Synced accounts (Google, WhatsApp, etc.)
├── calendar/                  # Calendar events
├── files/                     # All media and documents
│   ├── dcim/                  # Camera photos/videos
│   ├── downloads/             # Downloaded files
│   ├── documents/             # Document files
│   └── app_media/             # WhatsApp, Telegram, Signal media
├── databases/                 # All extracted SQLite databases
├── logs/                      # System and app logs
├── notifications/             # Notification history
├── clipboard/                 # Clipboard content
└── checksums.json             # SHA-256 for every collected file
```

---

## 2. 45-Agent Architecture — Frontend Relevance

### 2.1 Communication Rule: HUB-AND-SPOKE ONLY
```
Frontend (React)
       │
       ▼
Decision Agent (Agent 1) ← ONLY frontend-facing endpoint
       │
       ├── Agent 19 (Image Forensics)
       ├── Agent 21 (Audio Transcription)
       ├── Agent 31 (Relationship Graph)
       ├── Agent 32 (Cross Correlation)
       └── Agent 33 (Timeline)
              │
              ▼
       Decision Agent (Synthesis)
              │
              ▼
       Verification Agent (Agent 6)
              │
              ▼
       Frontend
```

**FORBIDDEN**: Frontend → Specialist Agent direct calls  
**REQUIRED**: All requests route through `/api/investigations/{id}/run` (Decision Agent)

### 2.2 Agent Layers (8 Layers, 45 Agents)

| Layer | Agents | Frontend Visibility |
|-------|--------|---------------------|
| **A: Control** | 1-6 | Decision Agent (1) orchestrates all; Verification (6) gates output |
| **B: Device & Forensics** | 7-11 | Device profile, apps, files, metadata, hashes |
| **C: Communication** | 12-18 | SMS, calls, contacts, messaging apps, conversations, language, email |
| **D: Multimedia** | 19-24 | Images, OCR, video, audio transcription, speaker analysis, synthetic detection |
| **E: Browser & Activity** | 25-28 | Browser history, search intent, location, activity patterns |
| **F: Investigation** | 29-37 | Entities, relationships, cross-correlation, timeline, anomalies, risk, fusion, report |
| **G: Security & Network** | 38-40 | Security posture, network forensics, app behavior |
| **H: Financial & External** | 41-45 | Financial forensics, deleted data, APK analysis, voice assistant, external requests |

---

## 3. 7-Step Pipeline — Frontend Progress Tracking

| Step | Agents | Time | Frontend Display |
|------|--------|------|------------------|
| **1. Hash Verification** | Agent 11 | ~8s | Pipeline progress bar step 1 |
| **2. Foundational** | 19 agents (3 parallel tracks) | ~67s | Steps 2a/2b/2c parallel |
| **3. Communication & Audio** | 8 agents (3 tracks) | ~89s | Steps 3a/3b/3c parallel |
| **4. Entity Pipeline** | 29→30→31 (sequential) | ~112s | Sequential chain |
| **5. Pattern Detection** | 32, 33, 34 (parallel) | ~56s | Parallel |
| **6. Risk & Report** | 35, 36, 37 (parallel) | ~89s | Parallel |
| **7. External Requests** | Agent 45 | ~12s | Final step |

**Total: ~6.5 minutes** — Frontend shows real-time progress per step/agent via WebSocket.

### 3.1 Pipeline Step Details for UI

**Step 1: Hash Verification** (Sequential)
- Agent 11: Hash & Evidence Integrity

**Step 2: Foundational Analysis** (3 Parallel Tracks)
- **Track A** (Device & App): Agents 7, 8, 9, 10, 12, 14
- **Track B** (Content): Agents 18, 19, 20, 21, 24, 25, 26, 27
- **Track C** (Security & Banking): Agents 38, 39, 40, 42, 43

**Step 3: Communication & Audio** (3 Parallel Tracks)
- **Track A** (Messaging): Agents 13, 15, 16, 17
- **Track B** (Audio): Agents 22, 23, 44
- **Track C** (Activity): Agent 28

**Step 4: Entity Pipeline** (Sequential Chain)
- Agent 29 → Agent 30 → Agent 31

**Step 5: Pattern Detection** (Parallel)
- Agents 32, 33, 34

**Step 6: Risk & Report** (Parallel)
- Agents 35, 36, 37

**Step 7: External Requests**
- Agent 45 (Drafts only — never sends without human approval)

---

## 4. API-Driven Architecture — Complete Wiring Guide

### 4.1 Base Configuration
```typescript
// lib/api.ts
export const API_CONFIG = {
  baseUrl: import.meta.env.VITE_API_URL || 'http://localhost:8000',
  wsUrl: import.meta.env.VITE_WS_URL || 'ws://localhost:8000',
  apiKey: import.meta.env.VITE_API_KEY || '', // X-API-Key header
} as const;
```

### 4.2 REST Endpoints — Complete Map

#### **Investigations**
| Method | Endpoint | Purpose | Response |
|--------|----------|---------|----------|
| `GET` | `/api/investigations` | List all investigations | `{ investigations: Investigation[] }` |
| `POST` | `/api/investigations` | Create new investigation | `InvestigationResponse` |
| `GET` | `/api/investigations/{id}` | Get investigation detail | `Investigation` |
| `POST` | `/api/investigations/{id}/run` | Start 7-step pipeline | `{ status: "started", investigation_id }` |

#### **Evidence**
| Method | Endpoint | Purpose |
|--------|----------|---------|
| `POST` | `/api/evidence/upload` | Upload `evidence.zip` (multipart) → returns `investigation_id` |
| `GET` | `/api/evidence/{id}/manifest` | Get `manifest.json` |
| `GET` | `/api/evidence/{id}/files` | List evidence files |
| `GET` | `/api/evidence/{id}/files/{path}` | Download specific file |

#### **Agents**
| Method | Endpoint | Purpose |
|--------|----------|---------|
| `GET` | `/api/agents` | List all 45 agents with metadata |
| `GET` | `/api/agents/{id}/status?inv_id=` | Get agent state for investigation |
| `POST` | `/api/agents/{id}/rerun` | Rerun specific agent |
| `POST` | `/api/agents/spawn` | Dynamic agent spawn (Decision Agent triggered) |

#### **Findings**
| Method | Endpoint | Purpose |
|--------|----------|---------|
| `GET` | `/api/findings/{inv_id}` | List findings (filterable by agent_id, type) |
| `GET` | `/api/findings/{inv_id}/{finding_id}` | Get single finding with evidence refs |
| `POST` | `/api/findings/{inv_id}/search` | Semantic search (query → embedding → Qdrant) |

#### **Graph (Neo4j)**
| Method | Endpoint | Purpose |
|--------|----------|---------|
| `GET` | `/api/graph/{inv_id}` | Full entity graph (nodes + edges) |
| `GET` | `/api/graph/{inv_id}/entities` | Entity nodes only |
| `GET` | `/api/graph/{inv_id}/edges` | Relationship edges only |
| `POST` | `/api/graph/{inv_id}/query` | Custom Cypher query |

#### **Pipeline Monitoring**
| Method | Endpoint | Purpose |
|--------|----------|---------|
| `GET` | `/api/pipeline/{inv_id}/progress` | Current step, %, status |
| `GET` | `/api/pipeline/{inv_id}/tasks` | All agent tasks with state |

#### **Reports**
| Method | Endpoint | Purpose |
|--------|----------|---------|
| `GET` | `/api/reports` | List generated reports |
| `POST` | `/api/reports/generate` | Trigger report generation (Agent 37) |
| `GET` | `/api/reports/{id}` | Get report content |
| `GET` | `/api/reports/{id}/download` | Download PDF/HTML |

---

### 4.3 WebSocket — Real-Time Event Stream

```typescript
// Connection
const ws = new WebSocket(`${WS_URL}/ws/${investigationId}`);

// Subscribe to investigation room
ws.onopen = () => {
  ws.send(JSON.stringify({ type: 'subscribe.investigation', investigation_id }));
};

// Server → Client Events
type WSEvent =
  | { type: 'pipeline.started'; investigation_id: string }
  | { type: 'pipeline.progress'; step: number; step_name: string; progress: number }
  | { type: 'pipeline.completed'; total_findings: number }
  | { type: 'pipeline.failed'; error: string }
  | { type: 'agent.started'; agent_id: number; agent_name: string }
  | { type: 'agent.progress'; agent_id: number; progress: number }
  | { type: 'agent.completed'; agent_id: number; agent_name: string; finding_id: string }
  | { type: 'agent.failed'; agent_id: number; error: string }
  | { type: 'finding.new'; finding: Finding }
  | { type: 'risk.scored'; score: number; level: RiskLevel }
  | { type: 'report.generated'; report_id: string }
  | { type: 'spawn.requested'; agent_id: number; task: string }
  | { type: 'spawn.completed'; agent_id: number; finding_id: string };
```

---

## 5. Frontend Requirements — 10 Core Views

### 5.1 Investigation Dashboard (Main View)
```
┌─────────────────────────────────────────────────────────────────┐
│  ACPIA — Investigation Dashboard                                │
├─────────────────────────────────────────────────────────────────┤
│  Header: [Logo] ACPIA - Child Protection Investigation Assistant │
│         [Connection Status: 🟢 Live] [Investigation Selector]    │
├─────────────────┬───────────────────────────────────────────────┤
│  Sidebar        │  Main Content                                  │
│  ─────────      │  ───────────                                   │
│  📊 Dashboard   │  ┌─────────────────────────────────────────┐  │
│  📤 Upload      │  │ Pipeline Progress (7 steps)              │  │
│  🤖 Agents      │  │ [1███] [2██████] [3███] [4░░] [5░░] ...   │  │
│  📋 Findings    │  └─────────────────────────────────────────┘  │
│  🔗 Entity Graph│  ┌─────────────────────────────────────────┐  │
│  📅 Timeline    │  │ Agent Status Grid (45 cards)            │  │
│                 │  │ [Agent 7: ✓] [Agent 8: 🔄] [Agent 9: ⏳]  │  │
│  ────────────   │  └─────────────────────────────────────────┘  │
│  Investigations │  ┌─────────────────────────────────────────┐  │
│  ────────────   │  │ Activity Feed (WebSocket)                │  │
│  INV-A1B2...    │  │ [14:32] Agent 19 completed (23 findings)│  │
│  INV-C3D4...    │  │ [14:31] Agent 32 running...             │  │
│                 │  └─────────────────────────────────────────┘  │
└─────────────────┴───────────────────────────────────────────────┘
```

### 5.2 Pipeline Progress Component
- **7-step visual progress bar** with sub-step tracking
- **Parallel track visualization** for Steps 2, 3, 5, 6
- **Agent cards** with real-time status: `pending` → `running` → `completed`/`failed`
- **Time estimates** per step (from implementation plan)

### 5.3 Agent Status Grid (45 Agents)
- **Grouped by Layer** (A-H) with collapsible sections
- **Per-agent**: ID, Name, Status, Progress %, Current Task, Last Finding
- **Color coding**: `pending`(gray) `running`(yellow) `completed`(green) `failed`(red)
- **Click agent** → shows its findings in Findings panel

### 5.4 Findings Explorer
- **Filterable table**: Agent, Type, Confidence, Time, Evidence Refs
- **Cross-reference view**: Click evidence_id → opens Evidence Browser
- **Confidence badges**: 🟢 ≥0.8 🟡 0.5-0.8 🔴 <0.5
- **Finding detail modal**: Full JSON with `evidence_ids`, `source_paths`, `limitations`, `method`

### 5.5 Entity Relationship Graph (Neo4j + React Flow/D3)
- **Force-directed graph** of entities (Person, Phone, Device, Location, etc.)
- **Edge types**: CONTACTED, OWNS, SENT, LOCATED_AT, TRANSACTED_WITH
- **Filters**: By entity type, confidence threshold, time range
- **Click node** → shows all findings referencing this entity
- **Export**: PNG, GraphML for court submission

### 5.6 Timeline View (Agent 33 Output)
- **Horizontal scrollable timeline** with events from ALL sources
- **Event types**: Message, Call, Location, Photo, Browser, Transaction, Audio
- **Color-coded by source**: SMS(blue), WhatsApp(green), GPS(orange), etc.
- **Click event** → shows correlated findings (Agent 32 output)
- **Zoom**: Day → Hour → Minute granularity

### 5.7 Evidence Browser
- **Tree view** mirroring `evidence.zip` structure
- **File preview**: Images (with EXIF overlay), Audio (player), Video, Text, PDF
- **Hash verification**: Click file → shows SHA-256 matches `manifest.json`
- **Download individual files** or full package

### 5.8 Report Builder (Agent 37 + Human Review)
- **Section editor** with evidence citations auto-linked
- **Template**: Executive Summary, Device Summary, Key Entities, Communications, Timeline, Locations, Media, Financial, Risk Assessment, Limitations, Investigator Review
- **Citation format**: `Finding F-219 [E-331, E-414, E-882]`
- **Export**: PDF (court-ready), HTML, Markdown
- **Version control**: Track investigator edits vs AI-generated

### 5.9 Semantic Search (Qdrant-powered)
- **Natural language query**: "Show all mentions of 'meet at mall' after July 15"
- **Results**: Ranked findings with relevance scores
- **Filters**: Agent, date range, confidence, evidence type

### 5.10 External Data Request Tracker (Agent 45)
- **Draft requests table**: Provider (Google, Meta, Jio, SBI), Data types, Status
- **Workflow**: DRAFT → PENDING_APPROVAL → APPROVED → SENT → AWAITING_RESPONSE → RECEIVED
- **Human approval gate**: Review/modify draft before sending
- **Response intake**: Upload provider response → auto-ingests as new evidence

---

## 6. Communication Patterns

### 6.1 Request Flow (User Action → Decision Agent)
```
User clicks "Analyze Financial Transactions"
       │
       ▼
Frontend: POST /api/investigations/{id}/query
       │   { question: "Analyze financial transactions" }
       ▼
Decision Agent: Parses intent → Creates task plan → Routes to Agent 41
       │
       ▼
Agent 41: Runs → Saves findings to MongoDB → Publishes event
       │
       ▼
WebSocket: finding.new → Frontend updates Findings table
```

### 6.2 Real-Time Updates (WebSocket)
```
Agent 19 completes
       │
       ▼
Redis: PUBLISH pipeline:events { type: "agent.completed", agent_id: 19, ... }
       │
       ▼
FastAPI: WebSocket poller catches event → broadcast to investigation room
       │
       ▼
Frontend: handleWSMessage() → updateAgentStatus(19, 'completed') → refresh findings
```

### 6.3 Polling Fallback (if WS fails)
```typescript
// Poll every 2s for pipeline progress
setInterval(async () => {
  const progress = await api.get(`/pipeline/${invId}/progress`);
  updatePipelineUI(progress);
}, 2000);
```

---

## 7. Complexity Analysis

### 7.1 Technical Complexity
| Area | Complexity | Mitigation |
|------|------------|------------|
| **Real-time 45-agent coordination** | High | WebSocket + Redis pub/sub; polling fallback |
| **Multi-database queries** | High | Dedicated API endpoints per DB |
| **Large evidence files** | Medium | MinIO presigned URLs; chunked upload; streaming |
| **Graph visualization (1000+ nodes)** | High | React Flow + WebGL renderer; LOD; virtualization |
| **Timeline with 10,000+ events** | High | Virtualized list; time-based bucketing; progressive load |
| **Semantic search UX** | Medium | Debounced input; loading states; highlighting |
| **Report generation (long-running)** | Medium | Background job + WS completion notification |

### 7.2 Data Scale per Investigation
- **Findings**: 500-5,000+ (45 agents × 10-100 findings)
- **Entities**: 50-500+
- **Timeline events**: 1,000-10,000+
- **Evidence files**: 5,000-50,000+
- **Graph edges**: 500-5,000+

---

## 8. Current Implementation Status

### ✅ Already Built (Backend + Minimal Frontend)

#### **Backend API (FastAPI) — Working**
| Endpoint | Status |
|----------|--------|
| `GET /api/investigations` | ✅ |
| `POST /api/investigations` | ✅ |
| `GET /api/investigations/{id}` | ✅ |
| `POST /api/investigations/{id}/run` | ✅ (async task) |
| `POST /api/evidence/upload` | ✅ (MinIO + PostgreSQL) |
| `GET /api/evidence/{id}/files` | ✅ |
| `GET /api/agents` | ✅ (from registry) |
| `GET /api/agents/{id}/status` | ✅ (Redis) |
| `GET /api/findings/{inv_id}` | ✅ (MongoDB with filters) |
| `POST /api/findings/{inv_id}/search` | ✅ (Qdrant semantic search) |
| `GET /api/graph/{inv_id}` | ✅ (Neo4j) |
| `GET /api/pipeline/{inv_id}/progress` | ✅ (Redis) |
| `GET /api/pipeline/{inv_id}/tasks` | ✅ (PostgreSQL) |
| `WS /ws/{inv_id}` | ✅ (Redis polling → broadcast) |

#### **Frontend (ai-platform/frontend/index.html)**
- Single-file HTML dashboard with vanilla JS
- 7-step pipeline progress bar
- 45-agent status grid (dynamic)
- Findings table with confidence
- Evidence upload (multipart)
- Manual investigation creation
- WebSocket connection with event handling
- Basic navigation (Dashboard, Upload, Agents, Findings, Graph, Timeline)
- Activity feed
- Dark theme (Slate 900/800)

### ❌ Missing / Needs Implementation
| Feature | Priority | Effort |
|---------|----------|--------|
| **Next.js 15 + React 19 + TypeScript migration** | Critical | High |
| **React Flow / D3.js Entity Graph** | Critical | High |
| **Virtualized Timeline (10k+ events)** | Critical | High |
| **Evidence Browser with file previews** | High | Medium |
| **Report Builder with citation linking** | High | High |
| **Semantic Search UI with highlighting** | Medium | Medium |
| **External Request Tracker (Agent 45)** | Medium | Medium |
| **Agent Detail Drill-down Modal** | Medium | Low |
| **Export: PDF Report (court-ready)** | High | Medium |
| **Keyboard shortcuts / Accessibility (WCAG)** | Medium | Medium |
| **Tests: E2E (Playwright), Unit (Vitest)** | High | Medium |

---

## 9. Recommended Frontend Stack

```json
{
  "framework": "Next.js 15 (App Router)",
  "language": "TypeScript 5.5+",
  "styling": "Tailwind CSS 4 + shadcn/ui",
  "state": "Zustand + TanStack Query (React Query)",
  "graph": "React Flow + Dagre (layout) + WebGL renderer",
  "timeline": "Custom virtualized + D3 time-scale",
  "charts": "Recharts (risk scores, activity patterns)",
  "forms": "React Hook Form + Zod",
  "websocket": "Native WS + reconnection logic",
  "testing": "Vitest (unit) + Playwright (E2E)",
  "build": "Turbopack",
  "lint": "ESLint + Prettier + TypeScript strict"
}
```

### 9.1 Project Structure
```
frontend/
├── src/
│   ├── app/
│   │   ├── layout.tsx
│   │   ├── page.tsx
│   │   ├── investigations/
│   │   │   ├── page.tsx
│   │   │   └── [id]/
│   │   │       ├── page.tsx           # Dashboard (main)
│   │   │       ├── timeline/page.tsx
│   │   │       ├── entities/page.tsx
│   │   │       ├── findings/page.tsx
│   │   │       ├── evidence/page.tsx
│   │   │       ├── report/page.tsx
│   │   │       └── graph/page.tsx
│   │   ├── search/page.tsx
│   │   └── upload/page.tsx
│   ├── components/
│   │   ├── layout/                    # Sidebar, Header, Breadcrumb
│   │   ├── dashboard/                 # PipelineProgress, AgentStatusGrid, RiskScoreCard, FindingsSummary, ActivityFeed
│   │   ├── timeline/                  # TimelineView, EventCard
│   │   ├── entities/                  # EntityGraph (React Flow), EntityTable
│   │   ├── findings/                  # FindingsTable, FindingDetail (modal)
│   │   ├── evidence/                  # FileExplorer, ImageViewer, AudioPlayer
│   │   ├── report/                    # ReportBuilder, ReportPreview
│   │   └── shared/                    # ConfidenceBadge, AgentBadge, EvidenceLink
│   ├── hooks/
│   │   ├── useWebSocket.ts
│   │   ├── useInvestigation.ts
│   │   ├── useFindings.ts
│   │   └── usePipeline.ts
│   ├── lib/
│   │   ├── api.ts
│   │   ├── ws.ts
│   │   └── utils.ts
│   └── types/
│       ├── investigation.ts
│       ├── finding.ts
│       ├── agent.ts
│       ├── graph.ts
│       ├── timeline.ts
│       └── websocket.ts
├── public/
│   └── report-templates/
├── package.json
├── tsconfig.json
├── next.config.ts
├── tailwind.config.ts
└── Dockerfile
```

---

## 10. TypeScript Type Definitions

### 10.1 Investigation
```typescript
// types/investigation.ts
export interface Investigation {
  id: string;                    // INV-A1B2C3D4E5F6
  title: string;
  description: string;
  victim_age?: number;
  primary_language: string;
  suspect_count: number;
  status: InvestigationStatus;
  evidence_hash?: string;
  created_at: string;
  updated_at: string;
  completed_at?: string;
}

export type InvestigationStatus = 'created' | 'running' | 'completed' | 'failed';
```

### 10.2 Finding
```typescript
// types/finding.ts
export interface Finding {
  finding_id: string;            // F-19-20260729-A1B2C3D4
  investigation_id: string;
  agent_id: number;
  agent_name: string;
  finding_type: string;
  title: string;
  description: string;
  confidence: number;            // 0.0 - 1.0
  evidence_ids: string[];        // E-331, E-414
  source_paths: string[];        // evidence/files/dcim/IMG_001.jpg
  cross_references: CrossRef[];
  limitations: string[];
  method: string;
  model_version: string;
  created_at: string;
}

export interface CrossRef {
  target_finding_id: string;
  reference_type: 'supports' | 'contradicts' | 'extends' | 'correlates' | 'derives_from' | 'references';
  confidence: number;
  description: string;
}
```

### 10.3 Agent Status
```typescript
// types/agent.ts
export interface AgentStatus {
  agent_id: number;
  agent_name: string;
  state: AgentState;
  progress: number;              // 0-100
  current_task?: string;
  finding_count: number;
  started_at?: string;
  completed_at?: string;
  error?: string;
}

export type AgentState = 'idle' | 'queued' | 'running' | 'completed' | 'failed' | 'retrying' | 'dead' | 'skipped' | 'cancelled';
```

### 10.4 Graph Data
```typescript
// types/graph.ts
export interface GraphData {
  nodes: GraphNode[];
  edges: GraphEdge[];
}

export interface GraphNode {
  id: string;
  label: string;
  type: EntityType;
  properties: Record<string, any>;
  confidence: number;
}

export interface GraphEdge {
  id: string;
  source: string;
  target: string;
  type: RelationshipType;
  properties: Record<string, any>;
  confidence: number;
}

export type EntityType = 'Person' | 'Phone' | 'Email' | 'Username' | 'Device' | 'App' | 'File' | 'URL' | 'Location' | 'Account' | 'Organization' | 'IP' | 'Timestamp' | 'Transaction' | 'NetworkEvent';

export type RelationshipType = 'OWNS' | 'USES' | 'CONTACTED' | 'SENT' | 'CONTAINS' | 'CREATED_AT' | 'HAS_ACCOUNT' | 'BELONGS_TO' | 'TRANSACTED' | 'CONNECTED_TO' | 'COMMUNICATES_WITH';
```

### 10.5 Timeline
```typescript
// types/timeline.ts
export interface TimelineEvent {
  id: string;
  timestamp: string;
  event_type: TimelineEventType;
  source: string;
  title: string;
  description: string;
  entities: string[];
  evidence_ids: string[];
  confidence: number;
  location?: { lat: number; lng: number; name?: string };
}

export type TimelineEventType = 'message' | 'call' | 'location' | 'photo' | 'video' | 'browser' | 'transaction' | 'audio' | 'app_usage' | 'system' | 'network';
```

### 10.6 WebSocket Messages
```typescript
// types/websocket.ts
export type WSMessage =
  | { type: 'pipeline.started'; investigation_id: string }
  | { type: 'pipeline.progress'; step: number; step_name: string; progress: number }
  | { type: 'pipeline.completed'; total_findings: number }
  | { type: 'pipeline.failed'; error: string }
  | { type: 'agent.started'; agent_id: number; agent_name: string }
  | { type: 'agent.progress'; agent_id: number; progress: number }
  | { type: 'agent.completed'; agent_id: number; agent_name: string; finding_id: string }
  | { type: 'agent.failed'; agent_id: number; error: string }
  | { type: 'finding.new'; finding: Finding }
  | { type: 'risk.scored'; score: number; level: RiskLevel }
  | { type: 'report.generated'; report_id: string }
  | { type: 'spawn.requested'; agent_id: number; task: string }
  | { type: 'spawn.completed'; agent_id: number; finding_id: string };

export type RiskLevel = 'none' | 'low' | 'medium' | 'high' | 'critical' | 'emergency';
```

---

## 11. Environment Variables

```bash
# .env.local
NEXT_PUBLIC_API_URL=http://localhost:8000
NEXT_PUBLIC_WS_URL=ws://localhost:8000
NEXT_PUBLIC_API_KEY=your-api-key-here
```

---

## 12. Implementation Roadmap

### Phase 1: Foundation (Week 1-2)
1. **Initialize Next.js 15** with TypeScript, Tailwind, ESLint
2. **Set up API client** (`lib/api.ts`) with full typing
3. **Implement WebSocket hook** (`hooks/useWebSocket.ts`) with reconnection
4. **Create layout components**: Sidebar, Header, Breadcrumb
5. **Build Investigation Dashboard** with pipeline progress + agent grid

### Phase 2: Core Views (Week 3-4)
6. **Findings Table** with filtering, sorting, detail modal
7. **Entity Graph** using React Flow (Neo4j data)
8. **Timeline View** virtualized (D3 time-scale + react-window)
9. **Evidence Browser** tree + file preview components

### Phase 3: Advanced Features (Week 5-6)
10. **Report Builder** with citation linking + PDF export
11. **Semantic Search** UI with result highlighting
12. **External Request Tracker** (Agent 45 workflow)
13. **Agent Drill-down** modals with raw finding JSON

### Phase 4: Polish (Week 7)
14. **Accessibility audit** (WCAG 2.1 AA)
15. **E2E tests** (Playwright) for critical flows
16. **Performance optimization** (bundle analysis, code splitting)
17. **Documentation** (Storybook for components)

---

## 13. Key Integration Points

| Frontend Need | Backend Endpoint | Data Source |
|---------------|------------------|-------------|
| Pipeline progress | `GET /api/pipeline/{id}/progress` | Redis |
| Agent statuses | `GET /api/agents/{id}/status?inv_id=` | Redis |
| Real-time updates | `WS /ws/{id}` | Redis pub/sub |
| Findings list | `GET /api/findings/{inv_id}` | MongoDB |
| Semantic search | `POST /api/findings/{inv_id}/search` | Qdrant |
| Entity graph | `GET /api/graph/{inv_id}` | Neo4j |
| Timeline events | `GET /api/findings/{inv_id}?type=timeline` | MongoDB |
| Evidence files | `GET /api/evidence/{inv_id}/files` | MinIO |
| Report generation | `POST /api/reports/generate` | Agent 37 |

---

## 14. Design Principles for This Project

1. **Evidence-First UX**: Every finding must show its evidence trail
2. **Confidence Transparency**: Never hide uncertainty; show confidence + limitations
3. **Legal Defensibility**: Audit trail on every action; export court-ready
4. **Investigator Control**: AI assists, human decides — never auto-send legal requests
5. **Performance at Scale**: Virtualize everything; lazy load; progressive enhancement
6. **Offline-Resilient**: Cache investigation state; queue actions when offline

---

## 15. References

- **Agent Architecture**: `AGENT_ARCHITECTURE.md` (45 agents, 8 layers)
- **Implementation Plan**: `AI_AGENT_IMPLEMENTATION_PLAN.md` (7-step pipeline)
- **Platform Architecture**: `AI_PLATFORM_ARCHITECTURE.md` (6 databases, data flow)
- **Project Structure**: `PROJECT_STRUCTURE.md` (tech stack, directories)
- **Android Ingestor**: `ANDROID_INGESTOR_DATA_COLLECTION.md` (evidence package spec)

---

*Generated for HAC'KP 2026 — ACPIA Frontend Development*