"""
NVIDIA NIM Model Registry — Central configuration for all models
Each model has: name, endpoint, tier, API key, and usage category
"""

from dataclasses import dataclass
from enum import Enum
from typing import Optional


# ── NIM API Endpoints ──

class NIPEndpoint(str, Enum):
    """NVIDIA NIM API endpoints by model type."""
    CHAT = "/v1/chat/completions"
    EMBEDDINGS = "/v1/embeddings"
    VISION = "/v1/chat/completions"  # Vision models use chat endpoint


# ── Model Tiers ──

class ModelTier(str, Enum):
    """Model tiers by capability and cost."""
    TIER_1_REASONING = "tier1_reasoning"    # Most capable, highest cost
    TIER_2_FAST = "tier2_fast"              # Balanced speed/cost
    TIER_3_MULTIMODAL = "tier3_multimodal"  # Vision, image understanding
    TIER_4_EMBEDDING = "tier4_embedding"    # Vector embeddings


# ── Model Configuration ──

@dataclass
class NIMModel:
    """Configuration for a single NVIDIA NIM model."""
    model_id: str               # Full model ID for API calls
    endpoint: NIPEndpoint       # Which API endpoint to use
    tier: ModelTier             # Model tier
    api_key_env: str            # Environment variable for this tier's API key
    max_tokens: int = 4096      # Max output tokens
    temperature: float = 0.3    # Default temperature
    description: str = ""       # Human-readable description
    input_type: str = ""        # For embeddings: "passage" or "query"


# ══════════════════════════════════════════════════════════════
# MODEL REGISTRY — All available models (verified on free tier)
# ══════════════════════════════════════════════════════════════

MODELS = {
    # ── Tier 1: Strong Reasoning ──
    "super": NIMModel(
        model_id="nvidia/nemotron-3-super-120b-a12b",
        endpoint=NIPEndpoint.CHAT,
        tier=ModelTier.TIER_1_REASONING,
        api_key_env="NIM_API_KEY_REASONING",
        max_tokens=4096,
        temperature=0.3,
        description="Strong reasoning. Use for entity resolution, cross-correlation, verification, risk assessment, reports.",
    ),

    # ── Tier 2: Fast (balanced speed/cost) ──
    "nano": NIMModel(
        model_id="nvidia/nemotron-3-nano-30b-a3b",
        endpoint=NIPEndpoint.CHAT,
        tier=ModelTier.TIER_2_FAST,
        api_key_env="NIM_API_KEY_FAST",
        max_tokens=4096,
        temperature=0.3,
        description="Fast general-purpose. Use for most specialist agents.",
    ),
    "nano_tiny": NIMModel(
        model_id="nvidia/nvidia-nemotron-nano-9b-v2",
        endpoint=NIPEndpoint.CHAT,
        tier=ModelTier.TIER_2_FAST,
        api_key_env="NIM_API_KEY_FAST",
        max_tokens=2048,
        temperature=0.3,
        description="Smallest/fastest. Use for simple classification, hashing, routing.",
    ),

    # ── Tier 3: Multimodal (vision, image understanding) ──
    "vision": NIMModel(
        model_id="nvidia/nemotron-nano-12b-v2-vl",
        endpoint=NIPEndpoint.VISION,
        tier=ModelTier.TIER_3_MULTIMODAL,
        api_key_env="NIM_API_KEY_MULTIMODAL",
        max_tokens=4096,
        temperature=0.3,
        description="Vision-language model. Use for image analysis, video analysis, synthetic detection, OCR.",
    ),

    # ── Tier 4: Embeddings (vectors, search) ──
    "embed": NIMModel(
        model_id="nvidia/llama-nemotron-embed-1b-v2",
        endpoint=NIPEndpoint.EMBEDDINGS,
        tier=ModelTier.TIER_4_EMBEDDING,
        api_key_env="NIM_API_KEY_EMBEDDING",
        max_tokens=512,
        description="2048-dim embeddings. Use for semantic search, RAG.",
        input_type="passage",
    ),
    "embed_qa": NIMModel(
        model_id="nvidia/nv-embedqa-e5-v5",
        endpoint=NIPEndpoint.EMBEDDINGS,
        tier=ModelTier.TIER_4_EMBEDDING,
        api_key_env="NIM_API_KEY_EMBEDDING",
        max_tokens=512,
        description="QA-optimized embeddings (1024-dim). Use for finding related evidence.",
        input_type="passage",
    ),
}


# ══════════════════════════════════════════════════════════════
# AGENT → MODEL MAPPING
# Which model each agent uses (by default)
# ══════════════════════════════════════════════════════════════

