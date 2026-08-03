# Database Schema

> Schema definitions for all 6 databases

## PostgreSQL

### investigations
```sql
CREATE TABLE investigations (
    id TEXT PRIMARY KEY,                    -- INV-{12 hex chars}
    title TEXT NOT NULL,
    description TEXT,
    status TEXT DEFAULT 'created',         -- created|running|completed|failed
    evidence_hash TEXT,
    victim_age INTEGER,
    primary_language TEXT DEFAULT 'english',
    suspect_count INTEGER DEFAULT 0,
    risk_score INTEGER DEFAULT 0,
    created_at TIMESTAMP DEFAULT NOW(),
    updated_at TIMESTAMP DEFAULT NOW()
);
```

### agent_tasks
```sql
CREATE TABLE agent_tasks (
    id TEXT PRIMARY KEY,                    -- TASK-{inv_id}-{agent_id}-{uuid}
    investigation_id TEXT REFERENCES investigations(id),
    agent_id INTEGER NOT NULL,
    agent_name TEXT,
    state TEXT DEFAULT 'pending',          -- pending|running|completed|failed
    finding_id TEXT,
    started_at TIMESTAMP,
    completed_at TIMESTAMP,
    error_message TEXT,
    created_at TIMESTAMP DEFAULT NOW()
);
```

### cross_references
```sql
CREATE TABLE cross_references (
    id TEXT PRIMARY KEY,
    investigation_id TEXT REFERENCES investigations(id),
    from_finding_id TEXT NOT NULL,
    to_finding_id TEXT NOT NULL,
    relationship_type TEXT NOT NULL,
    confidence REAL DEFAULT 0.0,
    created_at TIMESTAMP DEFAULT NOW()
);
```

### audit_log
```sql
CREATE TABLE audit_log (
    id SERIAL PRIMARY KEY,
    investigation_id TEXT,
    action TEXT NOT NULL,
    actor TEXT NOT NULL,
    details JSONB,
    created_at TIMESTAMP DEFAULT NOW()
);
```

---

## MongoDB

### Database per Investigation
```
investigation_{INV_ID}/
├── device_profile      (Agent 7 findings)
├── app_intel           (Agent 8 findings)
├── file_system         (Agent 9 findings)
├── metadata_forensics  (Agent 10 findings)
├── sms_intel           (Agent 12 findings)
├── call_intel          (Agent 13 findings)
├── contacts_intel      (Agent 14 findings)
├── ... (40+ collections)
└── findings_index      (cross-agent index)
```

### Finding Document Schema
```json
{
  "_id": "ObjectId",
  "finding_id": "F-12-A1B2C3D4",
  "agent_id": 12,
  "agent_name": "SMS Intelligence",
  "investigation_id": "INV-A1B2C3D4E5F6",
  "finding_type": "sms_analysis",
  "title": "Analyzed 150 SMS messages",
  "description": "",
  "confidence": 0.85,
  "data": {
    "threat_level": "high",
    "suspicious_contacts": [...],
    "grooming_patterns": [...]
  },
  "evidence_ids": ["sms_messages.json"],
  "source_paths": ["sms/sms_messages.json"],
  "limitations": "",
  "model_version": "nvidia/nemotron-3-nano-30b-a3b",
  "method": "NIM nvidia/nemotron-3-nano-30b-a3b",
  "created_at": "2026-07-30T10:30:00Z"
}
```

### findings_index Schema
```json
{
  "finding_id": "F-12-A1B2C3D4",
  "agent_id": 12,
  "agent_name": "SMS Intelligence",
  "finding_type": "sms_analysis",
  "title": "Analyzed 150 SMS messages",
  "confidence": 0.85,
  "created_at": "2026-07-30T10:30:00Z",
  "investigation_id": "INV-A1B2C3D4E5F6"
}
```

---

## Neo4j

