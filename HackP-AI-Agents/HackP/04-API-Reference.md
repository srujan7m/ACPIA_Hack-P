# API Reference

> REST API endpoints for ACPIA AI Platform

## Base URL
```
http://localhost:8000/api
```

## Authentication
```
Header: X-API-Key: <your-api-key>
```
> Dev mode: No auth required if `API_KEY` not set

---

## Investigations

### List Investigations
```http
GET /api/investigations?limit=50
```

**Response:**
```json
{
  "investigations": [
    {
      "id": "INV-A1B2C3D4E5F6",
      "title": "Case #2024-001",
      "status": "completed",
      "created_at": "2026-07-30T10:00:00Z"
    }
  ]
}
```

### Create Investigation
```http
POST /api/investigations
Content-Type: application/json

{
  "title": "Case #2024-001",
  "description": "Child exploitation investigation",
  "victim_age": 14,
  "primary_language": "malayalam",
  "suspect_count": 2
}
```

**Response:**
```json
{
  "id": "INV-A1B2C3D4E5F6",
  "title": "Case #2024-001",
  "status": "created"
}
```

### Get Investigation
```http
GET /api/investigations/INV-A1B2C3D4E5F6
```

### Run Pipeline
```http
POST /api/investigations/INV-A1B2C3D4E5F6/run
```

**Response:**
```json
{
  "status": "started",
  "investigation_id": "INV-A1B2C3D4E5F6"
}
```

---

## Evidence

### Upload Evidence
```http
POST /api/evidence/upload
Content-Type: multipart/form-data

file: evidence.zip
```

**Response:**
```json
{
  "investigation_id": "INV-A1B2C3D4E5F6",
  "filename": "evidence.zip",
  "size": 1048576
}
```

### List Evidence Files
```http
GET /api/evidence/INV-A1B2C3D4E5F6/files
```

---

## Agents

### List All Agents
```http
GET /api/agents
```

### Get Agent Status
```http
GET /api/agents/12/status?inv_id=INV-A1B2C3D4E5F6
```

**Response:**
```json
{
  "agent_id": 12,
  "state": "running"
}
```

---

## Findings

### Get Findings
```http
GET /api/findings/INV-A1B2C3D4E5F6?agent_id=12&finding_type=sms_analysis&limit=100
```

### Get Single Finding
```http
GET /api/findings/INV-A1B2C3D4E5F6/F-12-A1B2C3D4
```

### Search Findings
```http
POST /api/findings/INV-A1B2C3D4E5F6/search
Content-Type: application/json

{
  "query": "suspicious contacts"
}
```

---

## Graph

### Get Entity Graph
```http
GET /api/graph/INV-A1B2C3D4E5F6
```

**Response:**
```json
{
  "nodes": [
    {
      "id": "person-1",
      "label": "Person",
      "properties": {"name": "John"}
    }
  ],
  "edges": [
    {
      "source": "person-1",
      "target": "phone-1",
      "type": "OWNS"
    }
  ],
  "node_count": 15,
  "edge_count": 23
}
```

---

## Pipeline

### Get Pipeline Progress
```http
GET /api/pipeline/INV-A1B2C3D4E5F6/progress
```

**Response:**
```json
{
  "step": 3,
  "total_steps": 7,
  "status": "running",
  "step_name": "Communication & Audio Analysis"
}
```

### Get Pipeline Tasks
```http
GET /api/pipeline/INV-A1B2C3D4E5F6/tasks
```

---

## WebSocket

### Connect
```javascript
const ws = new WebSocket('ws://localhost:8000/ws/INV-A1B2C3D4E5F6');
```

### Events Received
```json
{
  "type": "agent.completed",
  "investigation_id": "INV-A1B2C3D4E5F6",
  "agent_id": 12,
  "agent_name": "SMS Intelligence",
  "finding_id": "F-12-A1B2C3D4"
}
```

### Event Types
| Event | Description |
|-------|-------------|
| `pipeline.started` | Pipeline execution started |
| `pipeline.progress` | Step progress update |
| `pipeline.completed` | Pipeline finished |
| `pipeline.failed` | Pipeline error |
| `agent.started` | Agent started |
| `agent.completed` | Agent finished |
| `agent.failed` | Agent error |

---

## Error Responses

```json
{
  "detail": "Investigation not found"
}
```

| Status | Description |
|--------|-------------|
| 400 | Bad request / validation error |
| 401 | Invalid/missing API key |
| 404 | Resource not found |
| 413 | File too large |
| 500 | Internal server error |

---

*See also: [[04-API-Reference]]*
