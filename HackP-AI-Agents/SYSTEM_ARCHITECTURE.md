# ACPIA - AI Powered Child Protection Investigation Architecture
## System Overview

ACPIA (AI Powered Child Protection Investigation Architecture) is a multi-agent AI system designed to analyze digital evidence from mobile devices in child protection investigations. The system processes device dumps through a pipeline of 45 specialized AI agents that extract entities, relationships, and insights to build a comprehensive case picture.

### Core Components

1. **Agent Framework** - 45 specialized AI agents organized in a 7-step pipeline
2. **Multi-Database Storage** - 6 databases each optimized for specific data types
3. **NVIDIA NIM Integration** - Access to enterprise AI models through NVIDIA's inference microservices
4. **Evidence Processing Pipeline** - Sequential and parallel agent execution
5. **Investigation Management** - Case tracking, evidence management, and reporting

### Data Flow
```
Device Evidence → 
[Hash Verification] → 
[Foundational Analysis (19 agents)] → 
[Communication & Audio (8 agents)] → 
[Entity Pipeline (3 agents: Extraction → Resolution → Graph)] → 
[Pattern Detection (3 agents)] → 
[Risk & Reporting (3 agents)] → 
[External Requests Draft] → 
[Investigation Report]
```

## Key Databases and Their Purposes

### 1. PostgreSQL (Primary Data Store)
- Investigations, tasks, audit logs
- ACID compliance for critical investigation data
- Schema: investigations, agent_tasks, evidence_files, audit_log

### 2. MongoDB (Flexible Findings Storage)
- Per-agent findings with schema flexibility
- Stores raw agent outputs, evidence references
- Collections: investigation_{ID}__agent_{ID}_findings

### 3. Neo4j (Entity Relationship Graph)
- **PRIMARY FOCUS OF RECENT ENHANCEMENTS**
- Entity extraction, resolution, and relationship mapping
- Implements CASE/UCO ontology for digital forensics
- Enables complex relationship queries for investigation insights

### 4. Qdrant (Vector Embeddings)
- Semantic search capabilities
- Embedding storage for text, audio, image similarity
- Enables "find similar content" investigations

### 5. Redis (Real-time Operations)
- Session state, caching, pub/sub
- Real-time progress updates via WebSocket
- Temporary processing state

### 6. MinIO (Object Storage)
- Evidence file storage (S3-compatible)
- Presigned URLs for secure file access
- Chain of custody preservation

## Neo4j Graph Enhancement (ADR-007)

### Problem Statement
Prior to enhancement, the Neo4j graph contained:
- Meaningless "CO_OCCURRED" relationships creating dense, uninterpretable cliques
- Generic "Entity" labels providing no semantic context
- No investigative metadata explaining why relationships existed
- Investigators couldn't derive actionable insights from the graph

### Solution Implemented
Replaced the meaningless relationship model with a semantic, evidence-based graph:

#### Node Types (Labels)
| Label | Represents | Key Properties |
|-------|------------|----------------|
| **Person** | Identified individuals | name, contact_info, extraction_evidence |
| **Phone** | Telephone numbers | number, carrier, extraction_evidence |
| **App** | Mobile applications | package_name, version, extraction_evidence |
| **URL** | Web addresses | domain, protocol, extraction_evidence |
| **Location** | Geographic coordinates | latitude, longitude, accuracy, extraction_evidence |
| **Entity** | Generic fallback (minimized use) | type, description, extraction_evidence |

#### Relationship Types (Semantic Edges)
| Type | Meaning | Typical Confidence | Evidence Source |
|------|---------|-------------------|-----------------|
| **HAS_PHONE** | Person owns/uses phone number | 0.90-0.98 | Contact matching (name/number) |
| **USES_APP** | Person has app installed | 0.70-0.85 | Device app inventory (Agent 8) |
| **AT_LOCATION** | Person was at GPS location | 0.75-0.90 | Location data extraction (Agent 10) |
| **CONTACTED** | Phone A communicated with Phone B | 0.80-0.95 | Call/SMS logs (Agent 13) |
| **RELATED_TO** | Items share ecosystem/category | 0.55-0.75 | App/URL categorization (Agents 25,40) |

