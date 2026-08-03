# ADR-004: NIM Model Tiers

## Status
**Accepted** — 2026-07-30

## Context
45 agents need different model capabilities:
- Simple classification (cheap, fast)
- Complex reasoning (expensive, slow)
- Vision/image analysis (multimodal)
- Audio transcription (speech-to-text)
- Vector embeddings (search)

## Decision

### 6-Tier Model System
| Tier | Models | API Key | Use Case |
|------|--------|---------|----------|
| **TIER_1_REASONING** | ultra, super | `NIM_API_KEY_REASONING` | Complex analysis, risk assessment |
| **TIER_2_FAST** | nano, nano_tiny | `NIM_API_KEY_FAST` | Most specialist agents |
| **TIER_3_MULTIMODAL** | maverick, vision | `NIM_API_KEY_MULTIMODAL` | Image/video analysis |
| **TIER_4_EMBEDDING** | embed, embed_qa, rerank | `NIM_API_KEY_EMBEDDING` | Semantic search, RAG |
| **TIER_5_AUDIO** | whisper, parakeet, diarize | `NIM_API_KEY_AUDIO` | Speech transcription, speakers |
| **TIER_6_SPECIALIZED** | ocr, content_safety | `NIM_API_KEY_SPECIALIZED` | OCR, content classification |

### Model Details
```yaml
ultra:
  id: nvidia/llama-3.1-nemotron-ultra-253b-v1
  endpoint: /v1/chat/completions
  tier: tier1_reasoning
  max_tokens: 4096
  temperature: 0.3
  cost_per_1m: $12.00

nano:
  id: nvidia/nemotron-3-nano-30b-a3b
  endpoint: /v1/chat/completions
  tier: tier2_fast
  max_tokens: 4096
  temperature: 0.3
  cost_per_1m: $0.20

maverick:
  id: nvidia/llama-4-maverick-17b-128e-instruct
  endpoint: /v1/chat/completions
  tier: tier3_multimodal
  max_tokens: 4096
  temperature: 0.3
  cost_per_1m: $0.50

embed:
  id: nvidia/llama-nemotron-embed-1b-v2
  endpoint: /v1/embeddings
  tier: tier4_embedding
  dimensions: 2048
  cost_per_1m: $0.02

whisper:
  id: nvidia/whisper-large-v3
  endpoint: /v1/audio/transcriptions
  tier: tier5_audio
  cost: free
```

### API Key Strategy
```
Single key: NIM_API_KEY (fallback)
Per-tier keys: NIM_API_KEY_REASONING, NIM_API_KEY_FAST, etc.

Resolution order:
1. Try tier-specific key (e.g., NIM_API_KEY_REASONING)
2. Fall back to NIM_API_KEY
```

## Consequences

### Positive
- Per-tier keys allow cost isolation
- Model selection per agent optimizes cost/quality
- Fallback to default key simplifies setup

### Negative
- Need to manage 7 API keys in production
- Model versioning requires update to models.py

---

*Decision made by: HackP Team*
*Date: 2026-07-30*
