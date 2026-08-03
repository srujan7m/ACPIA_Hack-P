# HAC'KP 2026 — Agentic Child Protection Investigation Assistant (ACPIA)

## Complete System Architecture

> **Problem:** Child protection investigations require rapid examination of large volumes of digital evidence from multiple sources and formats. Investigators must identify relevant information, establish connections between data points, generate actionable leads, and support victim safeguarding.
>
> **Our Solution:** A two-product system — an **Android Ingestor** that extracts evidence into a portable package, and an **AI Agent Platform** that analyzes the package through **45 specialized agents** orchestrated by a single Decision Agent.

---

## Table of Contents

1. [System Overview](#system-overview)
2. [HAC'KP Innovation Areas Coverage](#hackp-innovation-areas-coverage)
3. [Product 1: Android Ingestor](#product-1-android-ingestor)
4. [Product 2: AI Agent Platform](#product-2-ai-agent-platform)
5. [Architecture Diagram](#architecture-diagram)
6. [Agent Communication Rules](#agent-communication-rules)
7. [Layer A: Control Agents (1-6)](#layer-a-control-agents)
8. [Layer B: Device & Forensic Intelligence (7-11)](#layer-b-device--forensic-intelligence)
9. [Layer C: Communication Intelligence (12-18)](#layer-c-communication-intelligence)
10. [Layer D: Multimedia Intelligence (19-24)](#layer-d-multimedia-intelligence)
11. [Layer E: Browser & Activity Intelligence (25-28)](#layer-e-browser--activity-intelligence)
12. [Layer F: Investigation Intelligence (29-36)](#layer-f-investigation-intelligence)
13. [Layer G: Security & Network Intelligence (37-40)](#layer-g-security--network-intelligence)
14. [Layer H: Financial, Specialized & External Intelligence (41-45)](#layer-h-financial-specialized--external-intelligence)
15. [Model Tiers (NVIDIA NIM)](#model-tiers-nvidia-nim)
16. [Database Architecture](#database-architecture)
17. [Evidence Normalization Pipeline](#evidence-normalization-pipeline)
18. [Investigation Flow](#investigation-flow)
19. [Agent Output Contract](#agent-output-contract)
20. [Frontend Capabilities](#frontend-capabilities)
21. [NVIDIA NIM API Configuration](#nvidia-nim-api-configuration)
22. [References](#references)

---

## System Overview

```
┌─────────────────────────────────────────────────────────────────┐
│                        PRODUCTS                                  │
├──────────────────────────┬──────────────────────────────────────┤
│                          │                                       │
│   PRODUCT 1              │   PRODUCT 2                           │
│   Android Ingestor       │   AI Agent Platform                   │
│                          │                                       │
│   Extracts data from     │   Analyzes evidence package           │
│   Android devices        │   through 45 agents                   │
│                          │                                       │
│   Output:                │   Input:                              │
│   ├── evidence.zip       │   ├── evidence.zip                    │
│   └── manifest.json      │   └── manifest.json                   │
│                          │                                       │
│   Runs on: Device/PC     │   Runs on: Cloud/Server               │
│   Tech: ADB, root tools  │   Tech: NVIDIA NIM, Neo4j, Qdrant    │
│                          │                                       │
└──────────────────────────┴──────────────────────────────────────┘
```

### What the Ingestor Produces

```
evidence.zip
├── manifest.json              # Device metadata + file inventory + checksums
├── device/                    # Device system information
├── communication/             # SMS, MMS, calls, contacts
├── browser/                   # Browser history and bookmarks
├── location/                  # GPS, WiFi, cell tower data
├── wifi/                      # Saved networks and scan results
├── bluetooth/                 # Paired devices
├── accounts/                  # Synced accounts
├── calendar/                  # Calendar events
├── files/                     # All media and documents
│   ├── dcim/                  # Camera photos and videos
│   ├── downloads/             # Downloaded files
│   ├── documents/             # Document files
│   └── app_media/             # WhatsApp, Telegram, Signal media
├── databases/                 # All extracted SQLite databases
├── logs/                      # System and app logs
├── notifications/             # Notification history
├── clipboard/                 # Clipboard content
└── checksums.json             # SHA-256 for every collected file
```

### What the AI Platform Analyzes

The Decision Agent receives the evidence package and orchestrates **45 specialized agents** to perform:
- Device profiling and forensic analysis
- Communication pattern extraction
- Multimedia content analysis
- Activity pattern detection
- Entity extraction and relationship mapping
- Cross-source correlation
- Timeline reconstruction
- Risk assessment and prioritization
- Intelligence fusion and reporting

---

## HAC'KP Innovation Areas Coverage

Every HAC'KP 2026 key area maps to specific agents:

| # | HAC'KP Innovation Area | Agents Covering It | Description |
|---|------------------------|---------------------|-------------|
| 01 | **Content Analysis** | 19, 20, 21, 22, 23, 24, 44 | Automated analysis and categorization of images, videos, audio, documents, and app content |
| 02 | **Threat Identification** | 34, 37, 42, 43 | Identification of high-risk material, security threats, suspicious patterns |
| 03 | **Source Correlation** | 31, 32, 35 | Correlation of WhatsApp messages with photos, calls, locations, and other sources |
| 04 | **Contextual Extraction** | 19, 20, 21, 23 | Extracting contextual insights from multimedia — what's in images, who's speaking, what's being discussed |
| 05 | **Activity Pattern Analysis** | 27, 28, 33 | Digital footprint analysis, communication bursts, behavioral deviations |
| 06 | **Metadata Mapping** | 10, 11, 26 | EXIF extraction, hash integrity, GPS mapping, metadata network relationships |
| 07 | **Synthetic Detection** | 24 | Detection of manipulated, synthetic, or AI-generated images, audio, and video |
| 08 | **Timeline Reconstruction** | 32, 31 | Unified chronological timeline from all evidence sources with event correlation |
| 09 | **Intelligent Retrieval** | 4, 5, 6 | Semantic search through Qdrant embeddings, graph queries, filtered evidence retrieval |
| 10 | **Automated Reporting** | 36, 35 | Auto-generated case reports with evidence citations, confidence scores, and investigator review sections |
| 11 | **Risk Assessment** | 34, 42, 43 | Priority scoring of leads, security posture assessment, threat classification |
| 12 | **Intelligence Fusion** | 35, 31 | Cross-source intelligence synthesis into investigative hypotheses with supporting/contradicting evidence |

### Technology Areas Used

| HAC'KP Technology Area | Where We Use It |
|------------------------|-----------------|
| **Artificial Intelligence** | All 45 agents |
| **Agentic AI Systems** | Decision Agent orchestration, multi-agent pipeline |
| **Computer Vision** | Image Forensics (19), Video Intelligence (20), OCR (21), Synthetic Detection (24) |
| **Audio Intelligence** | Audio Transcription (22), Speaker Analysis (23) |
| **Digital Forensics** | Device Profiling (7), Metadata (10), Hash Integrity (11), Deleted Data Recovery (39) |
| **Large Language Models** | Decision Agent, Conversation Analysis, Cross-Correlation, Fusion, Report |
| **Knowledge Graphs** | Neo4j relationship graph (31), Entity Resolution (30), Cross-Correlation (32) |
| **Data Analytics** | Activity Patterns (27), Behavioral Anomaly (33), Financial Forensics (41) |
| **Explainable AI** | Every output includes evidence_ids, confidence, method, limitations |
| **Advanced Data Correlation** | Cross-Source Correlation (32), Timeline Reconstruction (33) |

---

## Product 1: Android Ingestor

The ingestor is a **standalone tool** that runs on the investigator's machine or connected device. It does NOT perform AI analysis — it only extracts and packages evidence.

### Ingestor Capabilities

```text
Android Ingestor
├── Root detection (ADB fallback if not rooted)
├── Evidence extraction (files, databases, configs)
├── Metadata extraction (EXIF, file properties)
├── Hash calculation (SHA-256 for every file)
├── Database decryption (WhatsApp, Telegram)
├── Output packaging (evidence.zip + manifest.json)
└── Chain of custody logging
```

### Ingestor Output Specification

**manifest.json** contains:

```json
{
  "ingestor_version": "1.0.0",
  "ingestion_timestamp": "2026-07-29T15:00:00+05:30",
  "device": {
    "manufacturer": "Samsung",
    "model": "SM-G991B",
    "android_version": "14",
    "is_rooted": false,
    "is_encrypted": true
  },
  "collection_summary": {
    "total_files": 12847,
    "total_sms": 4521,
    "total_calls": 1289,
    "total_contacts": 347,
    "total_images": 2456,
    "total_videos": 189,
    "total_audio": 523,
    "total_documents": 312,
    "total_databases": 47,
    "total_installed_apps": 89
  },
  "files": [
    {
      "path": "device/info.json",
      "size_bytes": 2048,
      "hash_sha256": "abc123...",
      "category": "device"
    }
  ],
  "checksums": {
    "manifest": "abc123...",
    "total_hash": "xyz789..."
  }
}
```

### Complete Data Collection List

See `ANDROID_INGESTOR_DATA_COLLECTION.md` for the full list of 33 collection categories including:

| Priority | Categories |
|----------|------------|
| **Critical** | Device info, SMS/MMS, Call logs, Contacts, Installed apps, WiFi config, Bluetooth, Accounts, Images, WhatsApp |
| **High** | Telegram, Signal, Browser history, Calendar, Downloads, Documents, Location, App usage, System logs, All databases, Email, Payment apps, VPN configs |
| **Medium** | App-private databases, WiFi passwords, Notification history, Clipboard, Crash logs, App caches, Deleted data remnants (WAL/journal files) |
| **Low** | Keyboard dictionaries, Widget configs, Battery history, Network stats |

---

## Product 2: AI Agent Platform

### 45-Agent Architecture

The AI platform uses a **single Decision Agent as the only frontend-facing endpoint**. No specialist agent is exposed to the frontend. The Decision Agent orchestrates **45 specialized agents** organized into **8 layers**.

---

## Architecture Diagram

```
                      EVIDENCE PACKAGE
                    (evidence.zip + manifest.json)
                              │
                              ▼
                   Evidence Preprocessing
                              │
              ┌───────────────┼────────────────┐
              ▼               ▼                ▼
          Object Store    PostgreSQL         Neo4j
          Raw Evidence    Structured         Evidence
                          Artifacts           Graph
                              │
                              ▼
                           Qdrant
                         Vector Index
                              │
                              ▼
                     ┌──────────────────┐
       Frontend ────►│  DECISION AGENT  │
        Single API   │    /investigate  │
                     └────────┬─────────┘
                              │
          ┌───────────────────┼─────────────────────┐
          │                   │                     │
          ▼                   ▼                     ▼
        LAYER A            LAYER B               LAYER C
        Control           Forensics           Communication
          │                   │                     │
          ▼                   ▼                     ▼
        LAYER D            LAYER E               LAYER F
        Multimedia         Activity          Investigation
          │                   │                     │
          ▼                   ▼                     ▼
        LAYER G            LAYER H
        Security         Financial, Specialized
        & Network        & External
                              │
                              ▼
                     Decision Agent Synthesis
                              │
                              ▼
                         Verification
                              │
                              ▼
                          FRONTEND
```

### Complete Agent Map

```
                          DECISION AGENT (1)
                               │
       ┌───────────────────────┼───────────────────────────┐
       │                       │                           │
       ▼                       ▼                           ▼

  LAYER A                   LAYER B                    LAYER C
  CONTROL                 FORENSICS                COMMUNICATION
  2  Planner               7  Device Profile         12 SMS/MMS
  3  Router                8  App Intelligence       13 Calls
  4  Context               9  File System            14 Contacts
  5  State                10  Metadata Forensics     15 Messaging Apps
  6  Verification         11  Hash Integrity         16 Conversation Analysis
                                            17 Language & Translation
                                                          18 Email Intelligence

  LAYER D                  LAYER E                    LAYER F
  MULTIMEDIA               ACTIVITY               INVESTIGATION
  19 Image Forensics       25 Browser Activity     29 Entity Extraction
  20 OCR                   26 Search Intent        30 Entity Resolution
  21 Video Intelligence    27 Location Intel       31 Relationship Graph
  22 Audio Transcription   28 Activity Patterns    32 Cross Correlation
  23 Speaker Analysis                              33 Timeline Reconstruction
  24 Synthetic Media                                34 Behavioural Anomaly
                                                    35 Risk Prioritisation
                                                    36 Intelligence Fusion
                                                    37 Report & Citation

  LAYER G                  LAYER H
  SECURITY & NETWORK       FINANCIAL, SPECIALIZED & EXTERNAL
  38 Security Analysis     41 Financial Forensics
  39 Network Forensics     42 Deleted Data Recovery
  40 App Behavior Intel    43 APK Analysis
                           44 Voice Assistant Intel
                           45 External Data Request
```

**Total: 45 agents**

---

## Agent Communication Rules

### Required Pattern

```
Frontend
   │
   ▼
Decision Agent
   │
   ├──── Agent 19 (Image)
   ├──── Agent 21 (Audio)
   ├──── Agent 31 (Relationship)
   ├──── Agent 32 (Cross Correlation)
   └──── Agent 33 (Timeline)
             │
             ▼
       Decision Agent
             │
             ▼
         Verification (6)
             │
             ▼
         Frontend
```

### Forbidden Patterns

```
❌ Frontend ──► Image Agent        (frontend must go through Decision Agent)
❌ Frontend ──► Timeline Agent     (no direct access to specialist agents)
❌ Image Agent ──► Timeline Agent ──► Location Agent   (no uncontrolled chains)
```

The Decision Agent owns the entire workflow.

---

## Layer A: Control Agents

### Agent 1: Decision / Investigation Orchestrator

| Property | Value |
|----------|-------|
| **ID** | 1 |
| **Responsibility** | Central brain — understands investigator request, creates investigation plan, chooses agents, manages parallel/sequential execution, determines when sufficient evidence exists |
| **Model Type** | Strong reasoning LLM (Tier 1) |
| **Model** | `nvidia/llama-3.1-nemotron-ultra-253b-v1` |
| **NIM Endpoint** | `/v1/chat/completions` |
| **Inputs** | User query, investigation state, available agent capabilities, evidence context |
| **Outputs** | Agent selection, execution plan, parallel/sequential routing, completeness decision |

**Key Behaviors:**
- Creates multi-round investigation plans
- Runs agents in parallel when dependencies allow
- Decides when investigation is complete
- Routes to Verification Agent before final synthesis
- Handles iterative re-investigation when findings are insufficient

---

### Agent 2: Investigation Planner Agent

| Property | Value |
|----------|-------|
| **ID** | 2 |
| **Responsibility** | Converts natural language questions into explicit forensic tasks |
| **Model Type** | Reasoning LLM (Tier 1) |
| **Model** | `nvidia/nemotron-3-super-120b-a12b` |
| **NIM Endpoint** | `/v1/chat/completions` |
| **Inputs** | User query, device profile, available evidence types |
| **Outputs** | Ordered list of forensic tasks with agent assignments and dependencies |

**Example Output:**
```json
{
  "tasks": [
    {
      "id": "T-001",
      "description": "Extract all SMS/MMS involving entity 'X'",
      "agent": 12,
      "priority": "HIGH",
      "dependencies": []
    },
    {
      "id": "T-002",
      "description": "Cross-reference SMS timestamps with call logs",
      "agent": 32,
      "priority": "HIGH",
      "dependencies": ["T-001"]
    }
  ]
}
```

---

### Agent 3: Agent Routing Agent

| Property | Value |
|----------|-------|
| **ID** | 3 |
| **Responsibility** | Selects only the agents required for the current investigation from the pool of 43 specialists |
| **Model Type** | Small/fast LLM or classifier (Tier 2) |
| **Model** | `nvidia/nvidia-nemotron-nano-9b-v2` |
| **NIM Endpoint** | `/v1/chat/completions` |
| **Inputs** | Investigation plan, evidence manifest, query type |
| **Outputs** | Filtered list of agents to invoke with configuration parameters |

**Purpose:** Reduces cost and latency by avoiding unnecessary agent invocations.

---

### Agent 4: Evidence Context Agent

| Property | Value |
|----------|-------|
| **ID** | 4 |
| **Responsibility** | Retrieves only relevant case artifacts before another agent executes |
| **Model Type** | RAG + embeddings (Tier 4) |
| **Model** | `nvidia/llama-nemotron-embed-1b-v2` + `nvidia/llama-nemotron-rerank-1b-v2` |
| **NIM Endpoint** | `/v1/embeddings` + `/v1/ranking` |
| **Inputs** | Agent request, entity IDs, time ranges, evidence types |
| **Outputs** | Filtered evidence subset with source paths |

**Query Methods:**
```text
Agent request
      │
      ├── Graph query (Neo4j)
      ├── SQL query (PostgreSQL)
      ├── Vector query (Qdrant via llama-nemotron-embed-1b-v2)
      └── Rerank results (llama-nemotron-rerank-1b-v2)
             │
             ▼
       Relevant evidence
             │
             ▼
       Specialist Agent
```

---

### Agent 5: Investigation State Agent

| Property | Value |
|----------|-------|
| **ID** | 5 |
| **Responsibility** | Maintains investigation state, completed tasks, pending tasks, findings, and confidence scores |
| **Model Type** | Mostly deterministic (no LLM) |
| **Inputs** | Agent completions, new findings, state updates |
| **Outputs** | Current investigation state, progress percentage, open tasks |

**State Schema:**
```json
{
  "investigation_id": "INV-2026-001",
  "status": "IN_PROGRESS",
  "progress": 0.73,
  "completed_tasks": ["T-001", "T-002", "T-003"],
  "pending_tasks": ["T-004", "T-005"],
  "findings_count": 47,
  "entities_discovered": 47,
  "relationships": 138,
  "events": 294,
  "high_priority_leads": 6,
  "evidence_items_cited": 83
}
```

---

### Agent 6: Verification / Critic Agent

| Property | Value |
|----------|-------|
| **ID** | 6 |
| **Responsibility** | Independently checks whether agent conclusions are actually supported by source evidence |
| **Model Type** | Strong reasoning LLM (Tier 1) |
| **Model** | `nvidia/nemotron-3-super-120b-a12b` |
| **NIM Endpoint** | `/v1/chat/completions` |
| **Inputs** | Agent findings, source evidence, evidence references |
| **Outputs** | Verification status, unsupported claims, confidence adjustments |

**Checks Performed:**
- Does the cited evidence actually exist?
- Does the evidence support the stated conclusion?
- Is the confidence score justified?
- Are there contradicting evidence items?
- Is the source chain complete?

---

## Layer B: Device & Forensic Intelligence

### Agent 7: Device Profile Agent

| Property | Value |
|----------|-------|
| **ID** | 7 |
| **Responsibility** | Determines device characteristics from ingestor JSON |
| **Model Type** | Deterministic JSON parsing (no LLM) |
| **Inputs** | Device manifest from ingestor |
| **Outputs** | Normalized device profile |

**Extracted Fields:**
```text
Device
├── manufacturer
├── model
├── Android version
├── timezone
├── locale
├── device identifiers
├── storage
├── SIM
├── accounts
└── security configuration
```

---

### Agent 8: Application Intelligence Agent

| Property | Value |
|----------|-------|
| **ID** | 8 |
| **Responsibility** | Builds inventory of installed applications and classifies investigative relevance |
| **Model Type** | Rules + small LLM for contextual classification (Tier 2) |
| **Model** | `nvidia/nemotron-3-nano-30b-a3b` |
| **NIM Endpoint** | `/v1/chat/completions` |
| **Inputs** | App list from ingestor |
| **Outputs** | Categorized app inventory with relevance flags |

**Categories Detected:**
```text
├── messaging apps
├── social apps
├── browsers
├── VPNs
├── cloud-storage apps
├── encryption apps
├── privacy apps
└── potentially relevant applications
```

---

### Agent 9: File-System Intelligence Agent

| Property | Value |
|----------|-------|
| **ID** | 9 |
| **Responsibility** | Analyzes ZIP/file inventory for forensic significance |
| **Model Type** | Deterministic + reasoning LLM (Tier 2) |
| **Model** | `nvidia/nemotron-3-nano-30b-a3b` |
| **Inputs** | File listing from ingestor |
| **Outputs** | File inventory with categories and flags |

---

### Agent 10: Metadata Forensics Agent

| Property | Value |
|----------|-------|
| **ID** | 10 |
| **Responsibility** | Extracts and normalizes metadata from all evidence files |
| **Model Type** | Deterministic forensic tools (no LLM) |
| **Tools** | ExifTool, FFmpeg, `nvidia/nemotron-parse` for documents |
| **Inputs** | Evidence files |
| **Outputs** | Normalized metadata records |

**Metadata Extracted:**
```text
├── timestamps (created, modified, accessed)
├── EXIF data
├── MIME type
├── file size
├── hash values
├── GPS coordinates
├── camera information
├── software used
├── codec information
├── document author
├── archive information
└── custom metadata
```

---

### Agent 11: Hash & Evidence Integrity Agent

| Property | Value |
|----------|-------|
| **ID** | 11 |
| **Responsibility** | Calculates hashes for evidence integrity and provenance tracking |
| **Model Type** | Deterministic (no LLM) |
| **Inputs** | Evidence files |
| **Outputs** | Hash records with provenance chain |

**Hash Types:**
```text
├── SHA-256
├── SHA-512
├── file identity
└── duplicate detection
```

---

## Layer C: Communication Intelligence

### Agent 12: SMS/MMS Intelligence Agent

| Property | Value |
|----------|-------|
| **ID** | 12 |
| **Responsibility** | Analyzes SMS/MMS messages for investigative content |
| **Model Type** | Text LLM + deterministic parsing (Tier 2) |
| **Model** | `nvidia/nemotron-3-nano-30b-a3b` |
| **NIM Endpoint** | `/v1/chat/completions` |
| **Inputs** | SMS/MMS data from ingestor |
| **Outputs** | Parsed message records with conversation threading |

---

### Agent 13: Call Intelligence Agent

| Property | Value |
|----------|-------|
| **ID** | 13 |
| **Responsibility** | Analyzes call logs for patterns and relationships |
| **Model Type** | Mostly graph/statistical analysis (no LLM) |
| **Inputs** | Call log data |
| **Outputs** | Call records with pattern analysis |

---

### Agent 14: Contacts Intelligence Agent

| Property | Value |
|----------|-------|
| **ID** | 14 |
| **Responsibility** | Normalizes identities across sources and detects duplicates |
| **Model Type** | Entity resolution + embeddings (Tier 4) |
| **Model** | `nvidia/llama-nemotron-embed-1b-v2` |
| **NIM Endpoint** | `/v1/embeddings` |
| **Inputs** | Contact data from multiple sources |
| **Outputs** | Normalized contact records with deduplication |

---

### Agent 15: Messaging-App Intelligence Agent

| Property | Value |
|----------|-------|
| **ID** | 15 |
| **Responsibility** | Handles parsed evidence from WhatsApp/Telegram/Signal/etc. |
| **Model Type** | Text reasoning LLM (Tier 1) |
| **Model** | `nvidia/nemotron-3-super-120b-a12b` |
| **NIM Endpoint** | `/v1/chat/completions` |
| **Inputs** | Messaging app data from ingestor |
| **Outputs** | Structured conversation records |

**Data Analyzed:**
```text
├── conversations
├── groups
├── participants
├── timestamps
├── attachments
└── deleted/partial records
```

---

### Agent 16: Conversation Analysis Agent

| Property | Value |
|----------|-------|
| **ID** | 16 |
| **Responsibility** | Deep analysis of conversation content for investigative indicators |
| **Model Type** | Strong text reasoning LLM (Tier 1) |
| **Model** | `nvidia/llama-3.1-nemotron-ultra-253b-v1` |
| **NIM Endpoint** | `/v1/chat/completions` |
| **Inputs** | Parsed conversations from Agent 15 |
| **Outputs** | Conversation analysis with indicators |

**Analysis Points:**
```text
├── conversation topics
├── relationship dynamics
├── requests
├── pressure/coercion indicators
├── secrecy indicators
├── meetings
├── location references
├── money references
├── identity references
└── changes in conversation behaviour
```

**Important Note:** For child-protection material, this acts as an investigator-support classification layer, not an autonomous guilt determination.

---

### Agent 17: Language & Translation Agent

| Property | Value |
|----------|-------|
| **ID** | 17 |
| **Responsibility** | Normalizes multilingual content into investigator-searchable representation |
| **Model Type** | Multilingual LLM (Tier 2) |
| **Model** | `nvidia/nemotron-3-nano-30b-a3b` |
| **NIM Endpoint** | `/v1/chat/completions` |
| **Inputs** | Text content in various languages |
| **Outputs** | Translated/normalized text with language tags |

**Languages Supported (Kerala context):**
```text
├── Malayalam
├── English
├── Hindi
├── Tamil
├── Kannada
└── Mixed-language/chat transliteration
```

---

### Agent 18: Email Intelligence Agent

| Property | Value |
|----------|-------|
| **ID** | 18 |
| **Responsibility** | Analyzes email databases for investigative content, headers, attachments, and thread reconstruction |
| **Model Type** | Text LLM + deterministic parsing (Tier 2) |
| **Model** | `nvidia/nemotron-3-nano-30b-a3b` |
| **NIM Endpoint** | `/v1/chat/completions` |
| **Inputs** | Gmail, Outlook, and other email databases from ingestor |
| **Outputs** | Email records with thread reconstruction and cross-source references |

**Data Analyzed:**
```text
├── email headers (sender IP, relay chain, SPF/DKIM)
├── email body (text and HTML)
├── email attachments
├── email threads/conversations
├── sender/recipient analysis
├── email-to-phone cross-referencing
└── phishing indicators
```

**HAC'KP Alignment:** Maps to Source Correlation (03), Content Analysis (01)

---

## Layer D: Multimedia Intelligence

### Agent 19: Image Forensics Agent

| Property | Value |
|----------|-------|
| **ID** | 19 |
| **Responsibility** | Analyzes images for objects, scenes, text, landmarks, and visual context |
| **Model Type** | Multimodal VLM (Tier 3) |
| **Model** | `nvidia/llama-4-maverick-17b-128e-instruct` |
| **NIM Endpoint** | `/v1/chat/completions` |
| **Inputs** | Image files from evidence |
| **Outputs** | Image analysis records |

**Analysis Points:**
```text
├── objects
├── scenes
├── text in image
├── landmarks
├── environment
├── screenshots
├── documents
└── visual context
```

**Important:** Do not make an LLM the sole classifier for illegal-content determinations. Use approved forensic/hashing systems where agencies have lawful access.

---

### Agent 20: OCR Agent

| Property | Value |
|----------|-------|
| **ID** | 20 |
| **Responsibility** | Extracts text from images, screenshots, documents, receipts, signs, and chat captures |
| **Model Type** | `nvidia/nemotron-ocr-v1` + `nvidia/nemotron-nano-12b-v2-vl` for cleanup |
| **NIM Endpoint** | Vision API |
| **Inputs** | Image files |
| **Outputs** | Extracted text with source references |

---

### Agent 21: Video Intelligence Agent

| Property | Value |
|----------|-------|
| **ID** | 21 |
| **Responsibility** | Analyzes video files through multi-stage pipeline |
| **Model Type** | Multimodal VLM (Tier 3) |
| **Model** | `nvidia/llama-4-maverick-17b-128e-instruct` |
| **NIM Endpoint** | `/v1/chat/completions` |
| **Inputs** | Video files from evidence |
| **Outputs** | Video analysis with timeline events |

**Pipeline:**
```text
Video → Scene detection → Keyframes → Audio extraction
→ Visual analysis → OCR → Transcript → Event timeline
```

---

### Agent 22: Audio Transcription Agent

| Property | Value |
|----------|-------|
| **ID** | 22 |
| **Responsibility** | Transcribes voice notes, recordings, and video audio to text |
| **Model Type** | Audio model (Tier 5) |
| **Model** | Whisper Large V3 (NIM) or `nvidia/parakeet-tdt-0.6b-v3` |
| **NIM Endpoint** | Speech NIM `/v1/audio/transcriptions` |
| **Inputs** | Audio files |
| **Outputs** | Transcribed text with timestamps |

---

### Agent 23: Speaker Analysis Agent

| Property | Value |
|----------|-------|
| **ID** | 23 |
| **Responsibility** | Performs speaker diarization — identifies who spoke when |
| **Model Type** | Audio model (Tier 5) |
| **Model** | pyannote Community-1 (NIM Speech) |
| **NIM Endpoint** | Speech NIM diarization endpoint |
| **Inputs** | Audio files |
| **Outputs** | Speaker segments with timestamps |

---

### Agent 24: Synthetic Media Agent

| Property | Value |
|----------|-------|
| **ID** | 24 |
| **Responsibility** | Detects indications of manipulated or AI-generated media |
| **Model Type** | Specialized detection models (Tier 3) |
| **Model** | `nvidia/nemotron-3-nano-omni-30b-a3b-reasoning` + `nvidia/nemotron-3-content-safety` |
| **NIM Endpoint** | `/v1/chat/completions` + Classification |
| **Inputs** | Images, audio, video |
| **Outputs** | Synthetic detection assessment |

**Output Format:**
```json
{
  "synthetic_probability": 0.81,
  "detectors": {
    "detector_A": 0.84,
    "detector_B": 0.77
  },
  "conclusion": "Requires examiner review"
}
```

**NEVER output:** `"This is definitely fake."`

---

## Layer E: Browser & Activity Intelligence

### Agent 25: Browser Activity Agent

| Property | Value |
|----------|-------|
| **ID** | 25 |
| **Responsibility** | Analyzes browser history, search history, downloads, bookmarks, URLs, timestamps, and site relationships |
| **Model Type** | Fast LLM (Tier 2) |
| **Model** | `nvidia/nemotron-3-nano-30b-a3b` |
| **NIM Endpoint** | `/v1/chat/completions` |
| **Inputs** | Browser data from ingestor |
| **Outputs** | Browser activity records with contextual analysis |

---

### Agent 26: Search Intent Agent

| Property | Value |
|----------|-------|
| **ID** | 26 |
| **Responsibility** | Groups search queries into investigative themes |
| **Model Type** | Embeddings + text reasoning (Tier 2) |
| **Model** | `nvidia/llama-nemotron-embed-1b-v2` + `nvidia/nemotron-3-nano-30b-a3b` |
| **NIM Endpoint** | `/v1/embeddings` + `/v1/chat/completions` |
| **Inputs** | Search query history |
| **Outputs** | Themed clusters of search activity |

**Example Output:**
```text
Queries → clusters
 ├─ travel
 ├─ communication
 ├─ identity
 ├─ file sharing
 └─ other investigation-relevant topics
```

---

### Agent 27: Location Intelligence Agent

| Property | Value |
|----------|-------|
| **ID** | 27 |
| **Responsibility** | Processes all available location data into Entity → Location → Timestamp format |
| **Model Type** | Deterministic + reasoning LLM (Tier 2) |
| **Model** | `nvidia/nemotron-3-nano-30b-a3b` |
| **NIM Endpoint** | `/v1/chat/completions` |
| **Inputs** | EXIF GPS, app locations, Wi-Fi/network artifacts, photo coordinates, location messages |
| **Outputs** | Normalized location records |

**Output Format:** `Entity → Location → Timestamp`

**Important:** SWGDE warns that device-derived location information can differ from provider records. Location conclusions need provenance and appropriate confidence.

---

### Agent 28: Activity Pattern Agent

| Property | Value |
|----------|-------|
| **ID** | 28 |
| **Responsibility** | Analyzes entire digital footprint for behavioral patterns |
| **Model Type** | Python/statistics + reasoning LLM (Tier 2) |
| **Model** | `nvidia/nemotron-3-nano-30b-a3b` for interpretation only |
| **Inputs** | All activity data (calls, messages, app usage, locations) |
| **Outputs** | Pattern analysis with anomaly flags |

**Patterns Detected:**
```text
├── most active hours
├── frequent contacts
├── communication bursts
├── application usage
├── recurring events
├── changes in behaviour
├── repeated locations
└── night-time activity
```

---

## Layer F: Investigation Intelligence

### Agent 29: Entity Extraction Agent

| Property | Value |
|----------|-------|
| **ID** | 29 |
| **Responsibility** | Extracts named entities from all evidence and assigns unique IDs |
| **Model Type** | Fast LLM (Tier 2) |
| **Model** | `nvidia/nemotron-3-nano-30b-a3b` |
| **NIM Endpoint** | `/v1/chat/completions` |
| **Inputs** | Text content from all sources |
| **Outputs** | Entity records with unique IDs |

**Entity Types:**
```text
├── PERSON
├── PHONE
├── EMAIL
├── USERNAME
├── DEVICE
├── APP
├── FILE
├── URL
├── LOCATION
├── ACCOUNT
├── ORGANIZATION
├── IP
└── TIMESTAMP
```

---

### Agent 30: Entity Resolution Agent

| Property | Value |
|----------|-------|
| **ID** | 30 |
| **Responsibility** | Determines whether different entity references may represent the same real-world entity |
| **Model Type** | Embeddings + entity resolution (Tier 4) |
| **Model** | `nvidia/llama-nemotron-embed-1b-v2` |
| **NIM Endpoint** | `/v1/embeddings` |
| **Inputs** | Entity records from Agent 29 |
| **Outputs** | Entity clusters with confidence scores |

**Example:**
```text
"Rahul"
+91XXXXXXXXXX
rahul123
rahul@gmail...
Telegram account XYZ
           ↓
    MAY BE SAME ENTITY
    Confidence: 0.87
```

Retains uncertainty — never makes definitive identity claims.

---

### Agent 31: Relationship Graph Agent

| Property | Value |
|----------|-------|
| **ID** | 31 |
| **Responsibility** | Builds forensic knowledge graph in Neo4j |
| **Model Type** | Graph database operations + reasoning (Tier 2) |
| **Model** | `nvidia/nemotron-3-nano-30b-a3b` for graph interpretation |
| **Inputs** | Entities, communications, devices, locations, files |
| **Outputs** | Graph relationships |

**Graph Schema:**
```text
                    PERSON
                  /   |    \
               owns  uses  contacted
                /      |       \
            DEVICE   ACCOUNT   PERSON
              |         |
          contains     sent
              |         |
             FILE ─── MESSAGE
              |
           created_at
              |
           LOCATION
```

---

### Agent 32: Cross-Source Correlation Agent

| Property | Value |
|----------|-------|
| **ID** | 32 |
| **Responsibility** | Correlates evidence across different data sources — one of the highest-value agents |
| **Model Type** | Strong reasoning LLM (Tier 1) |
| **Model** | `nvidia/llama-3.1-nemotron-ultra-253b-v1` |
| **NIM Endpoint** | `/v1/chat/completions` |
| **Inputs** | Messages, images, locations, calls, browser activity |
| **Outputs** | Correlated leads with evidence references |

**Example Correlation:**
```text
WhatsApp message: "meet near X at 7"
                ↓
Gallery: photo near X at 19:14
                ↓
Location: device near X at 19:03
                ↓
Call log: Person B called at 18:57
                ↓
CORRELATION
```

Returns a **correlated lead**, not a declaration of fact.

---

### Agent 33: Timeline Reconstruction Agent

| Property | Value |
|----------|-------|
| **ID** | 33 |
| **Responsibility** | Builds unified chronological timeline from all evidence sources |
| **Model Type** | Deterministic + reasoning LLM (Tier 2) |
| **Model** | `nvidia/nemotron-3-nano-30b-a3b` |
| **NIM Endpoint** | `/v1/chat/completions` |
| **Inputs** | Timestamped events from all agents |
| **Outputs** | Unified timeline with evidence references |

**Example Timeline:**
```text
18:42   Search performed
18:57   Call with Entity B
19:01   Message sent
19:03   Location artifact
19:14   Photo created
19:22   File shared
20:10   Browser activity
```

---

### Agent 34: Behavioural Anomaly Agent

| Property | Value |
|----------|-------|
| **ID** | 34 |
| **Responsibility** | Detects deviations from normal activity patterns |
| **Model Type** | Statistical/anomaly models first, then LLM interpretation |
| **Model** | `nvidia/nemotron-3-nano-30b-a3b` for interpretation only |
| **Inputs** | Activity patterns, baseline behavior |
| **Outputs** | Anomaly detections with severity |

**Important:** Use statistical/anomaly models first, then LLM interpretation. Don't use an LLM to calculate anomalies.

---

### Agent 35: Risk Prioritisation Agent

| Property | Value |
|----------|-------|
| **ID** | 35 |
| **Responsibility** | Consumes findings from other agents and produces prioritized leads |
| **Model Type** | Strong reasoning LLM (Tier 1) |
| **Model** | `nvidia/nemotron-3-super-120b-a12b` |
| **NIM Endpoint** | `/v1/chat/completions` |
| **Inputs** | Findings from all agents |
| **Outputs** | Prioritized leads with evidence references |

**Output Format:**
```json
{
  "lead_id": "L-102",
  "priority": "HIGH",
  "evidence": ["E102", "E184", "E422", "E553"],
  "reasons": [
    "cross-source correlation",
    "repeated communication",
    "temporal relationship",
    "location correlation"
  ],
  "confidence": 0.87
}
```

The key word is **priority**, not "guilty". The investigator makes the decision.

---

### Agent 36: Investigation Gaps Agent

| Property | Value |
|----------|-------|
| **ID** | 36 |
| **Responsibility** | Identifies missing evidence and data gaps — recommends external data requests |
| **Model Type** | Strong reasoning LLM (Tier 1) |
| **Model** | `nvidia/llama-3.1-nemotron-ultra-253b-v1` |
| **NIM Endpoint** | `/v1/chat/completions` |
| **Inputs** | All agent outputs + investigation requirements |
| **Outputs** | Gap analysis with recommended external requests |

**Output Structure:**
```text
MISSING EVIDENCE
├── What data is missing
├── Why it's important
├── Which provider has it (ISP, bank, tech company)
├── Legal basis for request
└── Priority (high/medium/low)

EXTERNAL REQUEST RECOMMENDATIONS
├── Provider contact information
├── Required legal documents
├── Expected response time
└── Draft email template
```

---

### Agent 37: Report & Evidence Citation Agent

| Property | Value |
|----------|-------|
| **ID** | 37 |
| **Responsibility** | Generates final investigation report with full evidence traceability |
| **Model Type** | Strong reasoning LLM (Tier 1) |
| **Model** | `nvidia/llama-3.1-nemotron-ultra-253b-v1` |
| **NIM Endpoint** | `/v1/chat/completions` |
| **Inputs** | All findings, verified by Agent 6 |
| **Outputs** | Structured investigation report |

**Report Sections:**
```text
├── CASE SUMMARY
├── DEVICE SUMMARY
├── KEY ENTITIES
├── IMPORTANT COMMUNICATIONS
├── TIMELINE
├── LOCATION FINDINGS
├── MEDIA FINDINGS
├── RELATIONSHIP GRAPH
├── CORRELATED EVENTS
├── HIGH-PRIORITY LEADS
├── CONTRADICTORY EVIDENCE
├── EVIDENCE REFERENCES
├── LIMITATIONS
├── AI CONFIDENCE
└── INVESTIGATOR REVIEW
```

**Evidence Citation Format:**
```text
Finding F-219
 ├ Evidence E-331
 ├ Evidence E-414
 └ Evidence E-882
```

**Never generate uncited forensic conclusions.**

---

## Layer G: Security & Network Intelligence

### Agent 38: Security Analysis Agent

| Property | Value |
|----------|-------|
| **ID** | 38 |
| **Responsibility** | Analyzes device security posture — detects anti-forensic tools, suspicious permissions, accessibility abuse |
| **Model Type** | Rules-based + LLM for contextual assessment (Tier 2) |
| **Model** | `nvidia/nemotron-3-nano-30b-a3b` + `nvidia/nemotron-3-content-safety` |
| **NIM Endpoint** | `/v1/chat/completions` + Classification |
| **Inputs** | App permissions, security settings, installed apps |
| **Outputs** | Security assessment with threat indicators |

**Analysis Points:**
```text
├── Anti-forensic tool detection (secure erasers, app hiders, vault apps)
├── Suspicious permission combinations
├── Accessibility service abuse (keyloggers, screen readers)
├── Screen overlay attack detection
├── USB debugging implications
├── Mock location detection
├── Device admin app abuse
├── Root/Magisk detection
├── Encryption status
└── Security configuration risk score
```

**HAC'KP Alignment:** Maps to Threat Identification (02), Risk Assessment (11)

---

### Agent 39: Network Forensics Agent

| Property | Value |
|----------|-------|
| **ID** | 39 |
| **Responsibility** | Analyzes network connectivity data — VPN connections, DNS queries, network usage patterns, IP history |
| **Model Type** | Deterministic + LLM for contextual analysis (Tier 2) |
| **Model** | `nvidia/nemotron-3-nano-30b-a3b` |
| **NIM Endpoint** | `/v1/chat/completions` |
| **Inputs** | Network logs, WiFi connection events, VPN configs, /proc/net data |
| **Outputs** | Network activity analysis with IP-to-location mapping |

**Analysis Points:**
```text
├── VPN connection history and VPN app detection
├── DNS query cache analysis
├── Network usage per app (which apps contacted which IPs)
├── Proxy configuration detection
├── Tor browser detection
├── WiFi connection event log with timestamps
├── IP address history and geolocation
├── Mobile network handover data
├── Nearby WiFi/Bluetooth device scanning logs
├── Airplane mode toggle patterns
└── Network-based location correlation
```

**HAC'KP Alignment:** Maps to Source Correlation (03), Activity Pattern Analysis (05)

---

### Agent 40: App Behavior Intelligence Agent

| Property | Value |
|----------|-------|
| **ID** | 40 |
| **Responsibility** | Analyzes app behavior patterns — background activity, inter-app communication, data sharing |
| **Model Type** | Deterministic analysis + LLM interpretation (Tier 2) |
| **Model** | `nvidia/nemotron-3-nano-30b-a3b` |
| **NIM Endpoint** | `/v1/chat/completions` |
| **Inputs** | App usage stats, network logs, permission changes, app databases |
| **Outputs** | App behavior analysis with suspicious patterns |

**Analysis Points:**
```text
├── App communication patterns (which apps communicate with each other)
├── Background service analysis (persistent background apps)
├── Data sharing between apps
├── App installation timeline correlation
├── Side-loaded APK detection
├── Hidden app detection (disabled apps, work profile apps)
├── App update pattern analysis
├── Permission change history
└── Accessibility service usage by apps
```

**HAC'KP Alignment:** Maps to Activity Pattern Analysis (05), Threat Identification (02)

---

## Layer H: Financial, Specialized & External Intelligence

### Agent 41: Financial Forensics Agent

| Property | Value |
|----------|-------|
| **ID** | 41 |
| **Responsibility** | Analyzes financial transaction data — UPI payments, banking apps, digital wallets, money transfer patterns |
| **Model Type** | Text LLM + deterministic parsing (Tier 2) |
| **Model** | `nvidia/nemotron-3-nano-30b-a3b` |
| **NIM Endpoint** | `/v1/chat/completions` |
| **Inputs** | Payment app databases (Google Pay, PhonePe, Paytm, BHIM), banking apps |
| **Outputs** | Financial transaction records with pattern analysis |

**Data Analyzed:**
```text
├── UPI transaction history
├── Banking app transactions
├── Payment recipient analysis
├── Money transfer patterns
├── Transaction amounts and frequency
├── Receipt/invoice OCR
├── Cryptocurrency wallet data (if present)
├── In-app purchase records
└── Digital wallet balances
```

**HAC'KP Alignment:** Maps to Intelligence Fusion (12), Source Correlation (03), Contextual Extraction (04)

**Kerala/India Context:** UPI-based payments are ubiquitous. Financial patterns are a critical investigative signal.

---

### Agent 42: Deleted Data Recovery Agent

| Property | Value |
|----------|-------|
| **ID** | 42 |
| **Responsibility** | Recovers and analyzes deleted data remnants — WAL/journal files, thumbnail caches, database free pages |
| **Model Type** | Deterministic forensic tools (no LLM) |
| **Tools** | SQLite recovery tools, file carving, WAL parsers, `strings` on free pages |
| **Inputs** | SQLite WAL/journal files, thumbnail caches, unallocated space |
| **Outputs** | Recovered data fragments with confidence scores |

**Recovery Sources:**
```text
├── SQLite WAL (Write-Ahead Log) analysis
├── SQLite journal file analysis
├── Database free page scanning
├── Thumbnail cache analysis (deleted photos leave thumbnails)
├── Recycle bin / trash analysis
├── Google Photos trash (/sdcard/DCIM/.trashed/)
├── WhatsApp deleted items
├── Recently deleted media
├── Database vacuum detection
└── Deleted contact/message recovery
```

**HAC'KP Alignment:** Maps to Content Analysis (01), Threat Identification (02), Intelligent Retrieval (09)

---

### Agent 43: APK Analysis Agent

| Property | Value |
|----------|-------|
| **ID** | 43 |
| **Responsibility** | Analyzes installed APK files for suspicious characteristics, malware indicators, and code patterns |
| **Model Type** | Deterministic analysis tools + LLM interpretation (Tier 2) |
| **Model** | `nvidia/nemotron-3-nano-30b-a3b` |
| **NIM Endpoint** | `/v1/chat/completions` |
| **Inputs** | APK files from sideloaded apps, extracted package data |
| **Outputs** | APK analysis with risk indicators |

**Analysis Points:**
```text
├── APK manifest analysis for suspicious permissions
├── Code obfuscation detection
├── Known malware signature matching
├── Embedded URL/key extraction
├── Certificate analysis
├── Native library analysis
├── Sideloaded APK risk assessment
├── App behavior classification
└── Permission-to-function mismatch detection
```

**HAC'KP Alignment:** Maps to Threat Identification (02), Content Analysis (01)

---

### Agent 44: Voice Assistant Intelligence Agent

| Property | Value |
|----------|-------|
| **ID** | 44 |
| **Responsibility** | Analyzes voice assistant data — Google Assistant commands, voice search history, smart home interactions |
| **Model Type** | Text LLM + deterministic parsing (Tier 2) |
| **Model** | `nvidia/nemotron-3-nano-30b-a3b` |
| **NIM Endpoint** | `/v1/chat/completions` |
| **Inputs** | Google Assistant databases, voice activity logs, smart home data |
| **Outputs** | Voice interaction records with temporal analysis |

**Data Analyzed:**
```text
├── Google Assistant voice command history
├── Voice search history
├── Smart home device control logs
├── Transcribed voice commands with timestamps
├── Alexa app interaction logs (if present)
└── Voice-triggered automation events
```

**HAC'KP Alignment:** Maps to Activity Pattern Analysis (05), Contextual Extraction (04)

---

### Agent 45: External Data Request Agent

| Property | Value |
|----------|-------|
| **ID** | 45 |
| **Responsibility** | Generates formal data requests to external providers (Google, Meta, telecoms, banks, ISPs) — produces draft emails with legal formatting that the investigator reviews, approves, and sends. Tracks pending requests and received responses. |
| **Model Type** | Strong reasoning LLM (Tier 1) for request drafting + deterministic tracking |
| **Model** | `nvidia/llama-3.1-nemotron-ultra-253b-v1` |
| **NIM Endpoint** | `/v1/chat/completions` |
| **Inputs** | Investigation context, evidence gaps, entity identifiers (phone numbers, email addresses, account IDs), case metadata |
| **Outputs** | Draft formal request emails, request tracking status, received data intake |

**Why This Agent Exists:**

The Android ingestor can only extract data physically present on the device. Many critical evidence types live on provider servers and require formal legal requests:

```text
WHAT THE DEVICE HAS          WHAT THE PROVIDER HAS
─────────────────────        ──────────────────────
Local SMS/MMS                 Full message history (deleted too)
Local call logs               Complete CDR (Call Detail Records)
WiFi connection history       IP assignment logs
Browser history (local)       Server-side search history
App databases (local)         Cloud backup contents
Photos (local)                Google Photos full library
Email (cached)                Complete email archive
 Contacts (local)             Full contact sync history
 Location (EXIF)              Google Location History
                             YouTube watch history
                             Drive file access logs
                             Play Store install history
                             Firebase cloud messages
                             Chrome sync data
                             Gmail headers (IP, relay)
```

**This agent bridges the gap between on-device evidence and server-side evidence.**

---

**How It Works:**

```
Decision Agent identifies evidence gap
        │
        ▼
External Data Request Agent (45)
        │
        ├── Analyzes what data is needed
        ├── Identifies the correct provider
        ├── Selects appropriate legal template
        ├── Generates draft request email
        │
        ▼
   HUMAN REVIEW
        │
   ┌────┴────┐
   │         │
  APPROVE   REJECT
   │         │
   ▼         ▼
 SEND      MODIFY
   │       (regenerate)
   ▼
 TRACK REQUEST
   │
   ▼
 RECEIVE + INTAKE RESPONSE
```

---

**Provider Request Templates:**

### 1. Google (Gmail, Drive, Location, YouTube, Play Store)

**Email To:** legal-requests@google.com or via [Google Law Enforcement Portal](https://support.google.com/transparencyreport/answer/9713961)

**Required Information:**
```text
Subject: Law Enforcement Data Request — [Case Number]

To: Google LLC, Legal Process Department
From: [Investigating Agency]
Case Number: [HAC'KP-2026-XXX]
Requesting Agency: [Agency Name]
Requesting Officer: [Officer Name + Badge ID]
Legal Authority: [Court Order / Subpoena / Warrant]

REQUESTED DATA:

1. Gmail Data
   - Account: [target@gmail.com]
   - Date Range: [Start] to [End]
   - Requested: Full email content, headers, attachments, contacts

2. Google Drive
   - Account: [target@gmail.com]
   - Requested: File listing, shared files, revision history

3. Google Location History
   - Account: [target@gmail.com]
   - Date Range: [Start] to [End]
   - Requested: Full location history with coordinates and timestamps

4. YouTube
   - Account: [target@gmail.com]
   - Requested: Watch history, search history, comments, subscriptions

5. Google Play Store
   - Account: [target@gmail.com]
   - Requested: App install history, purchase history

6. Google Contacts
   - Account: [target@gmail.com]
   - Requested: Full contact list with sync history

7. Firebase Cloud Messages
   - Account: [target@gmail.com]
   - Date Range: [Start] to [End]
   - Requested: Push notification content and metadata

RESPONSE DEADLINE: [Date]
URGENCY: [High / Standard]
```

### 2. Meta (Facebook, Instagram, Messenger)

**Email To:** legal@fb.com or via [Meta Law Enforcement Portal](https://www.facebook.com/safety/groups/law/enforcement/)

**Requested Data:**
```text
1. Facebook
   - Profile: [profile URL or ID]
   - Requested: Messages, posts, photos, videos, friend list, groups, pages liked, check-ins, events

2. Instagram
   - Profile: [username or profile URL]
   - Requested: DMs, posts, stories, reels, saved posts, followed accounts, location tags

3. Messenger
   - Account: [associated email/phone]
   - Requested: Full message history, group chats, media, read receipts

4. WhatsApp (Business Data)
   - Phone: [+91XXXXXXXXXX]
   - Requested: Account registration data, IP logs, backup metadata (NOT message content — end-to-end encrypted)
```

### 3. Telecom Provider (Jio, Airtel, BSNL, Vi)

**Email To:** [provider]-legal@domain.com or physical submission

**Requested Data:**
```text
1. Call Detail Records (CDR)
   - Number: [+91XXXXXXXXXX]
   - Date Range: [Start] to [End]
   - Requested: Incoming/outgoing calls, duration, cell tower location, IMEI/IMSI

2. SMS Records
   - Number: [+91XXXXXXXXXX]
   - Date Range: [Start] to [End]
   - Requested: SMS content, sender/receiver, timestamps

3. IP Assignment Logs
   - Number: [+91XXXXXXXXXX]
   - Date Range: [Start] to [End]
   - Requested: Dynamic IP addresses assigned to the subscriber

4. Cell Tower Data
   - Number: [+91XXXXXXXXXX]
   - Date Range: [Start] to [End]
   - Requested: Location tracking via cell tower triangulation

5. Subscriber Information
   - Number: [+91XXXXXXXXXX]
   - Requested: KYC details, SIM activation date, linked numbers
```

### 4. Banks (SBI, HDFC, ICICI, etc.)

**Requested Data:**
```text
1. Account Details
   - Account Number: [XXXXXXXXXXXX]
   - Requested: Account holder name, opening date, KYC documents

2. Transaction History
   - Account Number: [XXXXXXXXXXXX]
   - Date Range: [Start] to [End]
   - Requested: All transactions with counterparty details, amounts, timestamps

3. UPI Transaction Logs
   - UPI ID: [xxxx@bank]
   - Date Range: [Start] to [End]
   - Requested: All UPI transactions with recipient details

4. Card Transactions
   - Card Number: [last 4 digits]
   - Date Range: [Start] to [End]
   - Requested: All POS/online transactions with merchant details
```

### 5. Internet Service Provider (BSNL, Airtel Fiber, JioFiber)

**Requested Data:**
```text
1. IP Assignment Logs
   - Subscriber ID: [XXXXXXXX]
   - Date Range: [Start] to [End]
   - Requested: Dynamic IP addresses assigned with timestamps

2. Browsing Metadata (if retained)
   - Subscriber ID: [XXXXXXXX]
   - Date Range: [Start] to [End]
   - Requested: DNS queries, connection logs (NOT content)

3. Account Details
   - Subscriber ID: [XXXXXXXX]
   - Requested: Account holder details, installation address, plan details
```

---

**Provider Contact Database (built into agent):**

```python
PROVIDERS = {
    "google": {
        "name": "Google LLC",
        "email": "legal-requests@google.com",
        "portal": "https://support.google.com/transparencyreport/answer/9713961",
        "response_time": "7-14 days",
        "legal_requirements": "Court order or subpoena",
        "data_types": ["gmail", "drive", "location", "youtube", "play_store", "contacts", "firebase"]
    },
    "meta": {
        "name": "Meta Platforms Inc.",
        "email": "legal@fb.com",
        "portal": "https://www.facebook.com/safety/groups/law/enforcement/",
        "response_time": "7-14 days",
        "legal_requirements": "Court order or subpoena",
        "data_types": ["facebook", "instagram", "messenger", "whatsapp_metadata"]
    },
    "jio": {
        "name": "Reliance Jio Infocomm Limited",
        "email": "legal.jio@ril.com",
        "portal": "Physical submission to local circle office",
        "response_time": "14-30 days",
        "legal_requirements": "Court order under Section 91 CrPC / Section 5 of Indian Telegraph Act",
        "data_types": ["cdr", "sms", "ip_logs", "cell_tower", "subscriber_info"]
    },
    "airtel": {
        "name": "Bharti Airtel Limited",
        "email": "legal@airtel.com",
        "portal": "Physical submission",
        "response_time": "14-30 days",
        "legal_requirements": "Court order",
        "data_types": ["cdr", "sms", "ip_logs", "cell_tower", "subscriber_info"]
    },
    "bsnl": {
        "name": "Bharat Sanchar Nigam Limited",
        "email": "pg-legal@bsnl.co.in",
        "portal": "Physical submission to BSNL exchange",
        "response_time": "14-30 days",
        "legal_requirements": "Court order",
        "data_types": ["cdr", "sms", "ip_logs", "cell_tower", "subscriber_info"]
    },
    "sbi": {
        "name": "State Bank of India",
        "email": "[branch-specific]",
        "portal": "Physical submission to branch",
        "response_time": "7-14 days",
        "legal_requirements": "Court order under Section 91 CrPC",
        "data_types": ["account_details", "transactions", "upi", "card_transactions"]
    },
    "hdfc": {
        "name": "HDFC Bank Limited",
        "email": "[branch-specific]",
        "portal": "Physical submission",
        "response_time": "7-14 days",
        "legal_requirements": "Court order",
        "data_types": ["account_details", "transactions", "upi", "card_transactions"]
    },
    "telegram": {
        "name": "Telegram FZ-LLC",
        "email": "abuse@telegram.org",
        "portal": "https://telegra.ph/How-to-get-your-data-on-Telegram-05-19",
        "response_time": "Varies",
        "legal_requirements": "Court order (limited data retention)",
        "data_types": ["ip_logs", "phone_number", "registration_data"]
    },
    "discord": {
        "name": "Discord Inc.",
        "email": "lawenforcement@discord.com",
        "portal": "https://dis.gd/request",
        "response_time": "7-14 days",
        "legal_requirements": "Court order or subpoena",
        "data_types": ["messages", "voice_logs", "account_data"]
    }
}
```

---

**Request Tracking Schema:**

```json
{
  "request_id": "REQ-001",
  "case_id": "INV-2026-001",
  "provider": "google",
  "data_types": ["gmail", "location", "youtube"],
  "target_accounts": ["target@gmail.com"],
  "date_range": {
    "start": "2026-01-01",
    "end": "2026-07-29"
  },
  "status": "DRAFT",
  "draft_email": "Subject: Law Enforcement Data Request — HAC'KP-2026-001\n\nTo: Google LLC...",
  "approved_by": null,
  "approved_at": null,
  "sent_at": null,
  "response_received_at": null,
  "response_files": [],
  "legal_authority": "Court Order No. XXXX",
  "urgency": "HIGH",
  "created_at": "2026-07-29T15:00:00Z"
}
```

---

**Status Workflow:**

```text
DRAFT → PENDING_APPROVAL → APPROVED → SENT → AWAITING_RESPONSE → RECEIVED → INTAKE_COMPLETE
  │                           │                                           │
  └── REJECTED (regenerate)   └── REVISED (resubmit)                     └── PARTIAL (follow up)
```

---

**HAC'KP Alignment:** Maps to Intelligent Retrieval (09), Source Correlation (03), Intelligence Fusion (12)

**Important Notes:**
- This agent NEVER sends requests without human approval
- All requests require legal authority reference (court order, subpoena, warrant)
- The agent generates the draft — the investigator reviews, modifies if needed, and sends
- Request tracking is maintained in the case database
- When responses arrive, they are ingested into the evidence package and analyzed by other agents
- This bridges the critical gap between on-device evidence and server-side evidence

---

## Model Tiers (NVIDIA NIM API)

All models are open-source and accessible via the [NVIDIA NIM API](https://build.nvidia.com/nim). No proprietary model dependencies.

| Tier | Model | NIM Endpoint | Use Cases |
|------|-------|-------------|-----------|
| **Tier 1: Strong Reasoning** | `nvidia/llama-3.1-nemotron-ultra-253b-v1` | `/v1/chat/completions` | Decision Agent, Cross Correlation, Intelligence Fusion, Report, Conversation Analysis |
| **Tier 1: Reasoning** | `nvidia/nemotron-3-super-120b-a12b` | `/v1/chat/completions` | Planner, Verification, Messaging Apps, Risk, Agent 30 |
| **Tier 1: Efficient Reasoning** | `nvidia/llama-3.3-nemotron-super-49b-v1.5` | `/v1/chat/completions` | Alternate reasoning |
| **Tier 2: Fast Analysis** | `nvidia/nemotron-3-nano-30b-a3b` | `/v1/chat/completions` | Entity Extraction, Browser, SMS, App Intel, Location, Timeline, Security, Network, Financial, APK, Voice, Language |
| **Tier 2: Edge/Lightweight** | `nvidia/nvidia-nemotron-nano-9b-v2` | `/v1/chat/completions` | Agent Router, quick classifiers |
| **Tier 3: Vision-Language** | `nvidia/llama-4-maverick-17b-128e-instruct` | `/v1/chat/completions` | Image Forensics, Video Analysis |
| **Tier 3: Vision** | `nvidia/nemotron-nano-12b-v2-vl` | `/v1/chat/completions` | Multi-image/video, OCR cleanup |
| **Tier 3: Omni-Modal** | `nvidia/nemotron-3-nano-omni-30b-a3b-reasoning` | `/v1/chat/completions` | Synthetic Media Detection |
| **Tier 4: Embeddings** | `nvidia/llama-nemotron-embed-1b-v2` | `/v1/embeddings` | Semantic search, RAG, entity resolution, 26 languages |
| **Tier 4: Embeddings** | `nvidia/nv-embedqa-e5-v5` | `/v1/embeddings` | QA retrieval, evidence search |
| **Tier 4: Reranking** | `nvidia/llama-nemotron-rerank-1b-v2` | `/v1/ranking` | Evidence relevance scoring |
| **Tier 5: ASR** | Whisper Large V3 (NIM) | `/v1/audio/transcriptions` | Multilingual transcription |
| **Tier 5: ASR** | `nvidia/parakeet-tdt-0.6b-v3` | `/v1/audio/transcriptions` | Fast English transcription |
| **Tier 5: Diarization** | pyannote Community-1 | NIM Speech endpoint | Speaker diarization |
| **Tier 6: OCR** | `nvidia/nemotron-ocr-v1` | Vision API | Multilingual text extraction |
| **Tier 6: Document Parse** | `nvidia/nemotron-parse` | Vision API | Document structure analysis |
| **Tier 6: Content Safety** | `nvidia/nemotron-3-content-safety` | Classification | Unsafe content detection |
| **Tier 6: PII Detection** | `nvidia/gliner-pii` | NER API | Personal identifiable information extraction |

### Agent Distribution by Model Type

| Agent Type | Count | Models Used |
|------------|------:|-------------|
| Strong reasoning LLM | ~10 | nemotron-ultra-253b, nemotron-3-super-120b |
| Fast/cheap LLM | ~12 | nemotron-3-nano-30b, nemotron-nano-9b |
| Multimodal models | ~4 | llama-4-maverick, nemotron-nano-12b-v2-vl, nemotron-3-nano-omni |
| Embedding/Rerank | ~3 | llama-nemotron-embed, nv-embedqa, llama-nemotron-rerank |
| Audio models | ~3 | Whisper V3, parakeet, pyannote |
| Specialized (OCR/Safety) | ~3 | nemotron-ocr, nemotron-parse, nemotron-3-content-safety |
| ML/statistical models | ~5 | Custom (anomaly detection, entity resolution) |
| Deterministic forensic services | ~5 | ExifTool, FFmpeg, file carving, WAL parsers |
| **Total** | **45** | |

---

## Database Architecture

### Five Storage Layers

```text
                     CASE
                      │
          ┌───────────┼────────────┐
          │           │            │
          ▼           ▼            ▼

      PostgreSQL    Neo4j        Qdrant
          │           │            │
      Structured    Relations    Semantic
        facts         Graph      retrieval

                      │
                      ▼
                   Redis
                 Caching + Job Queue

                      +
               Object Storage
                      │
          ┌───────────┼────────────┐
          │           │            │
          ▼           ▼            ▼
     Original    Images/Video  Documents
      Evidence    /Audio
```

### PostgreSQL Schema

```sql
-- Core tables
CREATE TABLE cases (
    id UUID PRIMARY KEY,
    title TEXT,
    status TEXT,
    created_at TIMESTAMP,
    updated_at TIMESTAMP
);

CREATE TABLE devices (
    id UUID PRIMARY KEY,
    case_id UUID REFERENCES cases(id),
    manufacturer TEXT,
    model TEXT,
    android_version TEXT,
    timezone TEXT,
    locale TEXT
);

CREATE TABLE artifacts (
    id UUID PRIMARY KEY,
    device_id UUID REFERENCES devices(id),
    type TEXT,
    source_path TEXT,
    hash_sha256 TEXT,
    ingested_at TIMESTAMP
);

CREATE TABLE messages (
    id UUID PRIMARY KEY,
    artifact_id UUID REFERENCES artifacts(id),
    type TEXT,
    sender TEXT,
    receiver TEXT,
    content TEXT,
    timestamp TIMESTAMP,
    has_url BOOLEAN,
    has_attachment BOOLEAN
);

CREATE TABLE calls (
    id UUID PRIMARY KEY,
    artifact_id UUID REFERENCES artifacts(id),
    phone_number TEXT,
    direction TEXT,
    duration_seconds INTEGER,
    timestamp TIMESTAMP
);

CREATE TABLE contacts (
    id UUID PRIMARY KEY,
    artifact_id UUID REFERENCES artifacts(id),
    name TEXT,
    phone_numbers TEXT[],
    emails TEXT[],
    accounts JSONB
);

CREATE TABLE files (
    id UUID PRIMARY KEY,
    artifact_id UUID REFERENCES artifacts(id),
    path TEXT,
    name TEXT,
    mime_type TEXT,
    size_bytes BIGINT,
    hash_sha256 TEXT,
    metadata JSONB
);

CREATE TABLE locations (
    id UUID PRIMARY KEY,
    entity_id UUID,
    latitude DECIMAL,
    longitude DECIMAL,
    altitude DECIMAL,
    timestamp TIMESTAMP,
    source TEXT
);

CREATE TABLE findings (
    id UUID PRIMARY KEY,
    case_id UUID REFERENCES cases(id),
    agent_id INTEGER,
    finding_type TEXT,
    description TEXT,
    confidence DECIMAL,
    evidence_ids UUID[],
    created_at TIMESTAMP
);

CREATE TABLE agent_runs (
    id UUID PRIMARY KEY,
    case_id UUID REFERENCES cases(id),
    agent_id INTEGER,
    status TEXT,
    started_at TIMESTAMP,
    completed_at TIMESTAMP,
    input_summary TEXT,
    output_summary TEXT
);

CREATE TABLE confidence_scores (
    id UUID PRIMARY KEY,
    finding_id UUID REFERENCES findings(id),
    score DECIMAL,
    method TEXT,
    model_version TEXT,
    calculated_at TIMESTAMP
);

CREATE TABLE evidence_references (
    id UUID PRIMARY KEY,
    finding_id UUID REFERENCES findings(id),
    evidence_id UUID,
    source_path TEXT,
    relevance TEXT
);

-- NEW: Email messages
CREATE TABLE email_messages (
    id UUID PRIMARY KEY,
    artifact_id UUID REFERENCES artifacts(id),
    thread_id TEXT,
    sender TEXT,
    recipients TEXT[],
    subject TEXT,
    body TEXT,
    timestamp TIMESTAMP,
    has_attachment BOOLEAN,
    attachment_paths TEXT[],
    headers JSONB
);

-- NEW: Financial transactions
CREATE TABLE financial_transactions (
    id UUID PRIMARY KEY,
    artifact_id UUID REFERENCES artifacts(id),
    app_name TEXT,
    transaction_type TEXT,
    amount DECIMAL,
    currency TEXT,
    sender_account TEXT,
    recipient_account TEXT,
    recipient_name TEXT,
    timestamp TIMESTAMP,
    upi_id TEXT,
    reference_number TEXT,
    status TEXT
);

-- NEW: Network events
CREATE TABLE network_events (
    id UUID PRIMARY KEY,
    artifact_id UUID REFERENCES artifacts(id),
    event_type TEXT,
    interface TEXT,
    ip_address TEXT,
    port INTEGER,
    protocol TEXT,
    destination TEXT,
    timestamp TIMESTAMP,
    app_package TEXT
);

-- NEW: Audit log (chain of custody)
CREATE TABLE audit_log (
    id UUID PRIMARY KEY,
    case_id UUID REFERENCES cases(id),
    action TEXT,
    agent_id INTEGER,
    evidence_id UUID,
    user_id TEXT,
    timestamp TIMESTAMP,
    details JSONB
);

-- NEW: External data requests
CREATE TABLE external_data_requests (
    id UUID PRIMARY KEY,
    case_id UUID REFERENCES cases(id),
    provider TEXT,
    data_types TEXT[],
    target_accounts TEXT[],
    date_range_start DATE,
    date_range_end DATE,
    status TEXT, -- DRAFT, PENDING_APPROVAL, APPROVED, SENT, AWAITING_RESPONSE, RECEIVED, INTAKE_COMPLETE
    draft_email TEXT,
    approved_by TEXT,
    approved_at TIMESTAMP,
    sent_at TIMESTAMP,
    response_received_at TIMESTAMP,
    response_files TEXT[],
    legal_authority TEXT,
    urgency TEXT,
    created_at TIMESTAMP,
    updated_at TIMESTAMP
);
```

### Neo4j Graph Schema

```cypher
// Node labels
(:Person {id, name, confidence})
(:Phone {id, number, carrier})
(:Email {id, address})
(:Username {id, value, platform})
(:Device {id, manufacturer, model})
(:App {id, package_name, name})
(:File {id, name, path, hash})
(:Message {id, content, timestamp})
(:Location {id, latitude, longitude, name})
(:Account {id, platform, identifier})
(:Organization {id, name})
(:Transaction {id, amount, timestamp, type})
(:NetworkEvent {id, ip, port, timestamp})

// Relationship types
(:Person)-[:OWNS]->(:Device)
(:Person)-[:USES]->(:App)
(:Person)-[:CONTACTED {timestamp, method}]->(:Person)
(:Person)-[:SENT {timestamp}]->(:Message)
(:Device)-[:CONTAINS]->(:File)
(:File)-[:CREATED_AT]->(:Location)
(:Message)-[:SENT_FROM]->(:Location)
(:Person)-[:HAS_ACCOUNT]->(:Account)
(:Account)-[:BELONGS_TO]->(:App)
(:Person)-[:SENT {timestamp}]->(:Transaction)
(:Device)-[:CONNECTED_TO {timestamp}]->(:NetworkEvent)
(:App)-[:COMMUNICATES_WITH]->(:App)
```

### Qdrant Collections

```python
# llama-nemotron-embed-1b-v2 produces 2048-dimensional vectors
collections = {
    "messages": {
        "vector_size": 2048,
        "distance": "Cosine",
        "payload_fields": ["sender", "receiver", "timestamp", "type"]
    },
    "documents": {
        "vector_size": 2048,
        "distance": "Cosine",
        "payload_fields": ["filename", "mime_type", "hash"]
    },
    "ocr_results": {
        "vector_size": 2048,
        "distance": "Cosine",
        "payload_fields": ["source_image", "timestamp"]
    },
    "transcripts": {
        "vector_size": 2048,
        "distance": "Cosine",
        "payload_fields": ["source_audio", "speaker", "timestamp"]
    },
    "browser_content": {
        "vector_size": 2048,
        "distance": "Cosine",
        "payload_fields": ["url", "title", "timestamp"]
    },
    "agent_findings": {
        "vector_size": 2048,
        "distance": "Cosine",
        "payload_fields": ["agent_id", "finding_type", "confidence"]
    },
    "email_content": {
        "vector_size": 2048,
        "distance": "Cosine",
        "payload_fields": ["sender", "recipients", "subject", "timestamp"]
    },
    "financial_descriptions": {
        "vector_size": 2048,
        "distance": "Cosine",
        "payload_fields": ["app_name", "recipient", "amount", "timestamp"]
    }
}
```

---

## Evidence Normalization Pipeline

### Don't Let Every Agent Read evidence.json

Instead:

```
evidence.zip
      ↓
EXTRACTION + NORMALIZATION
      ↓
CASE/UCO-like internal schema
      ↓
 ┌────┼────┐
 ↓    ↓    ↓
SQL Graph Vector
```

Then agents ask the **Evidence Context Agent (4)**.

**Why:** Better accuracy, reduced token cost, proper evidence provenance.

### CASE/UCO Alignment

CASE (Cyber-investigation Act Schema for sharing Evidence) was designed to represent and exchange cyber-investigation information while preserving traceability from analysis results back to source evidence and investigative actions.

Internal schema maps to:
- Case
- Entity (Person, Device, Account, etc.)
- Evidence (File, Message, etc.)
- Action (Agent run, investigation step)
- Finding (Agent output, correlation)
- Relationship (Entity connections)

---

## Investigation Flow

### Iterative Investigation Process

```
Question
   ↓
Decision Agent (1)
   ↓
Create Investigation Plan (2)
   ↓
Route to Required Agents (3)
   ↓
Retrieve Relevant Evidence (4)
   ↓
Run Specialist Agents (7-45)
   ↓
Review Findings
   ↓
"Do I have enough evidence?"
   │
   ├── NO
   │    ↓
   │ Identify missing information
   │    ↓
   │ Select additional agents
   │    ↓
   │ New evidence retrieval
   │    ↓
   │ Re-evaluate
   │
   └── YES
        ↓
   Verification Agent (6)
        ↓
   Intelligence Fusion (36)
        ↓
   Report Generation (37)
        ↓
   Human Review
        ↓
   Final Report
```

This is **agentic investigation** — not a one-shot query. The Decision Agent iterates until sufficient evidence exists.

### Provenance-Grounded Analysis

Following emerging research on provenance-grounded, multi-agent forensic analysis:
- Agents retrieve evidence
- Refine hypotheses
- Verify supporting evidence
- Produce traceable summaries
- Never allow an LLM to freely infer conclusions

---

## Agent Output Contract

Every agent output must include:

```json
{
  "finding_id": "F-219",
  "agent_id": 19,
  "agent_name": "Image Forensics Agent",
  "evidence_ids": ["E-331", "E-414", "E-882"],
  "source_paths": [
    "evidence/files/dcim/Camera/IMG_20260729.jpg",
    "evidence/files/app_media/whatsapp/WhatsApp Images/IMG-2026-WA0012.jpg"
  ],
  "confidence": 0.87,
  "method": "multimodal_analysis",
  "model_version": "nvidia/llama-4-maverick-17b-128e-instruct",
  "timestamp": "2026-07-29T14:30:00Z",
  "limitations": [
    "Low resolution image",
    "Partial EXIF data"
  ],
  "finding": {
    "type": "image_analysis",
    "description": "Image contains landmark matching...",
    "details": {}
  }
}
```

**Required Fields:**
- `finding_id` — unique identifier
- `agent_id` — which agent produced this
- `evidence_ids[]` — source evidence references
- `source_paths[]` — file paths in evidence store
- `confidence` — 0.0 to 1.0
- `method` — how the finding was produced
- `model_version` — which model version was used
- `timestamp` — when the finding was produced
- `limitations` — known constraints

This gives the Verification Agent something concrete to check and supports the human oversight HAC'KP explicitly expects.

---

## Frontend Capabilities

### Investigation Dashboard

```text
╔══════════════════════════════════════════════════════╗
║          ACPIA — INVESTIGATION                      ║
╠══════════════════════════════════════════════════════╣

Investigation progress                          73%

✓ Device Intelligence
✓ Metadata Forensics
✓ Message Analysis
✓ Image Analysis
✓ Email Analysis
✓ Entity Extraction
✓ Financial Analysis
● Cross-Source Correlation
● Timeline Reconstruction
○ Intelligence Fusion
○ Verification
○ Report Generation


ACTIVE AGENTS

Cross-Correlation Agent (32)
███████████████████░ 91%

Timeline Agent (33)
█████████████░░░░░░ 68%

Location Intelligence (27)
████████████████████ Complete


Entities discovered            47
Relationships                 138
Events                         294
High-priority leads              6
Evidence items cited            83
Email threads analyzed           12
Financial transactions          234

                 [View Investigation Graph]
```

### Frontend Communication

The frontend receives status events from the Decision Layer, not specialist-agent endpoints.

**Events Stream:**
```json
{
  "type": "investigation_progress",
  "progress": 0.73,
  "active_agents": [
    {"agent_id": 32, "name": "Cross-Source Correlation", "progress": 0.91},
    {"agent_id": 33, "name": "Timeline Reconstruction", "progress": 0.68}
  ],
  "stats": {
    "entities_discovered": 47,
    "relationships": 138,
    "events": 294,
    "high_priority_leads": 6,
    "evidence_items_cited": 83
  }
}
```

---

## NVIDIA NIM API Configuration

### Base URL

```python
NIM_BASE_URL = "https://integrate.api.nvidia.com/v1"
```

### Authentication

```python
import os

NIM_API_KEY = os.environ.get("NVIDIA_NIM_API_KEY")

headers = {
    "Authorization": f"Bearer {NIM_API_KEY}",
    "Content-Type": "application/json"
}
```

### Model Endpoint Map

```python
NIM_MODELS = {
    # Tier 1 — Strong Reasoning
    "decision": "nvidia/llama-3.1-nemotron-ultra-253b-v1",
    "planner": "nvidia/nemotron-3-super-120b-a12b",
    "verification": "nvidia/nemotron-3-super-120b-a12b",
    "conversation": "nvidia/llama-3.1-nemotron-ultra-253b-v1",
    "cross_correlation": "nvidia/llama-3.1-nemotron-ultra-253b-v1",
    "fusion": "nvidia/llama-3.1-nemotron-ultra-253b-v1",
    "report": "nvidia/llama-3.1-nemotron-ultra-253b-v1",
    "risk": "nvidia/nemotron-3-super-120b-a12b",
    "messaging_apps": "nvidia/nemotron-3-super-120b-a12b",

    # Tier 2 — Fast Analysis
    "router": "nvidia/nvidia-nemotron-nano-9b-v2",
    "app_intel": "nvidia/nemotron-3-nano-30b-a3b",
    "sms_mms": "nvidia/nemotron-3-nano-30b-a3b",
    "email": "nvidia/nemotron-3-nano-30b-a3b",
    "browser": "nvidia/nemotron-3-nano-30b-a3b",
    "entity_extraction": "nvidia/nemotron-3-nano-30b-a3b",
    "language": "nvidia/nemotron-3-nano-30b-a3b",
    "timeline": "nvidia/nemotron-3-nano-30b-a3b",
    "location": "nvidia/nemotron-3-nano-30b-a3b",
    "search_intent": "nvidia/nemotron-3-nano-30b-a3b",
    "activity_patterns": "nvidia/nemotron-3-nano-30b-a3b",
    "anomaly": "nvidia/nemotron-3-nano-30b-a3b",
    "file_system": "nvidia/nemotron-3-nano-30b-a3b",
    "relationship_graph": "nvidia/nemotron-3-nano-30b-a3b",
    "security": "nvidia/nemotron-3-nano-30b-a3b",
    "network": "nvidia/nemotron-3-nano-30b-a3b",
    "app_behavior": "nvidia/nemotron-3-nano-30b-a3b",
    "financial": "nvidia/nemotron-3-nano-30b-a3b",
    "apk_analysis": "nvidia/nemotron-3-nano-30b-a3b",
    "voice_assistant": "nvidia/nemotron-3-nano-30b-a3b",
    "external_data_request": "nvidia/llama-3.1-nemotron-ultra-253b-v1",

    # Tier 3 — Vision/Multimodal
    "image_forensics": "nvidia/llama-4-maverick-17b-128e-instruct",
    "video_intel": "nvidia/llama-4-maverick-17b-128e-instruct",
    "synthetic_media": "nvidia/nemotron-3-nano-omni-30b-a3b-reasoning",
    "ocr_cleanup": "nvidia/nemotron-nano-12b-v2-vl",

    # Tier 4 — Embeddings / Reranking
    "embed": "nvidia/llama-nemotron-embed-1b-v2",
    "embed_qa": "nvidia/nv-embedqa-e5-v5",
    "rerank": "nvidia/llama-nemotron-rerank-1b-v2",
    "rerank_vl": "nvidia/llama-nemotron-rerank-vl-1b-v2",

    # Tier 5 — Audio
    "asr_whisper": "whisper-large-v3",
    "asr_parakeet": "nvidia/parakeet-tdt-0.6b-v3",
    "diarization": "pyannote/speaker-diarization-community-1",

    # Tier 6 — Specialized
    "ocr": "nvidia/nemotron-ocr-v1",
    "doc_parse": "nvidia/nemotron-parse",
    "content_safety": "nvidia/nemotron-3-content-safety",
    "pii_detection": "nvidia/gliner-pii",
}
```

### LLM Call Pattern

```python
import httpx

async def nim_chat(model: str, messages: list, temperature: float = 0.1, max_tokens: int = 4096) -> dict:
    async with httpx.AsyncClient() as client:
        response = await client.post(
            f"{NIM_BASE_URL}/chat/completions",
            headers=headers,
            json={
                "model": model,
                "messages": messages,
                "temperature": temperature,
                "max_tokens": max_tokens,
                "top_p": 0.9,
            },
            timeout=120.0
        )
        return response.json()
```

### Embedding Call Pattern

```python
async def nim_embed(model: str, texts: list[str]) -> list[list[float]]:
    async with httpx.AsyncClient() as client:
        response = await client.post(
            f"{NIM_BASE_URL}/embeddings",
            headers=headers,
            json={
                "model": model,
                "input": texts,
                "encoding_format": "float",
            },
            timeout=60.0
        )
        return [item["embedding"] for item in response.json()["data"]]
```

### Reranking Call Pattern

```python
async def nim_rerank(model: str, query: str, documents: list[str], top_n: int = 10) -> list[dict]:
    async with httpx.AsyncClient() as client:
        response = await client.post(
            f"{NIM_BASE_URL}/ranking",
            headers=headers,
            json={
                "model": model,
                "query": {"text": query},
                "documents": [{"text": doc} for doc in documents],
                "top_n": top_n,
            },
            timeout=60.0
        )
        return response.json()["rankings"]
```

### Speech NIM (Self-Hosted)

```bash
# Whisper Large V3
docker run -it --gpus all \
  -p 8080:8080 \
  -e NIM_TAGS_SELECTOR="asr" \
  nvcr.io/nvidia/nim/whisper:latest

# Parakeet TDT 0.6B
docker run -it --gpus all \
  -p 8080:8080 \
  nvcr.io/nvidia/nim/parakeet-tdt-0.6b-v3:latest
```

---

## References

1. HAC'KP 2026 Problem Statement — https://dev.hackp.kerala.gov.in/problem-statement/
2. NIST Guidelines on Mobile Device Forensics — https://www.nist.gov/publications/guidelines-mobile-device-forensics
3. LangChain Subagents Documentation — https://docs.langchain.com/oss/python/langchain/multi-agent/subagents
4. Project VIC VICS Data Model — https://www.projectvic.org/vics-data-model
5. NVIDIA NIM API Models — https://build.nvidia.com/nim
6. NVIDIA NIM LLM API Reference — https://docs.api.nvidia.com/nim/re/reference/llm-apis
7. NVIDIA NIM Speech — Whisper & Parakeet — https://docs.nvidia.com/nim/speech/26.05.0/reference/support-matrix/index.html
8. SWGDE Best Practices for Mobile Device Forensic Analysis — https://www.swgde.org/documents/published-complete-listing/20-f-005-swgde-best-practices-for-mobile-device-forensic-analysis/
9. CASE Ontology — https://caseontology.org/
10. Qdrant Hybrid Search — https://qdrant.tech/documentation/search/text-search/hybrid-search/
11. Evaluating Reliability of Digital Forensic Evidence Discovered by LLM — https://arxiv.org/abs/2602.20202
12. Nemotron Ultra 253B — https://build.nvidia.com/nvidia/llama-3.1-nemotron-ultra-253b-v1
13. Nemotron 3 Super 120B — https://build.nvidia.com/nvidia/nemotron-3-super-120b-a12b
14. Nemotron 3 Nano 30B — https://build.nvidia.com/nvidia/nemotron-3-nano-30b-a3b
15. Llama 4 Maverick — https://build.nvidia.com/meta/llama-4-maverick-17b-128e-instruct
16. Nemotron Nano 12B V2 VL — https://build.nvidia.com/nvidia/nemotron-nano-12b-v2-vl
17. Nemotron OCR — https://build.nvidia.com/nvidia/nemotron-ocr-v1
18. Llama Nemotron Embed — https://build.nvidia.com/nvidia/llama-nemotron-embed-1b-v2