#### Investigative Metadata (Stored on All Nodes & Relationships)
- **extraction_evidence**: How the data was obtained (e.g., "Extracted from contacts.db")
- **extraction_confidence**: Confidence in the extraction (0.0-1.0)
- **source_agent**: Which agent discovered/created this (e.g., 14 for Contact Intel)
- **source_agent_name**: Human-readable agent name (e.g., "Contact Intelligence")
- **entity_description**: Human-readable explanation (e.g., "Person: John Smith — extracted from device contacts")
- **evidence_type**: Category of evidence (e.g., "contact_matching", "gps_extraction")
- **created_at**: Timestamp of creation

### Example Investigative Queries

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

### Before/After Comparison

**Before Enhancement:**
```
(Susan)-[:RELATES_TO {type:'CO_OCCURRED'}]->(S}]->(Chris)
(Susan)-[:RELATES_TO {type:'CO_OCCURRED'}]->(123 Main St)
(Susan)-[:RELATES_TO {type:'CO_OCCURRED'}]->(com.whatsapp)
(Susan)-[:RELATES_TO {type:'CO_OCCURRED'}]->(+15551234567)
... (28 total meaningless relationships)
```

**After Enhancement:**
```
(Susan:Person {name:'Susan Jones', extraction_evidence:'From device contacts'})
  -[:HAS_PHONE {confidence:0.96, evidence:'Contact name/number match'}]->(+15551234567:Phone)
  -[:USES_APP {confidence:0.78, evidence:'Found in app inventory'}]->(com.whatsapp:App)
  -[:USES_APP {confidence:0.72, evidence:'Found in app inventory'}]->(com.instagram.android:App)
  -[:AT_LOCATION {confidence:0.85, evidence:'GPS from location service'}]->(34.0522,-118.2437:Location)
  -[:HAS_PHONE {confidence:0.94, evidence:'Contact name/number match'}]->(+15559876543:Phone)
  -[:HAS_PHONE {confidence:0.92, evidence:'Contact name/number match'}]->(+15555555555:Phone)
  +15551234567 -[:CONTACTED {confidence:0.88, evidence:'Call log shows communication'}]->+15559877654
  com.whatsapp -[:RELATED_TO {confidence:0.65, evidence:'Both Meta/Facebook ecosystem'}]->com.instagram.android
```

## Agent Framework Details

### Agent Categories

#### Foundational Analysis (Steps 1-2)
- **Hash Verification** (Agent 11): File integrity validation
- **File System Analysis** (Agents 7-10, 18-21, 24-27, 38-43): Artifact extraction
- **Device Profiling** (Agent 12): Hardware/OS characterization

#### Communication & Audio (Step 3)
- **Contact Intelligence** (Agent 14): Address book analysis
- **Communication Analysis** (Agents 15-17): Messaging/call log analysis
- **Audio Processing** (Agents 22-23, 28, 44): Voice memo/call analysis

#### Entity Pipeline (Step 4 - Sequential)
- **Entity Extraction** (Agent 29): NER for people, phones, apps, locations
- **Entity Resolution** (Agent 30): Deduplication and canonicalization
- **Relationship Graph** (Agent 31 - ENHANCED): Semantic graph construction (See ADR-007)

#### Pattern Detection (Step 5 - Parallel)
- **Anomaly Detection** (Agent 32): Unusual behavior patterns
- **Temporal Analysis** (Agent 33): Time-based activity patterns
- **Network Analysis** (Agent 34): Communication network mapping

#### Risk & Reporting (Step 6 - Parallel)
- **Risk Assessment** (Agent 35): Threat level evaluation
- **Evidence Correlation** (Agent 36): Cross-finding validation
- **Report Generation** (Agent 37): Narrative report compilation

#### External Requests (Step 7)
- **Legal Process Generator** (Agent 45): Draft subpoenas/warrants (requires human approval)

### Agent Communication Pattern
All agents receive an `AgentContext` containing:
- `investigation_id`: Current case identifier
- `evidence_path`: Location of device dump
- `nim_client`: Configured NVIDIA NIM client
- `data_access`: Unified interface to all 6 databases
- `previous_findings`: Results from prior agents
- `extra_prompt`: Dynamic instructions from Chief Agent

