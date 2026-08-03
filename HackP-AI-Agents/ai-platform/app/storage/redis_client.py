"""
Redis Storage — State management, caching, pub/sub
Uses Upstash Redis (REST API) for serverless compatibility
"""

import json
import logging
from typing import Optional, Dict, Any
from upstash_redis import AsyncRedis
from app.config import Settings

logger = logging.getLogger(__name__)


class RedisStorage:
    def __init__(self, settings: Settings):
        self.settings = settings
        self.client: Optional[AsyncRedis] = None

    async def connect(self):
        self.client = AsyncRedis(
            url=self.settings.REDIS_URL,
            token=self.settings.REDIS_TOKEN,
        )
        await self.client.ping()
        logger.info("Upstash Redis connected")

    async def disconnect(self):
        if self.client:
            await self.client.close()

    # ── Agent State ──

    async def set_agent_state(self, investigation_id: str, agent_id: int, state: str, ttl: int = 300):
        """Set agent execution state with TTL."""
        key = f"agent:{investigation_id}:{agent_id}:state"
        await self.client.set(key, state, ex=ttl)

    async def get_agent_state(self, investigation_id: str, agent_id: int) -> Optional[str]:
        """Get agent execution state."""
        key = f"agent:{investigation_id}:{agent_id}:state"
        return await self.client.get(key)

    async def clear_agent_state(self, investigation_id: str, agent_id: int):
        """Clear agent state."""
        key = f"agent:{investigation_id}:{agent_id}:state"
        await self.client.delete(key)

    # ── Pipeline Progress ──

    async def set_pipeline_progress(self, investigation_id: str, progress: Dict):
        """Store pipeline progress."""
        key = f"pipeline:{investigation_id}:progress"
        await self.client.set(key, json.dumps(progress), ex=3600)

    async def get_pipeline_progress(self, investigation_id: str) -> Optional[Dict]:
        """Get pipeline progress."""
        key = f"pipeline:{investigation_id}:progress"
        data = await self.client.get(key)
        return json.loads(data) if data else None

    # ── Findings Cache ──

    async def cache_findings(self, investigation_id: str, agent_id: int, findings: list, ttl: int = 60):
        """Cache agent findings for fast reads."""
        key = f"findings:{investigation_id}:{agent_id}"
        await self.client.set(key, json.dumps(findings), ex=ttl)

    async def get_cached_findings(self, investigation_id: str, agent_id: int) -> Optional[list]:
        """Get cached findings."""
        key = f"findings:{investigation_id}:{agent_id}"
        data = await self.client.get(key)
        return json.loads(data) if data else None

    # ── Pub/Sub Events ──
    # Note: Upstash REST API doesn't support traditional pub/sub
    # Events are stored as lists and polled

    async def publish_event(self, channel: str, event: Dict):
        """Publish an event to a channel (stored as list)."""
        key = f"events:{channel}"
        await self.client.lpush(key, json.dumps(event))
        # Trim to last 1000 events
        await self.client.ltrim(key, 0, 999)
        # Set expiry for 1 hour
        await self.client.expire(key, 3600)

    async def subscribe(self, *channels: str):
        """Subscribe to channels (poll-based)."""
        return {"channels": channels, "client": self.client}

    async def get_events(self, channel: str, count: int = 10) -> list:
        """Get recent events from a channel."""
        key = f"events:{channel}"
        events = await self.client.lrange(key, 0, count - 1)
        return [json.loads(e) for e in events]

    # ── Investigation Lock ──

    async def acquire_lock(self, investigation_id: str, ttl: int = 600) -> bool:
        """Acquire a distributed lock for an investigation."""
        key = f"lock:{investigation_id}"
        result = await self.client.set(key, "1", ex=ttl, nx=True)
        return result is not None

    async def release_lock(self, investigation_id: str):
        """Release a distributed lock."""
        key = f"lock:{investigation_id}"
        await self.client.delete(key)

    # ── Partial Results ──

    async def save_partial(self, investigation_id: str, agent_id: int, data: Any):
        """Save partial results from a running agent."""
        key = f"partial:{investigation_id}:{agent_id}"
        await self.client.set(key, json.dumps(data), ex=600)

    async def get_partial(self, investigation_id: str, agent_id: int) -> Optional[Any]:
        """Get partial results from a running agent."""
        key = f"partial:{investigation_id}:{agent_id}"
        data = await self.client.get(key)
        return json.loads(data) if data else None
