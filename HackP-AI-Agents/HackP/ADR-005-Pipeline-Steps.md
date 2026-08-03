# ADR-005: Pipeline Steps

## Status
**Accepted** — 2026-07-30

## Context
45 agents need orchestration. Must balance:
- Parallelism (speed)
- Sequential dependencies (accuracy)
- Resource constraints (concurrency limit)
- Failure handling (retry, skip)

## Decision

### 7-Step Pipeline
```
Step 1: Hash Verification (sequential)
  └── Agent 11 (gate - must pass)

Step 2: Foundational Analysis (parallel, 19 agents)
  ├── Track A: Device & App (7, 8, 9, 10, 12, 14)
  ├── Track B: Content (18, 19, 20, 21, 24, 25, 26, 27)
  └── Track C: Network & Security (38, 39, 40, 42, 43)

Step 3: Communication & Audio (parallel, 8 agents)
  ├── Track A: Communication (13, 15, 16, 17)
  ├── Track B: Audio (22, 23, 44)
  └── Track C: Activity (28)

Step 4: Entity Pipeline (sequential chain)
  └── 29 → 30 → 31 (each depends on previous)

Step 5: Pattern Detection (parallel)
  └── 32, 33, 34

Step 6: Risk & Report (parallel)
  └── 35, 36, 37

Step 7: External Requests (draft only)
  └── 45 (never sends without approval)
```

### Execution Strategy
```python
# Parallel execution with semaphore
semaphore = asyncio.Semaphore(MAX_CONCURRENT_AGENTS)  # 8

# Step 4 is sequential (dependency chain)
if step_num == 4:
    findings = await run_sequential(agent_ids)
else:
    findings = await run_parallel(agent_ids)
```

### Timing Estimates
| Step | Agents | Mode | Est. Time |
|------|--------|------|-----------|
| 1 | 1 | Sequential | ~30s |
| 2 | 19 | Parallel (8 concurrent) | ~2min |
| 3 | 8 | Parallel (8 concurrent) | ~1.5min |
| 4 | 3 | Sequential | ~1min |
| 5 | 3 | Parallel | ~1min |
| 6 | 3 | Parallel | ~1min |
| 7 | 1 | Draft | ~30s |
| **Total** | **38** | | **~6.5min** |

### Failure Handling
- Each agent runs with `asyncio.wait_for(timeout=300)`
- Failed agents logged, pipeline continues
- Partial findings preserved for debugging
- Pipeline status: `created → running → completed | failed`

## Consequences

### Positive
- 8-concurrent-agent limit prevents API rate limiting
- Parallel tracks maximize throughput
- Sequential steps ensure data dependencies

### Negative
- ~6.5min total runtime per investigation
- No retry on failure (hackathon scope)
- Step 1 gate blocks all progress if hash fails

---

*Decision made by: HackP Team*
*Date: 2026-07-30*