### Finding Schema Standardization
All agents return findings with:
- `finding_id`: Unique identifier (F-{agent_id}-{uuid})
- `confidence`: 0.0-1.0 confidence score
- `evidence_ids`: References to supporting evidence
- `limitations`: Known constraints or assumptions
- `model_version`: Specific NIM model used
- `data`: Domain-specific findings in structured format

## NVIDIA NIM Integration

### Model Tiering System
| Tier | Use Case | Examples | Cost Range |
|------|----------|----------|------------|
| **Reasoning** (super) | Complex analysis, decision making | nemotron-3-super | $0.003-0.005/1k tokens |
| **Fast** (nano_tiny) | High-volume, simple tasks | nemotron-3-nano | $0.0002-0.0004/1k tokens |
| **Multimodal** (vision) | Image/video analysis | neva-22b | $0.005-0.008/1k tokens |
| **Embedding** | Semantic search, similarity | nemotron-embed | $0.0001-0.0003/1k tokens |
| **Audio** | Speech processing | nemotron-audio | $0.002-0.004/1k tokens |
| **Specialized** | Domain-specific tasks | Custom fine-tuned | Variable |

### API Key Management
- Tier-based API key rotation for rate limit avoidance
- Environment variable configuration:
  ```
  NIM_API_KEY=default_key
  NIM_API_KEY_REASONING=reasoning_tier_key
  NIM_API_KEY_FAST=fast_tier_key
  NIM_API_KEY_MULTIMODAL=multimodal_tier_key
  NIM_API_KEY_EMBEDDING=embedding_tier_key
  NIM_API_KEY_AUDIO=audio_tier_key
  NIM_API_KEY_SPECIALIZED=specialized_tier_key
  ```

## Installation & Deployment

### Prerequisites
- Docker Engine 24.0+
- Docker Compose v2+
- Python 3.11+ (for local development)
- 8GB+ RAM recommended

### Local Development Setup
```bash
# Clone repository
git clone https://github.com/anomalyco/opencode.git
cd opencode

# Copy environment template
cp .env.example .env

# Edit .env with your NVIDIA NIM API keys
# Get keys at: https://build.nvidia.com/nim

# Start all services
docker-compose up -d

# Verify services are running
docker-compose ps

# Access API at http://localhost:8000
# Access Neo4j Browser at http://localhost:7474 (username: neo4j, password: acpia_secret)
```

### Production Deployment Considerations
1. **Security** (Post-MVP):
   - Implement JWT/OAuth2 authentication
   - Add role-based access control (RBAC)
   - Enable TLS encryption for all services
   - Implement audit logging for all data access

2. **Scaling**:
   - Kubernetes orchestration
   - Database read replicas
   - Redis clustering
   - MinIO distributed mode

3. **Monitoring**:
   - Prometheus + Grafana for metrics
   - ELK stack for log aggregation
   - Health check endpoints
   - Alerting on system anomalies

## API Endpoints

### Investigations
- `GET /investigations` - List all investigations
- `POST /investigations` - Create new investigation
- `GET /investigations/{id}` - Get investigation details
- `POST /investigations/{id}/cancel` - Cancel investigation

### Evidence
- `POST /investigations/{id}/evidence` - Upload evidence file
- `GET /investigations/{id}/evidence/{file_id}` - Get evidence metadata
- `GET /evidence/{file_id}/download` - Download evidence file (presigned URL)

### Agents
- `GET /agents` - List all available agents
- `GET /agents/{id}` - Get agent details and capabilities
- `POST /investigations/{id}/run` - Start investigation pipeline

### Graph (Neo4j)
- `GET /investigations/{id}/graph` - Get full investigation graph
- `GET /investigations/{id}/graph/nodes/{node_id}` - Get specific node details
- `GET /investigations/{id}/graph/relationships/{rel_id}` - Get specific relationship details

## Data Models

### Investigation
```json
{
  "id": "INV-A1B2C3D4E5F6",
  "title": "Investigation Title",
  "description": "Case description",
  "victim_age": 15,
  "primary_language": "en",
  "suspect_count": 2,
  "status": "active",
  "created_at": "2026-08-01T10:30:00Z",
  "updated_at": "2026-08-01T10:35:00Z"
}
```

