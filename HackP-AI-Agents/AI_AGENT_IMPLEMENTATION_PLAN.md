# AI Agent Platform — Implementation Plan

## Table of Contents

1. [System Overview](#1-system-overview)
2. [Agent Lifecycle](#2-agent-lifecycle)
3. [Agent Execution Pipeline](#3-agent-execution-pipeline)
4. [Agent Output Storage](#4-agent-output-storage)
5. [Agent Coordination Protocol](#5-agent-coordination-protocol)
6. [Dynamic Agent Spawning](#6-dynamic-agent-spawning)
7. [Cross-Agent Reference System](#7-cross-agent-reference-system)
8. [Agent Data Access Layer](#8-agent-data-access-layer)
9. [Agent Firing & Triggering](#9-agent-firing--triggering)
10. [Data Flow Architecture](#10-data-flow-architecture)
11. [Database Summary](#11-database-summary)
12. [Error Handling & Recovery](#12-error-handling--recovery)
13. [Monitoring & Observability](#13-monitoring--observability)
14. [Frontend Communication Plan](#14-frontend-communication-plan)
15. [Technology Stack](#15-technology-stack)

---

## 1. System Overview

### 1.1 Architecture Pattern

**Hub-and-Spoke** — Decision Agent is the only frontend-facing endpoint. No specialist agent talks to the frontend or to other specialists directly.

```
FRONTEND (React)
      │ WebSocket / REST
      ▼
DECISION AGENT (Agent 0) ← Orchestrator, Router, Synthesizer
      │ Redis Stream
      ▼
AGENT EXECUTION ENGINE (Worker Pool)
      │
      ├── PostgreSQL (Relational: investigations, tasks, cross-references, audit)
      ├── MongoDB (Agent findings: each agent = own collection)
      ├── Neo4j (Graph: entity relationships, social networks)
      ├── Qdrant (Vector: semantic search, embeddings)
      ├── Redis (State: agent status, caching, pub/sub)
      └── MinIO/S3 (Raw evidence: images, videos, APKs)
```

### 1.2 Key Design Principles

| Principle | Implementation |
|-----------|---------------|
| Single Entry Point | Only Decision Agent faces frontend |
| No P2P Agent Communication | All coordination via Decision Agent |
| Deterministic Ordering | Layer-based execution with partial parallelism |
| Reference Integrity | Every finding links back to evidence |
| Idempotent Execution | Agents can retry without side effects |
| Observability | Every step logged with trace IDs |

---

## 2. Agent Lifecycle

### 2.1 States

```
IDLE → QUEUED → RUNNING → COMPLETED
                      ↓
                    FAILED → RETRYING → RUNNING (retry)
                      ↓
                    DEAD (max retries exceeded)
```

| State | Description |
|-------|-------------|
| IDLE | Agent registered, waiting for work |
| QUEUED | Task assigned, waiting for worker |
| RUNNING | Currently executing |
| COMPLETED | Finished successfully |
| FAILED | Execution error |
| RETRYING | Will attempt again |
| DEAD | Max retries exhausted |
| SKIPPED | Upstream dependency failed |
| CANCELLED | Orchestrator cancelled |

---

## 3. Agent Execution Pipeline

### 3.1 Step-by-Step Execution Flow

```
┌─────────────────────────────────────────────────────────────────┐
│  STEP 1: VERIFY EVIDENCE (Must complete first)                  │
│  Time: ~8 seconds                                               │
├─────────────────────────────────────────────────────────────────┤
│                                                                 │
│  Agent 11: Hash & Evidence Integrity                            │
│  ├── Verifies SHA-256 hashes of all evidence files              │
│  ├── Checks for tampering or corruption                         │
│  └── Output: Evidence integrity report                          │
│                                                                 │
│  ❌ If Step 1 fails → STOP (evidence is compromised)            │
│  ✅ If Step 1 passes → Continue to Step 2                       │
└─────────────────────────────────────────────────────────────────┘
                              │
                              ▼
┌─────────────────────────────────────────────────────────────────┐
│  STEP 2: FOUNDATIONAL ANALYSIS (19 agents, all parallel)         │
│  Time: ~67 seconds (longest track)                               │
├─────────────────────────────────────────────────────────────────┤
│                                                                 │
│  TRACK A: Device & App Analysis (6 agents)                      │
│  ├── Agent 7:  Device Profile (model, OS, root status)          │
│  ├── Agent 8:  Application Intel (installed apps, permissions)  │
│  ├── Agent 9:  File System Intel (directory structure)          │
│  ├── Agent 10: Metadata Forensics (EXIF, file metadata)         │
│  ├── Agent 12: SMS/MMS (extract SMS database)                   │
│  └── Agent 14: Contacts (extract contact database)              │
│                                                                 │
│  TRACK B: Content Analysis (8 agents)                           │
│  ├── Agent 18: Email Intel (Gmail, Outlook)                     │
│  ├── Agent 19: Image Forensics (EXIF, deepfake detection)       │
│  ├── Agent 20: OCR (text extraction from images)                │
│  ├── Agent 21: Video Intel (video analysis)                     │
│  ├── Agent 24: Synthetic Media (AI-generated content)           │
│  ├── Agent 25: Browser Activity (history, bookmarks)            │
│  ├── Agent 26: Search Intent (search query analysis)            │
│  └── Agent 27: Location Intel (GPS, WiFi locations)             │
│                                                                 │
│  TRACK C: Network & Security (5 agents)                         │
│  ├── Agent 38: Security Analysis (root, USB, permissions)       │
│  ├── Agent 39: Network Forensics (WiFi, VPN, DNS)               │
│  ├── Agent 40: Financial Forensics (GPay, PhonePe, Paytm)       │
│  ├── Agent 42: Deleted Data Recovery (WAL, journal files)       │
│  └── Agent 43: APK Analysis (app binaries)                      │
│                                                                 │
│  ⚠️  Tracks A, B, C run simultaneously                         │
│  ✅ When ALL tracks complete → Continue to Step 3                │
└─────────────────────────────────────────────────────────────────┘
                              │
                              ▼
┌─────────────────────────────────────────────────────────────────┐
│  STEP 3: COMMUNICATION & AUDIO ANALYSIS (8 agents, parallel)    │
│  Time: ~89 seconds                                              │
├─────────────────────────────────────────────────────────────────┤
│                                                                 │
│  TRACK A: Communication Analysis (4 agents)                     │
│  ├── Agent 13: Call Intel (call logs, duration, frequency)      │
│  ├── Agent 15: Messaging Apps (WhatsApp, Telegram, Signal)      │
│  ├── Agent 16: Conversation Analysis (sentiment, topics)        │
│  └── Agent 17: Language & Translation (Malayalam/Hindi/English) │
│                                                                 │
│  TRACK B: Audio Analysis (3 agents)                             │
│  ├── Agent 22: Audio Transcription (Whisper V3)                 │
│  ├── Agent 23: Speaker Analysis (voice identification)          │
│  └── Agent 44: Voice Assistant Intel (Alexa, Google Assistant)  │
│                                                                 │
│  TRACK C: Activity Patterns (1 agent)                           │
│  └── Agent 28: Activity Patterns (device usage, app usage,      │
│      location patterns, behavioral baselines)                   │
│                                                                 │
│  ⚠️  Tracks A, B, C run simultaneously                         │
│  ⚠️  Track A needs Agent 14 (contacts) from Step 2              │
│  ✅ When ALL tracks complete → Continue to Step 4                │
└─────────────────────────────────────────────────────────────────┘
                              │
                              ▼
┌─────────────────────────────────────────────────────────────────┐
│  STEP 4: ENTITY PIPELINE (3 agents, sequential)                 │
│  Time: ~112 seconds                                             │
├─────────────────────────────────────────────────────────────────┤
│                                                                 │
│  Step 4a: Agent 29 - Entity Extraction                          │
│  ├── Extracts all names, phones, emails, addresses              │
│  ├── Extracts all entities from communication data              │
│  └── Output: Raw entity list                                    │
│                              │                                  │
│                              ▼                                  │
│  Step 4b: Agent 30 - Entity Resolution                          │
│  ├── Deduplicates entities (same person = multiple records)     │
│  ├── Resolves aliases ("Priya" = "Priya S" = "+91-98765xxx")   │
│  └── Output: Canonical entity list                              │
│                              │                                  │
│                              ▼                                  │
│  Step 4c: Agent 31 - Relationship Graph                         │
│  ├── Builds entity-to-entity relationships                      │
│  ├── Calculates relationship strength                           │
│  ├── Stores in Neo4j                                            │
│  └── Output: Entity relationship graph                          │
│                                                                 │
│  ⚠️  MUST be sequential (29 → 30 → 31)                         │
│  ✅ When complete → Continue to Step 5                           │
└─────────────────────────────────────────────────────────────────┘
                              │
                              ▼
┌─────────────────────────────────────────────────────────────────┐
│  STEP 5: PATTERN DETECTION (3 agents, parallel)                 │
│  Time: ~56 seconds                                              │
├─────────────────────────────────────────────────────────────────┤
│                                                                 │
│  ├── Agent 32: Cross-Source Correlation                         │
│  │   ├── Finds connections across all data sources              │
│  │   ├── "WhatsApp message X correlates with call Y"            │
│  │   └── Output: Correlation findings                           │
│  │                                                              │
│  ├── Agent 33: Timeline Reconstruction                          │
│  │   ├── Builds chronological event timeline                    │
│  │   ├── Orders all timestamped events                          │
│  │   └── Output: Event timeline                                 │
│  │                                                              │
│  └── Agent 34: Behavioural Anomaly                              │
│      ├── Detects unusual patterns                               │
│      ├── Compares against baselines                             │
│      └── Output: Anomaly findings                               │
│                                                                 │
│  ⚠️  All 3 run simultaneously                                  │
│  ⚠️  All 3 need data from Steps 2-4                            │
│  ✅ When ALL complete → Continue to Step 6                       │
└─────────────────────────────────────────────────────────────────┘
                              │
                              ▼
┌─────────────────────────────────────────────────────────────────┐
│  STEP 6: RISK ASSESSMENT & REPORTING (3 agents, parallel)       │
│  Time: ~89 seconds                                              │
├─────────────────────────────────────────────────────────────────┤
│                                                                 │
│  ├── Agent 35: Threat & Risk Assessment                         │
│  │   ├── Calculates overall risk score                          │
│  │   ├── Identifies threat factors                              │
│  │   └── Output: Risk assessment with score                     │
│  │                                                              │
│  ├── Agent 36: Investigation Gaps                               │
│  │   ├── Identifies missing data sources                        │
│  │   ├── Recommends external data requests                      │
│  │   └── Output: Gap analysis report                            │
│  │                                                              │
│  └── Agent 37: Report Generation                                │
│      ├── Synthesizes all findings                               │
│      ├── Generates executive summary                            │
│      └── Output: Final investigation report                     │
│                                                                 │
│  ⚠️  All 3 run simultaneously                                  │
│  ⚠️  All 3 need data from Steps 2-5                            │
│  ✅ When ALL complete → Continue to Step 7                       │
└─────────────────────────────────────────────────────────────────┘
                              │
                              ▼
┌─────────────────────────────────────────────────────────────────┐
│  STEP 7: EXTERNAL DATA REQUESTS (1 agent)                       │
│  Time: ~12 seconds                                              │
├─────────────────────────────────────────────────────────────────┤
│                                                                 │
│  Agent 45: External Data Request                                │
│  ├── Drafts formal emails to ISPs, banks, tech companies        │
│  ├── Includes legal templates                                   │
│  ├── NEVER sends without human approval                         │
│  └── Output: Draft requests for investigator review             │
│                                                                 │
│  ⚠️  Needs Agent 36 (gaps) from Step 6                         │
│  ✅ Investigation COMPLETE                                       │
└─────────────────────────────────────────────────────────────────┘
```

### 3.2 Step Summary

| Step | Agents | Parallel? | Time | Dependencies |
|------|--------|-----------|------|--------------|
| 1 | Agent 11 | No | ~8s | None |
| 2 | Agents 7,8,9,10,12,14,18,19,20,21,24,25,26,27,38,39,40,42,43 | Yes (3 tracks) | ~67s | Step 1 |
| 3 | Agents 13,15,16,17,22,23,28,44 | Yes (3 tracks) | ~89s | Step 2 |
| 4 | Agents 29,30,31 | No (sequential) | ~112s | Step 3 |
| 5 | Agents 32,33,34 | Yes | ~56s | Step 4 |
| 6 | Agents 35,36,37 | Yes | ~89s | Step 5 |
| 7 | Agent 45 | No | ~12s | Step 6 |
| **Total** | **45 agents** | | **~6.5 min** | |

### 3.3 Dependency Graph

```
                    ┌─────────────┐
                    │  Agent 11   │
                    │   (Hash)    │
                    └──────┬──────┘
                           │
          ┌────────────────┼────────────────┐
          ▼                ▼                ▼
    ┌───────────┐   ┌───────────┐   ┌───────────┐
    │ Track A   │   │ Track B   │   │ Track C   │
    │ 7,8,9,    │   │ 18,19,20, │   │ 38,39,    │
    │ 10,12,14  │   │ 21,24,25, │   │ 40,42,43  │
    └─────┬─────┘   │ 26,27     │   └─────┬─────┘
          │         └─────┬─────┘         │
          │               │               │
          └───────────────┼───────────────┘
                          │
          ┌───────────────┼───────────────┐
          ▼               ▼               ▼
    ┌───────────┐   ┌───────────┐   ┌───────────┐
    │ Track A   │   │ Track B   │   │ Track C   │
    │ 13,15,    │   │ 22,23,44  │   │    28     │
    │ 16,17     │   └───────────┘   └───────────┘
    └─────┬─────┘
          │
          └─────────────┬───────────┘
                        │
                        ▼
                  ┌───────────┐
                  │  Agent 29 │
                  │ (Extract) │
                  └─────┬─────┘
                        │
                        ▼
                  ┌───────────┐
                  │  Agent 30 │
                  │ (Resolve) │
                  └─────┬─────┘
                        │
                        ▼
                  ┌───────────┐
                  │  Agent 31 │
                  │ (Graph)   │
                  └─────┬─────┘
                        │
          ┌─────────────┼─────────────┐
          ▼             ▼             ▼
    ┌───────────┐ ┌───────────┐ ┌───────────┐
    │  Agent 32 │ │  Agent 33 │ │  Agent 34 │
    │(Correlate)│ │(Timeline) │ │ (Anomaly) │
    └─────┬─────┘ └─────┬─────┘ └─────┬─────┘
          │             │             │
          └─────────────┼─────────────┘
                        │
          ┌─────────────┼─────────────┐
          ▼             ▼             ▼
    ┌───────────┐ ┌───────────┐ ┌───────────┐
    │  Agent 35 │ │  Agent 36 │ │  Agent 37 │
    │  (Risk)   │ │  (Gaps)   │ │ (Report)  │
    └─────┬─────┘ └─────┬─────┘ └─────┬─────┘
          │             │             │
          └─────────────┼─────────────┘
                        │
                        ▼
                  ┌───────────┐
                  │  Agent 45 │
                  │(External) │
                  └───────────┘
```

### 3.4 Data Flow Between Steps

```
STEP 1 (Hash) ─────────────────────────────────────────────────────┐
                                                                    │
STEP 2 (Foundational)                                               │
├── Agent 7: Device info ──────────────────────────────────────────┐│
├── Agent 8: App list ────────────────────────────────────────────┐││
├── Agent 9: Files ──────────────────────────────────────────────┐│││
├── Agent 10: Metadata ────────────────────────────────────────┐││││
├── Agent 12: SMS ──────────────────────────────────────────┐│││││
└── Agent 14: Contacts ───────────────────────────────────┐││││││
                                                            ││││││
STEP 3 (Communication)                                       ││││││
├── Agent 13: Calls ← reads Agent 14 contacts ─────────────┘│││││
├── Agent 15: WhatsApp ← reads Agent 14 contacts ───────────┘││││
├── Agent 16: Conversation ← reads Agents 12,13,15 ──────────┘│││
├── Agent 17: Language & Translation ← reads Agents 12,15 ────┘││
├── Agent 22: Audio Transcription ← reads audio files ─────────┘│
├── Agent 23: Speaker Analysis ← reads Agent 22 ───────────────┘
├── Agent 28: Activity Patterns ← reads Agents 7,8,12,13,14,15 ─┘
└── Agent 44: Voice Assistant ← reads voice data ───────────────┘
                                                                    │
STEP 4 (Entities)                                                   │
├── Agent 29: Extract ← reads Agents 12-18 ───────────────────────┤
├── Agent 30: Resolve ← reads Agent 29 ──────────────────────────┤
└── Agent 31: Graph ← reads Agent 30 ───────────────────────────┤
                                                                    │
STEP 5 (Patterns)                                                   │
├── Agent 32: Correlate ← reads ALL previous agents ──────────────┤
├── Agent 33: Timeline ← reads ALL timestamped data ─────────────┤
└── Agent 34: Anomaly ← reads Agents 28,32,33 ──────────────────┤
                                                                    │
STEP 6 (Risk & Report)                                              │
├── Agent 35: Risk ← reads ALL findings ─────────────────────────┤
├── Agent 36: Gaps ← reads ALL findings ────────────────────────┤
└── Agent 37: Report ← reads ALL findings ──────────────────────┤
                                                                    │
STEP 7 (External)                                                   │
└── Agent 45: External ← reads Agent 36 gaps ───────────────────┘
```

### 3.5 What Each Step Produces

| Step | Output | Used By |
|------|--------|---------|
| Step 1 | Evidence integrity report | All subsequent steps |
| Step 2 | Device, apps, files, metadata, SMS, contacts, email, images, video, browser, location, security, network, financial data | Steps 3-7 |
| Step 3 | Call logs, WhatsApp messages, conversations, translations, audio transcriptions, speaker IDs, voice commands, activity patterns | Steps 4-7 |
| Step 4 | Canonical entity list, entity relationship graph | Steps 5-7 |
| Step 5 | Cross-source correlations, event timeline, behavioral anomalies | Steps 6-7 |
| Step 6 | Risk assessment, gap analysis, final report | Step 7, Frontend |
| Step 7 | Draft external data requests | Investigator approval |

---

## 4. Agent Output Storage

### 4.1 Storage Architecture

| Database | Purpose | What Goes Here |
|----------|---------|----------------|
| **PostgreSQL** | Relational integrity | Investigations, tasks, cross-references, audit logs |
| **MongoDB** | Flexible documents | Agent findings (each agent = own collection) |
| **Neo4j** | Graph relationships | Entity graphs, social networks, communication patterns |
| **Qdrant** | Vector search | Semantic embeddings, similarity matching |
| **Redis** | Real-time state | Agent status, caching, pub/sub, task queues |
| **MinIO/S3** | Raw evidence | Images, videos, audio, APKs, database dumps |

### 4.2 MongoDB Collections

Each agent writes to `agent_{id}_findings` collection. Every finding document includes:

| Field | Type | Description |
|-------|------|-------------|
| `finding_id` | String | Unique ID: `F-{agent_id}-{timestamp}-{random}` |
| `investigation_id` | String | Links to investigation |
| `agent_id` | Int | Which agent produced this |
| `confidence` | Float | 0.0-1.0 confidence score |
| `method` | String | How the finding was produced |
| `model_version` | String | Which model was used |
| `evidence_ids` | Array | Links to evidence files |
| `source_paths` | Array | Original file paths |
| `cross_references` | Array | Links to other findings |
| Agent-specific fields | Varies | Flexible schema per agent type |

### 4.3 PostgreSQL Tables

| Table | Purpose |
|-------|---------|
| `investigations` | Investigation metadata, status, progress |
| `agent_tasks` | Task queue, execution tracking |
| `finding_references` | Cross-references between findings |
| `evidence_files` | Evidence file registry |
| `audit_log` | Immutable audit trail |

### 4.4 Qdrant Collections

| Collection | Vector Size | Purpose |
|------------|-------------|---------|
| `agent_outputs` | 2048 | All agent findings for semantic search |
| `evidence_embeddings` | 2048 | Evidence file embeddings |
| `conversation_embeddings` | 2048 | Conversation/message embeddings |
| `email_embeddings` | 2048 | Email content embeddings |
| `speaker_embeddings` | 256 | Speaker voice prints |

---

## 5. Agent Coordination Protocol

### 5.1 Message Types

| Direction | Message Type | Purpose |
|-----------|-------------|---------|
| Decision → Specialist | `task_assign` | Assign work to agent |
| Decision → Specialist | `task_cancel` | Cancel running task |
| Decision → Specialist | `context_update` | Update context with new findings |
| Specialist → Decision | `progress_update` | Report progress (0-100%) |
| Specialist → Decision | `finding_report` | Report a new finding |
| Specialist → Decision | `task_complete` | Task finished successfully |
| Specialist → Decision | `task_failed` | Task failed |
| Decision → Frontend | `investigation.update` | Progress/status update |
| Decision → Frontend | `finding.notification` | New finding alert |

### 5.2 Context Passing

The Decision Agent builds context for each specialist based on what it needs:

| Agent Type | Needs Context From |
|------------|-------------------|
| Agent 15 (Messaging) | Device, Apps, SMS, Calls, Contacts |
| Agent 16 (Conversation) | SMS, Calls, Contacts, Messaging |
| Agent 28 (Activity) | Device, Apps, SMS, Calls, Contacts, Messaging, Location, Browser |
| Agent 32 (Cross Correlation) | All communication and content agents |
| Agent 33 (Timeline) | All timestamped data sources |
| Agent 35 (Risk) | Anomalies, correlations, security findings |

### 5.3 Finding Cross-Reference Protocol

| Reference Type | Description | Example |
|---------------|-------------|---------|
| `supports` | Finding B confirms Finding A | Call log confirms WhatsApp timestamp |
| `contradicts` | Finding B conflicts with Finding A | Location contradicts call location |
| `extends` | Finding B adds detail to Finding A | Conversation analysis adds sentiment |
| `correlates` | Finding B is related to Finding A | Browser search correlates with location |
| `derives_from` | Finding B was computed from Finding A | Timeline derived from multiple sources |
| `references` | Finding B cites Finding A | Risk assessment references anomalies |

---

## 6. Dynamic Agent Spawning

### 6.1 Concept

The Decision Agent can spawn **new instances** of any agent type without stopping running agents. Like bringing in a second detective of the same specialty to investigate a specific clue.

```
Agent 3 (Photo Examiner) analyzing 200 photos
    → Finds suspicious photo #47
    → Reports to Chief

Chief's response:
    → "Keep examining remaining 193 photos"
    → "I'm spawning Agent 3' for deep analysis of photo #47"

Result:
    → Agent 3 continues: photos #48-200
    → Agent 3' starts: deep forensic analysis of photo #47
    → Both finish independently, Chief combines results
```

### 6.2 Agent ID vs Instance ID

```
Agent Type: 19 (Image Forensics)
├── Instance 1: agent_19_001 → examining 456 photos (original)
├── Instance 2: agent_19_002 → deep analysis of 1 photo (spawned)
└── Instance 3: agent_19_003 → cross-referencing with Agent 24 (spawned)

Each instance has:
- Unique instance_id
- Same capabilities as original
- Different task/input data
- Own findings (separate finding_ids)
- Independent execution timeline
```

### 6.3 When Does the Chief Spawn?

| Trigger | Example | Spawn Action |
|---------|---------|--------------|
| Anomaly detected | Agent finds deepfake | Spawn same agent type for deeper analysis |
| Cross-reference needed | Suspicious financial transaction | Spawn Agent 40 + Agent 34 to cross-analyze |
| Workload balancing | Agent has 1000 items, slow | Spawn copy to split workload |
| User query | "Tell me more about Priya" | Spawn Agent 14 + 15 + 16 for targeted analysis |
| Verification | Agent claims deepfake (94%) | Spawn Agent 24 to verify Agent 19's finding |
| Multiple signals | 3 agents find related anomalies | Spawn Agent 32 to correlate all three |

### 6.4 Spawning Rules

| Agent Tier | Max Concurrent Instances |
|------------|------------------------|
| Tier 1 (GPU-bound: reasoning) | 2 |
| Tier 2 (CPU-bound: fast) | 4 |
| Tier 3 (Memory-bound: multimodal) | 3 |
| Deterministic (no LLM) | 8 |

### 6.5 Spawn Flow

```
Agent finds suspicious finding
         │
         ▼
Decision Agent evaluates:
1. Is this finding significant? (confidence > 0.8, severity > medium)
2. Does it need deeper analysis?
3. Can we spawn? (resource check)
4. What task to assign?
         │
         ▼
Spawn new instance:
- Unique instance_id
- Specific task (not same as original)
- Relevant context from original finding
- Own worker, own execution
         │
         ▼
New instance executes independently
         │
         ▼
Chief aggregates results when both complete
```

### 6.6 Spawn Examples

**Example 1: Verification Spawn**
```
Agent 19: "Found deepfake (94% confidence)"
Chief: "Verify this"
Spawn: Agent 24 (Synthetic Media) with task "Verify deepfake claim"
Result: Agent 24 confirms (91%) → stronger evidence
```

**Example 2: Cross-Analysis Spawn**
```
Agent 40: "Found ₹15,000 transfer to unknown UPI at 3am"
Agent 34: "Anomaly: unusual financial activity"
Chief: "Cross-reference these"
Spawn: Agent 32 (Cross Correlation) with task "Connect financial anomaly with behavioral pattern"
Result: Finds WhatsApp messages discussing money + location at ATM
```

**Example 3: Workload Split**
```
Agent 15: "Processing 5000 WhatsApp messages, ETA: 10 minutes"
Chief: "Split the work"
Spawn: Agent 15' with task "Process messages #2500-5000"
Original Agent 15 continues: messages #1-2500
Result: Both finish in ~5 minutes instead of 10
```

**Example 4: User Query Spawn**
```
User: "What do we know about Priya?"
Chief: "Let me investigate"
Spawn: Agent 14 + Agent 15 + Agent 16
Task: "Extract all data related to entity 'Priya'"
Result: Returns all messages, calls, contacts related to Priya
```

---

## 7. Cross-Agent Reference System

### 7.1 Reference Storage

References are stored in PostgreSQL `finding_references` table:

| Field | Description |
|-------|-------------|
| `source_finding_id` | The finding that references another |
| `target_finding_id` | The finding being referenced |
| `reference_type` | supports, contradicts, extends, correlates, derives_from, references |
| `confidence` | How confident in this reference |
| `description` | Human-readable explanation |

### 7.2 How Agents Use References

1. **Creating references**: When Agent 15 creates a finding, it can cite Agent 12's SMS findings as supporting evidence
2. **Querying references**: Agent 32 can query all findings that reference each other to find patterns
3. **Graph traversal**: Neo4j stores reference relationships for graph queries
4. **Semantic search**: Qdrant finds similar findings based on vector similarity

---

## 8. Agent Data Access Layer

### 8.1 Concept

Every agent has **full read access** to all findings produced by any other agent that has completed (or is currently running). This means:

- Agent 16 (Conversation) can read Agent 15's WhatsApp messages while Agent 15 is still processing
- Agent 32 (Cross Correlation) can query findings from Agents 12, 13, 15, 18, 25, 27 simultaneously
- Agent 34 (Anomaly) can compare current findings against historical baselines from Agent 28
- A spawned Agent 19' can read the original Agent 19's findings plus all other agents' data

### 8.2 How It Works

```
Agent 15 (WhatsApp) is running
    │
    ├── Writes finding to MongoDB: agent_15_messaging
    ├── Writes cross-references to PostgreSQL: finding_references
    ├── Writes graph to Neo4j: Entity→Entity relationships
    ├── Writes embedding to Qdrant: agent_outputs collection
    │
    └── This data is IMMEDIATELY available to all other agents

Agent 16 (Conversation) starts 30 seconds later
    │
    ├── Reads Agent 15's findings from MongoDB
    ├── Reads cross-references from PostgreSQL
    ├── Traverses graph in Neo4j
    ├── Searches similar patterns in Qdrant
    │
    └── Uses this data to enhance its own analysis
```

### 8.3 Data Access Methods

| Method | Database | When to Use | Speed |
|--------|----------|-------------|-------|
| **Direct Find Query** | MongoDB | Get specific agent's findings | Fast (ms) |
| **Cross-Agent Search** | MongoDB | Search across all agents' findings | Medium (ms) |
| **Graph Traversal** | Neo4j | Find entity relationships | Fast (ms) |
| **Semantic Search** | Qdrant | Find similar findings by meaning | Medium (ms) |
| **Reference Lookup** | PostgreSQL | Find cross-references between findings | Fast (ms) |
| **Aggregation Query** | MongoDB | Summarize/aggregate findings | Medium (ms) |
| **Raw Evidence Access** | MinIO/S3 | Access original evidence files | Slow (MB/s) |

### 8.4 What Each Agent Can Access

| Agent | Can Read From | Purpose |
|-------|--------------|---------|
| Agent 7 (Device) | Evidence package | Device info only |
| Agent 8 (Apps) | Evidence package, Agent 7 | App list + device context |
| Agent 12 (SMS) | Evidence package | SMS database |
| Agent 13 (Calls) | Evidence package, Agent 14 | Call logs + contact names |
| Agent 14 (Contacts) | Evidence package | Contact database |
| Agent 15 (Messaging) | Evidence package, Agent 14 | WhatsApp/Telegram + contacts |
| Agent 16 (Conversation) | Agents 12, 13, 14, 15 | All communication data |
| Agent 17 (Location) | Agents 12, 13, 15, 27 | Location + communication |
| Agent 18 (Email) | Evidence package, Agent 14 | Email + contacts |
| Agent 19 (Image) | Evidence package, Agent 27 | Images + location data |
| Agent 20 (OCR) | Evidence package | Image text extraction |
| Agent 21 (Video) | Evidence package, Agent 27 | Video + location |
| Agent 22 (Audio) | Evidence package | Audio files |
| Agent 23 (Speaker) | Agent 22 | Speaker analysis from transcription |
| Agent 24 (Synthetic) | Agent 19 | Verify image findings |
| Agent 25 (Browser) | Evidence package | Browser history |
| Agent 26 (Search) | Agent 25 | Search queries from browser |
| Agent 27 (Location) | Evidence package, Agent 17 | GPS + location correlation |
| Agent 28 (Activity) | Agents 7, 8, 12, 13, 14, 15, 17, 25, 27 | Activity patterns from all sources |
| Agent 29 (Entity Extract) | Agents 12-28 | All communication + content |
| Agent 30 (Entity Resolution) | Agent 29 | Deduplicate/resolve entities |
| Agent 31 (Relationships) | Agent 30 | Build relationship graph |
| Agent 32 (Cross Correlation) | Agents 12-31 | All findings for correlation |
| Agent 33 (Timeline) | Agents 12-31 | All timestamped events |
| Agent 34 (Anomaly) | Agents 28, 32, 33 | Patterns + correlations + timeline |
| Agent 35 (Risk) | Agents 32, 34, 38, 39, 40 | All risk signals |
| Agent 36 (Gaps) | All agents | Identify what's missing |
| Agent 37 (Report) | All agents | Final synthesis |
| Agent 38 (Security) | Agents 7, 8, 39 | Device + apps + network |
| Agent 39 (Network) | Evidence package, Agent 7 | Network + device |
| Agent 40 (Financial) | Evidence package, Agent 14 | Financial + contacts |
| Agent 41 (Contacts) | Agents 14, 15, 18 | Contact enrichment |
| Agent 42 (Deleted) | Evidence package | Recovered data |
| Agent 43 (APK) | Evidence package, Agent 8 | APK analysis + app list |
| Agent 44 (Voice) | Evidence package, Agent 28 | Voice + activity context |
| Agent 45 (External) | Agent 36 | Gap analysis for requests |

### 8.5 Real-Time Data Sharing During Pipeline

```
Timeline example:
─────────────────────────────────────────────────────────

0:00  Agent 11 starts (hash verification)
0:08  Agent 11 completes → findings available
0:08  Stage 2 starts: Agents 7, 8, 9, 10, 12, 14, 18, 19, 20, 21, 24, 25, 26, 27, 38, 39, 40, 42, 43
0:15  Agent 7 completes → device info available to all
0:20  Agent 14 completes → contacts available to all
0:22  Agent 8 completes → app list available to all
0:25  Agent 12 completes → SMS available to all
0:30  Agent 15 starts (needs contacts from Agent 14)
      → Agent 15 reads Agent 14's contacts from MongoDB
      → Agent 15 reads Agent 12's SMS from MongoDB
      → Agent 15 uses this to resolve phone numbers to names
0:45  Agent 16 starts (needs messages from Agent 15)
      → Agent 16 reads Agent 15's WhatsApp messages
      → Agent 16 reads Agent 12's SMS
      → Agent 16 reads Agent 13's calls
      → Agent 16 builds conversation analysis from all three
1:00  Agent 29 starts (needs all communication data)
      → Agent 29 reads Agents 12, 13, 14, 15, 16, 17, 18
      → Extracts entities (names, phones, emails, locations)
1:30  Agent 32 starts (needs all findings)
      → Agent 32 reads ALL completed agent findings
      → Correlates patterns across all sources
```

### 8.6 Data Access Patterns

| Pattern | Description | Example |
|---------|-------------|---------|
| **Sequential Build** | Each agent adds to previous agent's output | Agent 14 → Agent 15 → Agent 16 |
| **Fan-Out** | One agent's output used by many | Agent 14 (contacts) used by 13, 15, 16, 18, 40, 41 |
| **Fan-In** | Many agents' outputs used by one | Agent 32 uses all previous agents |
| **Cross-Reference** | Agents verify each other's findings | Agent 19 (image) ↔ Agent 24 (synthetic) |
| **Enrichment** | One agent adds context to another | Agent 14 adds names to Agent 12's phone numbers |
| **Aggregation** | Multiple findings combined | Agent 33 builds timeline from all timestamped data |

### 8.7 Query Examples

| Agent | Query Type | What It Fetches |
|-------|-----------|-----------------|
| Agent 15 | "Get contacts where phone = X" | Agent 14's findings |
| Agent 16 | "Get all messages from last 7 days" | Agent 12 + Agent 15 findings |
| Agent 28 | "Get all events between timestamp A and B" | Agents 12, 13, 15, 17, 25 findings |
| Agent 29 | "Get all entities mentioned in communication" | Agents 12-18 findings |
| Agent 32 | "Get all findings with confidence > 0.8" | All agents' findings |
| Agent 33 | "Get all timestamped events sorted by time" | All agents with timestamps |
| Agent 34 | "Get baseline activity pattern for comparison" | Agent 28's historical data |
| Agent 35 | "Get all high-severity findings" | All agents' findings filtered |
| Agent 36 | "Get list of agents that produced findings" | PostgreSQL task status |

### 8.8 Data Freshness

| Status | Description | Can Other Agents Read? |
|--------|-------------|----------------------|
| QUEUED | Task assigned, not started | No |
| RUNNING | Agent executing | Yes (partial results) |
| COMPLETED | Agent finished | Yes (full results) |
| FAILED | Agent failed | Yes (partial results if any) |
| SKIPPED | Agent skipped | No |

**Key Point:** Agents can read **partial results** from running agents. If Agent 15 has produced 100 out of 500 findings, Agent 16 can start analyzing those 100 while Agent 15 continues.

### 8.9 Data Access Permissions

| Access Level | Who Has It | What They Can Do |
|-------------|-----------|------------------|
| **Read All** | All agents | Read any finding from any agent |
| **Write Own** | Each agent | Write only to its own collection |
| **Read Evidence** | All agents | Read raw evidence files |
| **Write References** | All agents | Create cross-references to other findings |
| **Read Graph** | All agents | Traverse Neo4j relationships |
| **Write Graph** | Agents 29, 30, 31 | Create entity relationships |
| **Read Vectors** | All agents | Search Qdrant for similar findings |
| **Write Vectors** | All agents | Store embeddings for own findings |

### 8.10 Caching Strategy

| Data Type | Cache Location | TTL | Invalidation |
|-----------|---------------|-----|--------------|
| Agent findings | MongoDB (primary) | Never | Append-only |
| Agent state | Redis | 1 hour | On state change |
| Cross-references | PostgreSQL (primary) | Never | Append-only |
| Entity graph | Neo4j (primary) | Never | On relationship create |
| Vector embeddings | Qdrant (primary) | Never | On finding create |
| LLM responses | Redis | 30 minutes | On expiry |
| Evidence metadata | Redis | 5 minutes | On evidence update |

---

## 9. Agent Firing & Triggering

### 9.1 Trigger Types

| Trigger Type | Source | Example |
|-------------|--------|---------|
| Pipeline Stage | Orchestrator | Stage 2 fires Agents 7-12 after Stage 1 completes |
| Event-Based | Other Agents | Agent 32 fires when Agents 29-31 all complete |
| Data-Driven | Evidence Package | Agent 43 fires when APK files detected |
| User Query | Frontend | Decision Agent fires subset for specific question |
| Retry | Worker | Agent 3 fails, retries as Agent 3 (retry 1/3) |
| External | Agent 45 | Provider response received, triggers analysis |
| Dynamic Spawn | Decision Agent | Suspicious finding triggers deeper analysis |

### 9.2 Queue Mapping

| Agent Tier | Queue | Agents |
|------------|-------|--------|
| Tier 1 (Reasoning) | `queue:tier1` | 16, 30, 35, 36, 37 |
| Tier 2 (Fast) | `queue:tier2` | 7, 8, 13, 14, 25, 26, 27, 28, 29, 34, 38, 39, 40, 41 |
| Tier 3 (Multimodal) | `queue:tier3` | 19, 20, 21, 22, 23, 24 |
| Deterministic | `queue:deterministic` | 9, 10, 11, 12, 15, 17, 31, 32, 33, 42, 43, 44, 45 |

---

## 10. Data Flow Architecture

### 10.1 Evidence Package → Agents

```
evidence.zip
├── manifest.json          → Decision Agent (metadata)
├── hashes.json           → Agent 11 (integrity)
├── device/               → Agent 7, 38 (device, security)
├── sms/                  → Agent 12 (SMS)
├── calls/                → Agent 13 (calls)
├── contacts/             → Agent 14 (contacts)
├── apps/                 → Agent 8, 43 (apps, APKs)
├── media/                → Agent 19, 20, 21 (images, OCR, video)
├── browser/              → Agent 25 (browser)
├── email/                → Agent 18 (email)
├── messaging/            → Agent 15 (WhatsApp, Telegram, Signal)
├── financial/            → Agent 40 (GPay, PhonePe, Paytm)
├── location/             → Agent 27 (location)
├── network/              → Agent 39 (WiFi, VPN, Bluetooth)
├── audio/                → Agent 22, 23 (audio, speaker)
└── databases/            → Agent 42 (deleted data recovery)
```

### 10.2 Agent Output → Storage → Query

```
Agent finds something
    │
    ├──→ MongoDB (store finding document)
    ├──→ PostgreSQL (store cross-references)
    ├──→ Neo4j (store graph relationships)
    ├──→ Qdrant (store vector embedding)
    ├──→ Redis (update agent state)
    │
    └──→ Decision Agent (notify)
              │
              ├──→ Frontend (WebSocket push)
              └──→ Other Agents (context update)
```

### 10.3 Query Flow

```
User asks question
    │
    ▼
Decision Agent parses intent
    │
    ├──→ PostgreSQL (structured queries)
    ├──→ Qdrant (semantic search)
    ├──→ Neo4j (graph traversal)
    │
    ▼
Synthesize results
    │
    ▼
Generate response
    │
    ▼
Return to frontend
```

---

## 11. Database Summary

| Database | Key Tables/Collections | Purpose |
|----------|----------------------|---------|
| **PostgreSQL** | `investigations`, `agent_tasks`, `finding_references`, `evidence_files`, `audit_log` | Relational integrity, ACID transactions |
| **MongoDB** | `agent_{id}_findings` (45 collections) | Agent outputs, flexible schema per agent |
| **Neo4j** | `Entity`, `Device`, `App`, `RELATES_TO` | Graph relationships, social networks |
| **Qdrant** | `agent_outputs`, `evidence_embeddings`, `conversation_embeddings`, `speaker_embeddings` | Vector search, similarity matching |
| **Redis** | `agent:{inv_id}:{agent_id}:state`, `investigation:{inv_id}:*` | Real-time state, caching, pub/sub |

---

## 12. Error Handling & Recovery

### 12.1 Error Categories

| Category | Description | Handling |
|----------|-------------|----------|
| Transient | Network timeout, rate limit | Auto-retry with backoff |
| Permanent | Invalid input, model error | Mark as failed, skip |
| Dependency | Upstream agent failed | Skip or use partial data |
| Resource | OOM, GPU exhausted | Queue for later, scale up |
| Data | Missing file, corrupt data | Log warning, continue |

### 12.2 Retry Policy

| Agent Tier | Max Retries | Backoff Base | Backoff Max |
|------------|-------------|--------------|-------------|
| Tier 1 (Reasoning) | 3 | 5 seconds | 5 minutes |
| Tier 2 (Fast) | 3 | 2 seconds | 2 minutes |
| Deterministic | 2 | 1 second | 30 seconds |

### 12.3 Recovery Procedures

1. Identify failed agents
2. Check if partial results can be used
3. Determine strategy: retry, skip, fallback, or abort
4. Continue pipeline with recovered state

---

## 13. Monitoring & Observability

### 13.1 Metrics

| Category | Metrics |
|----------|---------|
| Agent | Execution duration, success/failure count, retry count, findings count |
| Pipeline | Stage duration, investigation duration, completion/failure count |
| System | Queue depth, active/idle workers |
| Storage | PostgreSQL/Neo4j/Qdrant/Redis write latency |
| LLM | Request duration, tokens used, cost, error rate |

### 13.2 Logging

Every agent event logs: `investigation_id`, `agent_id`, `finding_id`, `timestamp`, plus event-specific data.

---

## 14. Frontend Communication Plan

### 14.1 Communication Channels

| Channel | Protocol | Purpose |
|---------|----------|---------|
| REST API | HTTP/HTTPS | Query results, export, CRUD |
| WebSocket | WS/WSS | Real-time agent status, findings |
| SSE | HTTP/2 | Progress updates (lightweight) |

### 14.2 WebSocket Message Types

| Message Type | Purpose |
|-------------|---------|
| `investigation.started` | Investigation begins processing |
| `investigation.progress` | Progress update (0-100%) |
| `investigation.completed` | All agents finished |
| `agent.queued` | Agent added to queue |
| `agent.started` | Agent began execution |
| `agent.progress` | Agent progress (0-100%) |
| `agent.completed` | Agent finished successfully |
| `agent.failed` | Agent execution failed |
| `finding.created` | New finding from an agent |
| `finding.reference` | Cross-reference created |
| `stage.started` | Pipeline stage began |
| `stage.completed` | Pipeline stage finished |
| `report.generated` | Final report ready |

### 14.3 Data Fetching Strategy

| Data Type | Strategy |
|-----------|----------|
| Real-time updates | WebSocket (push from backend) |
| Dashboard summary | REST API (on-demand) |
| Findings list | REST API (paginated, lazy loading) |
| Single finding detail | REST API (on-demand) |
| Timeline | REST API (on-demand) |
| Graph | REST API (deferred, heavy) |
| Semantic search | Qdrant via REST API |
| Export | REST API (PDF, JSON, Graph) |

### 14.4 Frontend Components

```
src/
├── InvestigationDashboard/
│   ├── StatusCard              # Overall status, risk score
│   ├── ProgressPipeline        # Stage progress visualization
│   ├── AgentStatusGrid         # 45 agent status cards
│   └── FindingsSummary         # Critical/High/Medium/Low counts
├── Findings/
│   ├── FindingsList            # Paginated findings list
│   ├── FindingCard             # Single finding card
│   ├── FindingDetail           # Full finding view
│   └── FindingReferences       # Cross-references view
├── Timeline/
│   ├── TimelineView            # Interactive timeline
│   └── TimelineFilter          # Filter by type/time
├── Graph/
│   └── GraphView               # Neo4j graph visualization
├── Reports/
│   ├── ExecutiveSummary        # High-level summary
│   ├── RiskAssessment          # Risk score breakdown
│   └── ExportButton            # PDF/JSON/Graph export
└── Search/
    ├── SemanticSearch          # Vector search
    └── SearchResults           # Search results display
```

### 14.5 API Endpoints

| Method | Endpoint | Purpose |
|--------|----------|---------|
| POST | `/api/v1/investigations` | Create new investigation |
| GET | `/api/v1/investigations/{id}` | Get investigation details |
| GET | `/api/v1/investigations/{id}/summary` | Dashboard summary |
| GET | `/api/v1/investigations/{id}/findings` | Get all findings (paginated) |
| GET | `/api/v1/investigations/{id}/timeline` | Get timeline |
| GET | `/api/v1/investigations/{id}/graph` | Get relationship graph |
| POST | `/api/v1/investigations/{id}/query` | Ask question about investigation |
| GET | `/api/v1/investigations/{id}/report` | Get investigation report |
| GET | `/api/v1/investigations/{id}/export/pdf` | Export as PDF |
| GET | `/api/v1/investigations/{id}/export/json` | Export as JSON |
| POST | `/api/v1/search` | Semantic search |
| WS | `/ws/investigations/{id}` | Real-time updates |

---

## 15. Technology Stack

### 15.1 Core Stack

| Component | Technology | Purpose |
|-----------|-----------|---------|
| API Gateway | FastAPI (Python 3.11+) | REST API, WebSocket |
| Task Queue | Redis Streams | Agent task distribution |
| Worker Pool | Custom async workers | Agent execution |
| LLM Client | NVIDIA NIM API | Model inference |
| Embeddings | NVIDIA NIM Embeddings | Vector generation |

### 15.2 Storage

| Component | Technology | Purpose |
|-----------|-----------|---------|
| Primary DB | PostgreSQL 16 | Structured data, findings |
| Document DB | MongoDB 7.x | Agent findings (flexible schema) |
| Graph DB | Neo4j 5.x | Entity relationships |
| Vector DB | Qdrant | Semantic search |
| Cache | Redis 7.x | State, caching, pub/sub |
| Object Storage | MinIO / S3 | Raw evidence files |

### 15.3 Infrastructure

| Component | Technology | Purpose |
|-----------|-----------|---------|
| Container Runtime | Docker | Agent isolation |
| Orchestration | Docker Compose / K8s | Service management |
| Monitoring | Prometheus + Grafana | Metrics, dashboards |
| Logging | Structured logging + ELK | Log aggregation |
| Tracing | OpenTelemetry | Distributed tracing |

### 15.4 Models (via NVIDIA NIM)

| Tier | Model | Used By |
|------|-------|---------|
| Tier 1 | `nemotron-ultra-253b` | Planner, Verification, Conversation, Risk, Entity Resolution, Gaps, Report |
| Tier 2 | `nemotron-3-nano-30b` | Device, Apps, Calls, Contacts, Browser, Search, Location, Activity, Security, Network, Financial, Entity Extraction, Anomaly |
| Tier 3 | `llama-4-maverick` | Image, OCR, Video, Audio, Speaker, Synthetic Media |
| Embed | `llama-nemotron-embed-1b-v2` | All vector embeddings |
| Rerank | `llama-nemotron-rerank-1b-v2` | Search result reranking |
| Audio | `whisper-v3`, `parakeet-ctc-1b` | Audio transcription |
| Safety | `nemotron-3-content-safety` | Content filtering |
| PII | `gliner-large-pii` | PII detection |
| OCR | `nemotron-ocr-v1` | Document OCR |
| Parse | `nemotron-parse` | File parsing |

---

*Document Version: 2.0*
*Last Updated: 2026-07-30*
*Status: Implementation Plan (Concise)*
