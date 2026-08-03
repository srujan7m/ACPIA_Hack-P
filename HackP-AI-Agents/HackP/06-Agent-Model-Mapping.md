# Model Registry

> Complete NVIDIA NIM model configuration

## Model Categories

### TIER_1_REASONING — Complex Analysis
| Key | Model ID | Max Tokens | Temp | Cost/1M |
|-----|----------|------------|------|---------|
| ultra | nvidia/llama-3.1-nemotron-ultra-253b-v1 | 4096 | 0.3 | $12.00 |
| super | nvidia/nemotron-3-super-120b-a12b | 4096 | 0.3 | $3.00 |

**Used by:** Agents 1, 2, 6, 30, 32, 35, 37

### TIER_2_FAST — Most Agents
| Key | Model ID | Max Tokens | Temp | Cost/1M |
|-----|----------|------------|------|---------|
| nano | nvidia/nemotron-3-nano-30b-a3b | 4096 | 0.3 | $0.20 |
| nano_tiny | nvidia/nvidia-nemotron-nano-9b-v2 | 2048 | 0.3 | $0.10 |

**Used by:** Agents 3, 7-14, 15-18, 25-29, 31, 33-34, 36, 38-43, 44, 45

### TIER_3_MULTIMODAL — Vision
| Key | Model ID | Max Tokens | Temp | Cost/1M |
|-----|----------|------------|------|---------|
| maverick | nvidia/llama-4-maverick-17b-128e-instruct | 4096 | 0.3 | $0.50 |
| vision | nvidia/nemotron-nano-12b-v2-vl | 4096 | 0.3 | $0.50 |

**Used by:** Agents 19, 21, 24

### TIER_4_EMBEDDING — Vector Search
| Key | Model ID | Dimensions | Cost/1M |
|-----|----------|------------|---------|
| embed | nvidia/llama-nemotron-embed-1b-v2 | 2048 | $0.02 |
| embed_qa | nvidia/nv-embedqa-e5-v5 | 1024 | $0.02 |
| rerank | nvidia/llama-nemotron-rerank-1b-v2 | - | $0.02 |

**Used by:** Agent 4, Data Access Layer

### TIER_5_AUDIO — Speech
| Key | Model ID | Endpoint | Cost |
|-----|----------|----------|------|
| whisper | nvidia/whisper-large-v3 | /audio/transcriptions | Free |
| parakeet | nvidia/parakeet-tdt-0.6b-v3 | /audio/transcriptions | Free |
| diarize | nvidia/pyannote-community-1 | /audio/diarization | Free |

**Used by:** Agents 22, 23

### TIER_6_SPECIALIZED — OCR/Safety
| Key | Model ID | Endpoint | Cost/1M |
|-----|----------|----------|---------|
| ocr | nvidia/nemotron-ocr-v1 | /chat/completions | $0.50 |
| content_safety | nvidia/nemotron-3-content-safety | /classifications | $0.10 |

**Used by:** Agent 20

---

## API Endpoints

| Endpoint | Models | Method |
|----------|--------|--------|
| `/v1/chat/completions` | ultra, super, nano, maverick, ocr | POST |
| `/v1/embeddings` | embed, embed_qa | POST |
| `/v1/ranking` | rerank | POST |
| `/v1/audio/transcriptions` | whisper, parakeet | POST (multipart) |
| `/v1/audio/diarization` | diarize | POST (multipart) |
| `/v1/classifications` | content_safety | POST |

---

## Cost Estimation

### Per Investigation (~6.5min runtime)

| Agent | Model | Est. Tokens | Est. Cost |
|-------|-------|-------------|-----------|
| 1 | ultra | 10K | $0.12 |
| 2 | super | 5K | $0.015 |
| 7-14 | nano | 8 × 5K | $0.008 |
| 19 | maverick | 5K | $0.0025 |
| 22 | whisper | - | Free |
| 30 | super | 5K | $0.015 |
| 35 | super | 10K | $0.03 |
| 37 | super | 10K | $0.03 |
| ... | ... | ... | ... |
| **Total** | | | **~$0.30-0.50** |

### API Key Strategy
```python
# Resolution order
1. Check tier-specific key (e.g., NIM_API_KEY_REASONING)
2. Fall back to NIM_API_KEY

# Example
NIM_API_KEY=global-key
NIM_API_KEY_REASONING=tier1-key

# ultra uses tier1-key
# nano uses global-key
```

---

*See also: [[ADR-004-NIM-Model-Tiers]]*
