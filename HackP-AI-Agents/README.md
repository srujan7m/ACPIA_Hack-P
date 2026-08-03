# ACPIA: AI Powered Child Protection Investigation Architecture

## Overview

ACPIA (AI Powered Child Protection Investigation Architecture) is a multi-agent AI system designed to analyze digital evidence from mobile devices in child protection investigations. The system processes device dumps through a pipeline of 45 specialized AI agents that extract entities, relationships, and insights to build a comprehensive case picture.

## Key Features

- **45 Specialized AI Agents**: Organized in a 7-stage pipeline for parallel and sequential processing
- **Multi-Database Storage**: 
  - PostgreSQL: Investigations, tasks, audit logs
  - MongoDB: Agent findings (schema-flexible)
  - **Neo4j**: Entity relationship graph with semantic relationships (enhanced per ADR-007)
  - Qdrant: Vector embeddings for semantic search
  - Redis: State, caching, pub/sub
  - MinIO: Evidence file storage (S3-compatible)
- **NVIDIA NIM Integration**: Access to enterprise AI models through NVIDIA's inference microservices
- **7-Stage Processing Pipeline**: 
  1. Hash Verification
  2. Foundational Analysis (19 agents)
  3. Communication & Audio (8 agents)
  4. Entity Pipeline (3 agents: Extraction → Resolution → Graph)
  5. Pattern Detection (3 agents)
  6. Risk & Reporting (3 agents)
  7. External Requests Draft (1 agent, requires human approval)
- **Enhanced Neo4j Graph**: 
  - Replaced meaningless co-occurrence relationships with 5 semantic types:
    - `HAS_PHONE`: Person owns/uses phone number
    - `USES_APP`: Person has application installed
    - `AT_LOCATION`: Person was at GPS coordinates
    - `CONTACTED`: Phone communicated with another phone
    - `RELATED_TO`: Entities share ecosystem/category
  - Rich metadata on nodes/relationships for investigative transparency

## Architecture Documents

- [System Architecture Overview](SYSTEM_ARCHITECTURE.md)
- [AI Platform Detailed Architecture](AI_PLATFORM_ARCHITECTURE.md)
- [Decision Log](HackP/Decision-Log.md) (includes ADR-001 through ADR-007)

## Getting Started

### Prerequisites

- Docker Engine 24.0+
- Docker Compose v2+
- Python 3.11+ (for local development)
- 8GB+ RAM recommended

### Local Development Setup

1. Clone the repository:
   ```bash
   git clone https://github.com/anomalyco/opencode.git
   cd opencode
   ```

2. Copy the environment template:
   ```bash
   cp .env.example .env
   ```

3. Edit `.env` with your NVIDIA NIM API keys (get at https://build.nvidia.com/nim):
   ```env
   NIM_API_KEY=your_default_key
   NIM_API_KEY_REASONING=your_reasoning_tier_key
   NIM_API_KEY_FAST=your_fast_tier_key
   NIM_API_KEY_MULTIMODAL=your_multimodal_tier_key
   NIM_API_KEY_EMBEDDING=your_embedding_tier_key
   NIM_API_KEY_AUDIO=your_audio_tier_key
   NIM_API_KEY_SPECIALIZED=your_specialized_tier_key
   ```

4. Start all services:
   ```bash
   docker-compose up -d
   ```

5. Verify services are running:
   ```bash
   docker-compose ps
   ```

6. Access the API at http://localhost:8000
   Access Neo4j Browser at http://localhost:7474 (username: `neo4j`, password: `acpia_secret`)

### Running an Investigation

1. Prepare your evidence as a ZIP file (should contain a `manifest.json` as per the system expectations)
2. Upload evidence via the API:
   ```bash
   curl -X 'POST' \
     'http://localhost:8000/api/investigations/{id}/evidence' \
     -H 'accept: application/json' \
     -H 'Content-Type: multipart/form-data' \
     -F 'file=@/path/to/evidence.zip'
   ```
3. Start the investigation pipeline:
   ```bash
   curl -X 'POST' \
     'http://localhost:8000/api/investigations/{id}/run' \
     -H 'accept: application/json'
   ```
4. Monitor progress via WebSocket at `ws://localhost:8000/ws` or check the API for status.

## Usage

### API Endpoints

- **Investigations**: 
  - `GET /investigations` - List all investigations
  - `POST /investigations` - Create new investigation
  - `GET /investigations/{id}` - Get investigation details
  - `POST /investigations/{id}/cancel` - Cancel investigation

- **Evidence**:
  - `POST /investigations/{id}/evidence` - Upload evidence file
  - `GET /investigations/{id}/evidence/{file_id}` - Get evidence metadata
  - `GET /evidence/{file_id}/download` - Download evidence file (presigned URL)

- **Agents**:
  - `GET /agents` - List all available agents
  - `GET /agents/{id}` - Get agent details and capabilities
  - `POST /investigations/{id}/run` - Start investigation pipeline

- **Graph (Neo4j)**:
  - `GET /investigations/{id}/graph` - Get full investigation graph
  - `GET /investigations/{id}/graph/nodes/{node_id}` - Get specific node details
  - `GET /investigations/{id}/graph/relationships/{rel_id}` - Get specific relationship details

## Example Investigative Queries (Neo4j)

After running an investigation, you can query the Neo4j graph for actionable insights:

```cypher
// Find who owns a specific phone number
MATCH (p:Person)-[:HAS_PHONE]->(ph:Phone {id: '+15551234567'})
RETURN p.name AS owner, ph.confidence AS confidence

// See all apps used by a person of interest
MATCH (p:Person {name: 'John Smith'})-[:USES_APP]->(a:App)
RETURN a.name AS app, r.confidence AS confidence, r.evidence AS evidence

// Map someone's movements over time
MATCH (p:Person {name: 'Jane Doe'})-[:AT_LOCATION]->(l:Location)
RETURN p.name AS person, 
       collect({lat: split(l.id,',')[0], lng: split(l.id,',')[1], confidence: r.confidence}) AS locations

// Find communication networks
MATCH (p1:Phone)-[r:CONTACTED]->(p2:Phone)
WHERE p1.id STARTS WITH '+1555' OR p2.id STARTS WITH '+1555'
RETURN p1.id AS caller, p2.id AS recipient, r.confidence AS confidence

// Discover app ecosystems
MATCH (a1:App)-[:RELATED_TO]->(a2:App)
WHERE a1.name CONTAINS 'google' OR a2.name CONTAINS 'google'
RETURN a1.name AS app1, a2.name AS app2, r.evidence AS evidence
```

## Contributing

Please read [CONTRIBUTING.md](CONTRIBUTING.md) for details on our code of conduct and the process for submitting pull requests.

## License

This project is licensed under the MIT License - see the [LICENSE](LICENSE) file for details.

## Acknowledgments

- NVIDIA for providing NVIDIA NIM API access
- The HAC'KP 2026 hackathon organizers
- All contributors to the open-source components used in this project

---
*Last updated: 2026-08-01*