### Agent Finding
```json
{
  "finding_id": "F-29-8f3e1d2c",
  "agent_id": 29,
  "agent_name": "Entity Extraction",
  "finding_type": "entity_extraction",
  "title": "Extracted 12 persons, 8 phones, 5 apps, 3 locations",
  "confidence": 0.87,
  "data": {
    "persons": [...],
    "phones": [...],
    "apps": [...],
    "locations": [...]
  },
  "evidence_ids": ["ev_abc123", "ev_def456"],
  "limitations": "Only analyzed SMS.db and contacts.db",
  "model_version": "nemotron-3-super-120b-a12b",
  "created_at": "2026-08-01T10:32:15Z"
}
```

### Neo4j Node (Person Example)
```json
{
  "id": "Jane_Smith",
  "labels": ["Person"],
  "properties": {
    "name": "Jane Smith",
    "investigation_id": "INV-A1B2C3D4E5F6",
    "source_agent": 14,
    "source_agent_name": "Contact Intelligence",
    "extraction_evidence": "Extracted from device contacts (AddressBook.sqlitedb)",
    "extraction_confidence": 0.94,
    "entity_description": "Person: Jane Smith — extracted from device contacts",
    "created_at": "2026-08-01T10:32:15Z"
  }
}
```

### Neo4j Relationship (HAS_PHONE Example)
```json
{
  "id": "rel_7f3a9b2c",
  "type": "HAS_PHONE",
  "start": {"id": "Jane_Smith", "labels": ["Person"]},
  "end": {"id": "+15551234567", "labels": ["Phone"]},
  "properties": {
    "confidence": 0.96,
    "evidence": "Phone number '+15551234567' associated with contact name 'Jane Smith'",
    "evidence_type": "contact_matching",
    "description": "Person owns/uses this phone number",
    "source_agent": 14,
    "source_agent_name": "Contact Intelligence",
    "investigation_id": "INV-A1B2C3D4E5F6",
    "created_at": "2026-08-01T10:32:15Z"
  }
}
```

## Development Guidelines

### Adding New Agents
1. Inherit from `BaseAgent` or `SimpleAnalysisAgent`
2. Implement `run(context: AgentContext) -> AgentFinding`
3. Register with `@register_agent` decorator
4. Add to appropriate pipeline step in orchestrator
5. Write unit tests covering success/failure cases
6. Update agent documentation

### Database Schema Changes
1. Create migration scripts
2. Update corresponding DAO/repository classes
3. Modify service layer if needed
4. Update Pydantic models
5. Test with both existing and new data

### NIM Model Integration
1. Determine appropriate tier for your use case
2. Add API key to .env template if new tier
3. Update NIM client configuration
4. Implement proper error handling for rate limits
5. Log token usage for cost monitoring

## Troubleshooting

### Common Issues
1. **Neo4j Connection Failures**
   - Check Neo4j container is running: `docker ps | grep neo4j`
   - Verify credentials in .env: `NEO4J_USER` and `NEO4J_PASSWORD`
   - Ensure bolt port is exposed: `bolt://localhost:7687`

2. **NIM API Errors**
   - Validate API keys in .env
   - Check rate limit headers in responses
   - Ensure model name matches NIM catalog
   - Monitor token usage to avoid unexpected costs

3. **Database Migration Issues**
   - Run migrations manually: `docker-compose exec api python manage.py migrate`
   - Check database container logs: `docker-compose logs db`
   - Verify volume mounts for data persistence

4. **Agent Processing Failures**
   - Check agent logs: `docker-compose logs api`
   - Verify input data format matches expectations
   - Test agent in isolation with sample data
   - Check NIM model availability and permissions

### Performance Optimization
1. **Indexing** (Neo4j):
   - Ensure all `:label {id: $id}` constraints exist
   - Add composite indexes for frequent query patterns
   - Monitor query performance with `EXPLAIN`

2. **Caching** (Redis):
   - Cache frequent NIM responses
   - Cache investigation metadata
   - Use appropriate TTL values

3. **Batch Processing**:
   - Group similar NIM requests
   - Use asynchronous processing where possible
   - Implement request queuing for burst traffic

## Security Considerations

### Current State (MVP/Hackathon)
- API key-based authentication (basic)
- CORS restricted to configured origins
- Input validation on all endpoints
- No SQL/noSQL/Cypher injection (parameterized queries)
- Passwords/secrets not hardcoded (environment variables)

