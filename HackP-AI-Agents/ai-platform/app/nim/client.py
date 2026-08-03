"""
NVIDIA NIM Client — Chat, Embeddings, Vision
Automatically routes to correct endpoint and API key based on model type
Rotates API keys per-agent to avoid rate limits
"""

import os
import httpx
from typing import Optional, List, Dict
from app.config import Settings
from app.nim.models import (
    MODELS, AGENT_MODELS, NIMModel, NIPEndpoint,
    get_model, get_model_id, get_endpoint, get_api_key_for_model,
)
from app.nim.prompts import load_prompt, get_prompt_with_extras


class NIMClient:
    def __init__(self, settings: Settings):
        self.settings = settings
        self.base_url = settings.NIM_BASE_URL
        self.default_headers = {
            "Content-Type": "application/json",
        }
        self.client = httpx.AsyncClient(timeout=120.0)
        # Load all API keys per tier for rotation
        self._key_lists = {
            "reasoning": self._load_key_list("NIM_API_KEY_REASONING"),
            "fast": self._load_key_list("NIM_API_KEY_FAST"),
            "multimodal": self._load_key_list("NIM_API_KEY_MULTIMODAL"),
            "embedding": self._load_key_list("NIM_API_KEY_EMBEDDING"),
            "default": self._load_key_list("NIM_API_KEY"),
        }

    def _load_key_list(self, env_prefix: str) -> List[str]:
        """Load API keys from env. Supports:
        - NIM_API_KEY_REASONING=key1,key2,key3  (comma-separated)
        - NIM_API_KEY_REASONING_1=key1, NIM_API_KEY_REASONING_2=key2  (numbered)
        - NIM_API_KEY_REASONING=key1  (single key fallback)
        """
        keys = []

        # Try comma-separated list first
        comma_val = os.environ.get(env_prefix, "")
        if comma_val and "," in comma_val:
            keys = [k.strip() for k in comma_val.split(",") if k.strip() and not k.strip().startswith("nvapi-xxx")]

        # Try numbered keys: NIM_API_KEY_REASONING_1, _2, _3...
        if not keys:
            for i in range(1, 20):
                key = os.environ.get(f"{env_prefix}_{i}", "")
                if key and not key.startswith("nvapi-xxx"):
                    keys.append(key.strip())
                else:
                    break

        # Single key fallback
        if not keys and comma_val and not comma_val.startswith("nvapi-xxx"):
            keys = [comma_val.strip()]

        return keys

    def _get_key_for_agent(self, agent_id: int, tier: str) -> str:
        """Get API key for an agent using round-robin rotation across keys in that tier."""
        key_list = self._key_lists.get(tier, []) or self._key_lists.get("default", [])
        if not key_list:
            # Final fallback
            return self.settings.NIM_API_KEY or ""
        # Round-robin: agent_id % len(keys)
        idx = agent_id % len(key_list)
        key = key_list[idx]
        # Log rotation (show last 8 chars of key)
        import logging
        logger = logging.getLogger(__name__)
        if len(key_list) > 1:
            logger.debug("Agent %d -> key[%d/%d] (tier=%s, ...%s)", 
                        agent_id, idx + 1, len(key_list), tier, key[-8:])
        return key

    def _get_headers(self, model: NIMModel, agent_id: int = 0) -> dict:
        """Get headers with rotated API key for this agent."""
        # Determine tier from model
        tier_key = "default"
        if model.tier.value == "tier1_reasoning":
            tier_key = "reasoning"
        elif model.tier.value == "tier2_fast":
            tier_key = "fast"
        elif model.tier.value == "tier3_multimodal":
            tier_key = "multimodal"
        elif model.tier.value == "tier4_embedding":
            tier_key = "embedding"

        api_key = self._get_key_for_agent(agent_id, tier_key)
        return {
            **self.default_headers,
            "Authorization": f"Bearer {api_key}",
        }

    async def close(self):
        await self.client.aclose()

    # ══════════════════════════════════════════════════════════
    # CHAT COMPLETIONS (Tier 1, 2)
    # ══════════════════════════════════════════════════════════

    async def chat(
        self,
        model: str,
        messages: List[Dict],
        temperature: float = 0.3,
        max_tokens: int = 4096,
        api_key: str = None,
        agent_id: int = 0,
    ) -> str:
        """Call NIM chat completion API."""
        model_config = None
        for m in MODELS.values():
            if m.model_id == model:
                model_config = m
                break

        if api_key:
            headers = {**self.default_headers, "Authorization": f"Bearer {api_key}"}
        elif model_config:
            headers = self._get_headers(model_config, agent_id)
        else:
            headers = {**self.default_headers, "Authorization": f"Bearer {self.settings.NIM_API_KEY}"}

        payload = {
            "model": model,
            "messages": messages,
            "temperature": temperature,
            "max_tokens": max_tokens,
        }

        response = await self.client.post(
            f"{self.base_url}/chat/completions",
            headers=headers,
            json=payload,
        )
        response.raise_for_status()
        data = response.json()
        content = data["choices"][0]["message"]["content"]
        return content or ""

    async def chat_with_agent(
        self,
        agent_id: int,
        user_message: str,
        extra_instructions: str = None,
    ) -> str:
        """Load agent's model + prompt, then call NIM."""
        model_config = get_model(agent_id)
        if not model_config:
            raise ValueError(f"No model configured for agent {agent_id}")

        system_prompt = get_prompt_with_extras(agent_id, extra_instructions)

        messages = [
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": user_message},
        ]

        return await self.chat(
            model=model_config.model_id,
            messages=messages,
            temperature=model_config.temperature,
            max_tokens=model_config.max_tokens,
            agent_id=agent_id,
        )

    # ══════════════════════════════════════════════════════════
    # VISION (Tier 3) — Image/video understanding
    # ══════════════════════════════════════════════════════════

    async def vision(
        self,
        model: str,
        messages: List[Dict],
        image_url: str = None,
        image_base64: str = None,
        temperature: float = 0.3,
        max_tokens: int = 4096,
        agent_id: int = 0,
    ) -> str:
        """Call NIM vision model with image input."""
        model_config = None
        for m in MODELS.values():
            if m.model_id == model:
                model_config = m
                break
        headers = self._get_headers(model_config, agent_id) if model_config else {**self.default_headers, "Authorization": f"Bearer {self.settings.NIM_API_KEY}"}

        if image_url or image_base64:
            image_content = []
            if image_url:
                image_content.append({"type": "image_url", "image_url": {"url": image_url}})
            elif image_base64:
                image_content.append({
                    "type": "image_url",
                    "image_url": {"url": f"data:image/jpeg;base64,{image_base64}"}
                })

            for msg in reversed(messages):
                if msg["role"] == "user":
                    if isinstance(msg["content"], str):
                        msg["content"] = [
                            {"type": "text", "text": msg["content"]},
                            *image_content,
                        ]
                    break

        payload = {
            "model": model,
            "messages": messages,
            "temperature": temperature,
            "max_tokens": max_tokens,
        }

        response = await self.client.post(
            f"{self.base_url}/chat/completions",
            headers=headers,
            json=payload,
        )
        response.raise_for_status()
        data = response.json()
        content = data["choices"][0]["message"]["content"]
        return content or ""

    async def vision_with_agent(
        self,
        agent_id: int,
        user_message: str,
        image_url: str = None,
        image_base64: str = None,
        extra_instructions: str = None,
    ) -> str:
        """Load agent's vision model + prompt, then call NIM vision."""
        model_config = get_model(agent_id)
        if not model_config:
            raise ValueError(f"No model configured for agent {agent_id}")

        system_prompt = get_prompt_with_extras(agent_id, extra_instructions)
        messages = [
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": user_message},
        ]

        return await self.vision(
            model=model_config.model_id,
            messages=messages,
            image_url=image_url,
            image_base64=image_base64,
            temperature=model_config.temperature,
            max_tokens=model_config.max_tokens,
            agent_id=agent_id,
        )

    # ══════════════════════════════════════════════════════════
    # EMBEDDINGS (Tier 4) — Vector generation
    # ══════════════════════════════════════════════════════════

    async def embed(
        self,
        texts: List[str],
        model: str = "nvidia/llama-nemotron-embed-1b-v2",
        input_type: str = "passage",
        agent_id: int = 0,
    ) -> List[List[float]]:
        """Generate embeddings for texts."""
        model_config = None
        for m in MODELS.values():
            if m.model_id == model:
                model_config = m
                break
        headers = self._get_headers(model_config, agent_id) if model_config else {**self.default_headers, "Authorization": f"Bearer {self.settings.NIM_API_KEY}"}

        payload = {
            "model": model,
            "input": texts,
            "input_type": input_type,
        }

        response = await self.client.post(
            f"{self.base_url}/embeddings",
            headers=headers,
            json=payload,
        )
        response.raise_for_status()
        data = response.json()

        embeddings = sorted(data["data"], key=lambda x: x["index"])
        return [e["embedding"] for e in embeddings]

    async def embed_single(self, text: str, model: str = None, input_type: str = "passage", agent_id: int = 0) -> List[float]:
        """Generate embedding for a single text."""
        if model is None:
            model = "nvidia/llama-nemotron-embed-1b-v2"
        results = await self.embed([text], model=model, input_type=input_type, agent_id=agent_id)
        return results[0]

    async def embed_with_agent(
        self,
        agent_id: int,
        text: str,
        input_type: str = "passage",
    ) -> List[float]:
        """Load agent's embedding model, then generate embedding."""
        model_config = get_model(agent_id)
        if not model_config:
            raise ValueError(f"No model configured for agent {agent_id}")

        return await self.embed_single(
            text,
            model=model_config.model_id,
            input_type=input_type,
            agent_id=agent_id,
        )
