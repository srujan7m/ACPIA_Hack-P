# Pipeline Flow

> Detailed flow of the 7-step investigation pipeline

## Overview

```
┌─────────────────────────────────────────────────────────────────┐
│                    EVIDENCE UPLOAD                               │
│              evidence.zip + manifest.json                        │
└────────────────────────────┬────────────────────────────────────┘
                             │
                             ▼
┌─────────────────────────────────────────────────────────────────┐
│                   STEP 1: HASH VERIFICATION                      │
│                    Agent 11 (Sequential)                         │
│              Verify evidence integrity before analysis           │
└────────────────────────────┬────────────────────────────────────┘
                             │ ✅ PASS
                             ▼
┌─────────────────────────────────────────────────────────────────┐
│               STEP 2: FOUNDATIONAL ANALYSIS                      │
│                  19 Agents (Parallel)                            │
│  ┌─────────────────┬─────────────────┬─────────────────┐        │
│  │ Track A: Device │ Track B: Content│ Track C: Security│       │
│  │ Agents: 7,8,9,  │ Agents: 18,19,  │ Agents: 38,39,  │       │
│  │        10,12,14 │        20,21,   │        40,42,43 │       │
│  │                 │        24,25,   │                 │        │
│  │                 │        26,27    │                 │        │
│  └─────────────────┴─────────────────┴─────────────────┘        │
└────────────────────────────┬────────────────────────────────────┘
                             │
                             ▼
┌─────────────────────────────────────────────────────────────────┐
│           STEP 3: COMMUNICATION & AUDIO ANALYSIS                  │
│                  8 Agents (Parallel)                             │
│  ┌─────────────────┬─────────────────┬─────────────────┐        │
│  │ Track A: Comms  │ Track B: Audio  │ Track C: Activity│       │
│  │ Agents: 13,15,  │ Agents: 22,23,  │ Agent: 28       │       │
│  │        16,17    │        44       │                 │        │
│  └─────────────────┴─────────────────┴─────────────────┘        │
└────────────────────────────┬────────────────────────────────────┘
                             │
                             ▼
┌─────────────────────────────────────────────────────────────────┐
│                    STEP 4: ENTITY PIPELINE                       │
│                3 Agents (Sequential Chain)                       │
│                                                                  │
│        Agent 29 ──→ Agent 30 ──→ Agent 31                       │
│        Extract      Resolve      Build                          │
│        Entities     Links        Graph                          │
└────────────────────────────┬────────────────────────────────────┘
                             │
                             ▼
┌─────────────────────────────────────────────────────────────────┐
│                   STEP 5: PATTERN DETECTION                      │
│                  3 Agents (Parallel)                             │
│  ┌─────────────────┬─────────────────┬─────────────────┐        │
│  │ Cross-Correlate │ Timeline        │ Anomaly Detect  │       │
│  │ Agent: 32       │ Agent: 33       │ Agent: 34       │       │
│  └─────────────────┴─────────────────┴─────────────────┘        │
└────────────────────────────┬────────────────────────────────────┘
                             │
                             ▼
┌─────────────────────────────────────────────────────────────────┐
│                    STEP 6: RISK & REPORT                         │
│                  3 Agents (Parallel)                             │
│  ┌─────────────────┬─────────────────┬─────────────────┐        │
│  │ Risk Assessment │ Report Gaps     │ Generate Report │       │
│  │ Agent: 35       │ Agent: 36       │ Agent: 37       │       │
│  └─────────────────┴─────────────────┴─────────────────┘        │
└────────────────────────────┬────────────────────────────────────┘
                             │
                             ▼
┌─────────────────────────────────────────────────────────────────┐
│                  STEP 7: EXTERNAL REQUESTS                       │
│                  Agent 45 (Draft Only)                           │
│              Draft requests for human approval                   │
└─────────────────────────────────────────────────────────────────┘
```

## Timing

| Step | Agents | Mode | Time |
|------|--------|------|------|
| 1 | 1 | Sequential | ~30s |
| 2 | 19 | Parallel (8 concurrent) | ~2min |
| 3 | 8 | Parallel (8 concurrent) | ~1.5min |
| 4 | 3 | Sequential | ~1min |
| 5 | 3 | Parallel | ~1min |
| 6 | 3 | Parallel | ~1min |
| 7 | 1 | Draft | ~30s |
| **Total** | **38** | | **~6.5min** |

## Concurrency Control

```python
semaphore = asyncio.Semaphore(8)  # MAX_CONCURRENT_AGENTS

async def limited(coro):
    async with semaphore:
        return await coro

# Run up to 8 agents simultaneously
results = await asyncio.gather(
    *[limited(run_agent(a)) for a in agent_ids],
    return_exceptions=True,
)
```

## Data Flow Between Steps

```
Step 1 Output:
  → evidence_verified: bool
  
Step 2 Output:
  → device_findings, app_findings, file_findings, ...
  → sms_findings, call_findings, ...
  → security_findings, network_findings, ...

Step 3 Output:
  → conversation_findings, audio_findings, ...

Step 4 Input:
  → All previous findings
  
Step 4 Output:
  → entity_nodes, entity_relationships

Step 5 Input:
  → All findings + entities
  
Step 5 Output:
  → correlations, timeline, anomalies

Step 6 Input:
  → All findings + patterns
  
Step 6 Output:
  → risk_score, report
```

## Chief Agent Dynamic Injection

Before each agent runs, Agent 1 (Decision Agent) generates dynamic instructions:

```python
extra_instructions = generate_chief_instructions(
    agent_id=agent_id,
    investigation_context={
        "victim_age": 14,
        "primary_language": "malayalam",
        "suspect_count": 2,
    },
    previous_findings=[...],
)
```

Injected into agent's system prompt:
```
---
## DYNAMIC INSTRUCTIONS (Added by Chief Agent)

CRITICAL: Victim is 14 years old (under 14).
Apply heightened scrutiny to all findings.
```

---

*See also: [[09-Orchestrator-Design]]*