### Node Types (CASE/UCO Ontology)
```cypher
// Person
CREATE (p:Person {id: $id, name: $name, age: $age})

// Phone
CREATE (p:Phone {number: $number, carrier: $carrier})

// Email
CREATE (e:Email {address: $address, provider: $provider})

// Location
CREATE (l:Location {id: $id, lat: $lat, lon: $lon, name: $name})

// Device
CREATE (d:Device {id: $id, model: $model, os: $os})

// Account
CREATE (a:Account {id: $id, platform: $platform, username: $username})

// Message
CREATE (m:Message {id: $id, content: $content, timestamp: $timestamp})

// Call
CREATE (c:Call {id: $id, duration: $duration, timestamp: $timestamp})

// Organization
CREATE (o:Organization {id: $id, name: $name, type: $type})
```

### Relationship Types
```cypher
// Person owns Phone
MATCH (p:Person), (ph:Phone)
CREATE (p)-[:OWNS]->(ph)

// Person sent Message
MATCH (p:Person), (m:Message)
CREATE (p)-[:SENT {timestamp: $ts}]->(m)

// Phone received Call
MATCH (ph:Phone), (c:Call)
CREATE (ph)-[:RECEIVED {duration: $dur}]->(c)

// Generic relationship
MATCH (a), (b)
CREATE (a)-[:RELATES_TO {type: $type, confidence: $conf, evidence: $ev}]->(b)
```

### Constraints
```cypher
CREATE CONSTRAINT IF NOT EXISTS FOR (n:Person) REQUIRE n.id IS UNIQUE;
CREATE CONSTRAINT IF NOT EXISTS FOR (n:Phone) REQUIRE n.number IS UNIQUE;
CREATE CONSTRAINT IF NOT EXISTS FOR (n:Email) REQUIRE n.address IS UNIQUE;
CREATE CONSTRAINT IF NOT EXISTS FOR (n:Location) REQUIRE n.id IS UNIQUE;
CREATE CONSTRAINT IF NOT EXISTS FOR (n:Device) REQUIRE n.id IS UNIQUE;
CREATE CONSTRAINT IF NOT EXISTS FOR (n:Account) REQUIRE n.id IS UNIQUE;
CREATE CONSTRAINT IF NOT EXISTS FOR (n:Message) REQUIRE n.id IS UNIQUE;
CREATE CONSTRAINT IF NOT EXISTS FOR (n:Call) REQUIRE n.id IS UNIQUE;
```

---

## Qdrant

### Collection: agent_findings
```python
VectorParams(
    size=2048,  # nemotron-embed-1b-v2 dimensions
    distance=Distance.COSINE,
)
```

### Point Schema
```json
{
  "id": "F-12-A1B2C3D4",
  "vector": [0.1, 0.2, ...],  // 2048 dimensions
  "payload": {
    "agent_id": 12,
    "agent_name": "SMS Intelligence",
    "finding_type": "sms_analysis",
    "title": "Analyzed 150 SMS messages",
    "confidence": 0.85,
    "investigation_id": "INV-A1B2C3D4E5F6",
    "text_preview": "First 500 chars of finding text"
  }
}
```

---

## Redis

### Key Patterns
```
# Agent execution state
agent:{inv_id}:{agent_id}:state → "running" | "completed" | "failed"
TTL: 300 seconds

# Pipeline progress
pipeline:{inv_id}:progress → {"step": 2, "status": "running"}
TTL: 3600 seconds

# Distributed lock
lock:{investigation_id} → "1"
TTL: 600 seconds

# Partial results
partial:{inv_id}:{agent_id} → JSON
TTL: 600 seconds

# Cached findings
findings:{inv_id}:{agent_id} → JSON array
TTL: 60 seconds
```

### Pub/Sub Channels
```
pipeline:events → All pipeline/agent events
```

---

## MinIO

### Bucket Structure
```
acpia-evidence/
├── INV-A1B2C3D4E5F6/
│   ├── evidence.zip
│   ├── manifest.json
│   ├── contacts/
│   │   └── contacts.json
│   ├── sms/
│   │   └── sms_messages.json
│   ├── apps/
│   │   └── installed_packages.json
│   └── ...
└── INV-X9Y8Z7W6V5U4/
    └── ...
```

---

*See also: [[ADR-003-Database-Strategy]]*
