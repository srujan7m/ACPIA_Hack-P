# ADR-002: Agent Design

## Status
**Accepted** — 2026-07-30

## Context
Need 45 specialized agents for different analysis tasks. Each agent must:
- Have a clear single responsibility
- Access relevant evidence files
- Use appropriate NIM model tier
- Output standardized findings

## Decision

### Agent Hierarchy
```
BaseAgent (abstract)
├── SimpleAnalysisAgent (template for common pattern)
│   └── 30+ agents using load → prompt → NIM → parse
└── SpecializedAgent (custom logic)
    ├── AudioTranscriptionAgent (audio processing)
    ├── ImageForensicsAgent (vision models)
    └── DataRequestsAgent (human approval)
```

### Agent Categories (by Pipeline Step)
| Step | Agents | Purpose |
|------|--------|---------|
| 1 | Agent 11 | Hash verification (gate) |
| 2 | 7-14, 18-21, 24-27, 38-43 | Foundational analysis (19 agents) |
| 3 | 13, 15-17, 22-23, 28, 44 | Communication & audio (8 agents) |
| 4 | 29-31 | Entity pipeline (sequential) |
| 5 | 32-34 | Pattern detection (parallel) |
| 6 | 35-37 | Risk & reporting (parallel) |
| 7 | 45 | External requests (draft only) |

### Agent Context Pattern
```python
AgentContext:
  - investigation_id: str
  - evidence_path: str
  - nim_client: NIMClient
  - data_access: DataAccessLayer
  - previous_findings: List[Dict]
  - extra_prompt: str  # Chief Agent injection
```

### Finding Schema
```python
AgentFinding:
  - finding_id: str  # F-{agent_id}-{uuid}
  - agent_id: int
  - agent_name: str
  - finding_type: str
  - title: str
  - confidence: float
  - data: Dict[str, Any]
  - evidence_ids: List[str]
  - source_paths: List[str]
  - limitations: str
  - model_version: str
  - created_at: str
```

## Consequences

### Positive
- SimpleAnalysisAgent reduces code duplication by 70%
- Standardized findings enable cross-agent correlation
- Chief Agent dynamic injection allows adaptive analysis

### Negative
- Some agents need custom run() logic
- Agent 45 requires human approval (not fully autonomous)

---

*Decision made by: HackP Team*
*Date: 2026-07-30*