### Production Recommendations
1. **Authentication**: Implement JWT/OAuth2 with refresh tokens
2. **Authorization**: Role-based access control (investigator, admin, auditor)
3. **Encryption**: TLS 1.3 for all service-to-service communication
4. **Secrets Management**: HashiCorp Vault or AWS Secrets Manager
5. **Audit Logging**: Immutable log of all data access and modifications
6. **Vulnerability Scanning**: Regular dependency scanning (Dependabot/Snyk)
7. **Penetration Testing**: Annual third-party security assessment

## Monitoring & Observability

### Metrics to Track
- **Investigation Throughput**: Investigations completed/hour
- **Agent Success Rate**: Percentage of agents completing successfully
- **Average Processing Time**: End-to-end investigation duration
- **Error Rates**: By agent, by database, by NIM tier
- **Resource Utilization**: CPU, memory, disk, network per container
- **Cost Tracking**: NIM token usage by tier and investigation

### Health Checks
- `/health` - Overall system status
- `/health/db` - Database connectivity
- `/health/nim` - NIM API availability
- `/health/queue` - Message queue depth
- `/health/workers` - Active processing agents

### Logging Structure
```json
{
  "timestamp": "2026-08-01T10:30:00Z",
  "level": "INFO",
  "service": "api",
  "component": "agent_orchestrator",
  "investigation_id": "INV-A1B2C3D4E5F6",
  "agent_id": 31,
  "message": "Started entity relationship graph construction",
  "trace_id": "abc-123-def-456"
}
```

## Glossary

- **NIM**: NVIDIA Inference Microservices - Enterprise AI model serving platform
- **CASE/UCO**: Cyber Attack Standardization / Unified Cyber Ontology - Standard for cyber investigation data
- **Entity Extraction**: Identifying persons, phones, locations, etc. in text/data
- **Entity Resolution**: Determining when two references refer to the same real-world object
- **Relationship Graph**: Nodes (entities) connected by edges (relationships)
- **Confidence Score**: Statistical measure of correctness (0.0 = uncertain, 1.0 = certain)
- **Evidence Chain**: Documentation showing how data was collected and preserved
- **False Positive**: Incorrectly identified entity/relationship
- **False Negative**: Missed entity/relationship that should have been identified

## Future Roadmap

### Phase 1 (Immediate)
- [x] Neo4j graph enhancement with semantic relationships (ADR-007)
- [ ] Agent 31 (Relationship Graph) production hardening
- [ ] Investigative query templates for common use cases
- [ ] Graph visualization integration in frontend

### Phase 2 (Short-term)
- [ ] Android evidence collector application
- [ ] Web-based investigation dashboard
- [ ] Case management and collaboration features
- [ ] Export to standard formats (PDF, CSV, JSON-LD)

### Phase 3 (Long-term)
- [ ] Machine learning for anomaly detection in behavior patterns
- [ ] Predictive analytics for risk escalation
- [ ] Multi-jurisdiction case sharing (with proper controls)
- [ ] Integration with law enforcement case management systems

---

## Decision Summary

This document captures the key architectural decisions that shaped ACPIA, with particular emphasis on the recent Neo4j graph enhancement (ADR-007):

1. **Technology Stack (ADR-001)**: Python/FastAPI with 6 specialized databases for optimal performance
2. **Agent Design (ADR-002)**: 45 specialized agents with standardized findings and base classes to reduce duplication
3. **Database Strategy (ADR-003)**: Polyglot persistence matching each database to its optimal use case
4. **NVIDIA NIM Integration (ADR-004)**: Tiered API key system for cost isolation and model specialization
5. **Pipeline Design (ADR-005)**: 7-step process balancing parallelism with dependencies
6. **Security Model (ADR-006)**: Foundation for secure operations with production hardening recommendations
7. **Neo4j Graph Enhancement (ADR-007)**: Transformed meaningless relationship clumps into investigative intelligence with semantic relationships and rich metadata

The system is designed to transform raw device data into actionable investigative leads while maintaining a clear audit trail of how each conclusion was reached—critical for legal proceedings in child protection cases.

*Document last updated: 2026-08-01*
*Version: 1.2.0 (includes ADR-007)*