AGENT_MODELS = {
    # ── Control Agents (1-6) ──
    1: "super",         # Decision Agent — needs strongest reasoning
    2: "super",         # Investigation Planner — complex task planning
    3: "nano_tiny",     # Agent Routing — simple classification
    4: "embed",         # Evidence Context — RAG/embeddings
    5: None,            # Investigation State — deterministic, no LLM
    6: "super",         # Verification — needs strong reasoning

    # ── Step 2: Foundational (7-14) — SUPER for evidence parsing ──
    7: "super",         # Device Profile — parse device info
    8: "super",         # App Intel — parse 92 apps for suspicious
    9: "super",         # File System — analyze file structure
    10: "super",        # Metadata Forensics — EXIF analysis
    11: "nano_tiny",    # Hash Integrity — simple verification
    12: "super",        # SMS Intel — parse 80 messages for threats
    14: "super",        # Contacts Intel — analyze 25 contacts

    # ── Step 2: Content Analysis (18-21, 24-27) — SUPER for parsing ──
    18: "super",        # Email Intel — parse emails
    19: "vision",       # Image Forensics — needs vision
    20: "vision",       # OCR — vision model can do OCR
    21: "vision",       # Video Intel — needs vision
    24: "vision",       # Synthetic Detection — needs vision
    25: "super",        # Browser — parse 40 browser entries
    26: "super",        # Search Intent — analyze search queries
    27: "super",        # Location Intel — analyze GPS + wifi

    # ── Step 2: Network & Security (38-43) — SUPER for analysis ──
    38: "super",        # Security Analysis — comprehensive check
    39: "super",        # Network Forensics — analyze network data
    40: "super",        # App Behavior — analyze app patterns
    41: "super",        # Financial Forensics — analyze transactions
    42: "super",        # Deleted Evidence — recover deleted data
    43: "super",        # APK Analysis — check for spyware

    # ── Step 3: Communication (13, 15-17) — SUPER for parsing ──
    13: "super",        # Call Intel — analyze 30 calls
    15: "super",        # Messaging Apps — parse telegram chats
    16: "super",        # Conversation Analysis — analyze conversations
    17: "super",        # Language & Translation — translate/analyze

    # ── Step 3: Audio (22-23, 44) — SUPER for analysis ──
    22: "super",        # Audio Transcription — analyze audio data
    23: "super",        # Speaker Analysis — analyze speakers
    44: "super",        # Voice Assistant Intel — analyze voice data

    # ── Step 3: Activity (28) ──
    28: "super",        # Activity Patterns — analyze logs

    # ── Step 4: Entity (29-31) ──
    29: "super",        # Entity Extraction — extract entities from findings
    30: "super",        # Entity Resolution — needs reasoning
    31: "nano",         # Relationship Graph — deterministic

    # ── Step 5: Pattern (32-34) — already work well ──
    32: "super",        # Cross-Correlation — complex reasoning
    33: "nano",         # Timeline — simple reconstruction
    34: "nano",         # Anomaly Detection — already works (conf=0.92)

    # ── Step 6: Reporting (35-37) — already work well ──
    35: "super",        # Risk Assessment — needs strong reasoning
    36: "nano",         # Investigation Gaps — already works (conf=0.88)
    37: "super",        # Report Generator — needs strong reasoning

    # ── Step 7: External (45) ──
    45: "super",        # Data Requests — needs reasoning for legal drafts
}


# ══════════════════════════════════════════════════════════════
# HELPER FUNCTIONS
# ══════════════════════════════════════════════════════════════

def get_model(agent_id: int) -> Optional[NIMModel]:
    """Get the NIMModel config for an agent."""
    model_key = AGENT_MODELS.get(agent_id)
    if model_key is None:
        return None
    return MODELS.get(model_key)


def get_model_id(agent_id: int) -> Optional[str]:
    """Get the model ID string for an agent."""
    model = get_model(agent_id)
    return model.model_id if model else None


def get_endpoint(agent_id: int) -> NIPEndpoint:
    """Get the NIM endpoint for an agent's model."""
    model = get_model(agent_id)
    return model.endpoint if model else NIPEndpoint.CHAT


def get_model_by_key(key: str) -> Optional[NIMModel]:
    """Get a model by its registry key (e.g., 'nano', 'super')."""
    return MODELS.get(key)


def list_models_by_tier(tier: ModelTier) -> list[NIMModel]:
    """List all models in a given tier."""
    return [m for m in MODELS.values() if m.tier == tier]


def get_api_key_for_model(model: NIMModel, env_vars: dict) -> str:
    """
    Get the API key for a specific model.
    Falls back to NIM_API_KEY if tier-specific key not set.
    """
    import os
    key = env_vars.get(model.api_key_env) or os.environ.get(model.api_key_env)
    if key and not key.startswith("nvapi-xxx"):
        return key
    key = env_vars.get("NIM_API_KEY") or os.environ.get("NIM_API_KEY")
    return key or ""


# ══════════════════════════════════════════════════════════════
# COST ESTIMATION (per 1M tokens, approximate)
# ══════════════════════════════════════════════════════════════

MODEL_COST_PER_1M_TOKENS = {
    "super": {"input": 3.00, "output": 3.00},
    "nano": {"input": 0.20, "output": 0.20},
    "nano_tiny": {"input": 0.10, "output": 0.10},
    "vision": {"input": 0.50, "output": 0.50},
    "embed": {"input": 0.02, "output": 0.0},
    "embed_qa": {"input": 0.02, "output": 0.0},
}


def estimate_cost(agent_id: int, input_tokens: int, output_tokens: int) -> float:
    """Estimate cost in USD for a model call."""
    model_key = AGENT_MODELS.get(agent_id)
    if not model_key or model_key not in MODEL_COST_PER_1M_TOKENS:
        return 0.0

    costs = MODEL_COST_PER_1M_TOKENS[model_key]
    input_cost = (input_tokens / 1_000_000) * costs["input"]
    output_cost = (output_tokens / 1_000_000) * costs["output"]
    return input_cost + output_cost
