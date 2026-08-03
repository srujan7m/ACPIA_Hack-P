from app.models.schemas import AgentFinding
"""
Agent 24 — Synthetic Media Detection Agent
"""

import json
from app.agents.base import BaseAgent, AgentContext
from app.agents.registry import register_agent


@register_agent
class SyntheticDetectorAgent(BaseAgent):
    agent_id = 24
    agent_name = "Synthetic Media Detection"
    model = "nvidia/nemotron-nano-12b-v2-vl"
    description = "Detects deepfakes and AI-generated media"

    async def run(self, context: AgentContext) -> AgentFinding:
        media = context.get_file("photos.json") or context.get_file("photos_exif.json") or []
        if isinstance(media, dict):
            media = media.get("photos", [media])
        if not isinstance(media, list):
            media = [media] if media else []
        media_str = json.dumps(media, default=str)[:4000]

        user_msg = f"Analyze media metadata for indicators of synthetic/deepfake content.\n"
        user_msg += f"Look for: editing software traces, unusual metadata, AI generation markers.\n\n"
        user_msg += f"Media Files ({len(media)} items):\n{media_str}\n"

        response = await self.call_nim(user_msg, context, skip_evidence=True)

        data = self.parse_nim_json(response)

        return self.create_finding(
            finding_type="synthetic_detection",
            title="Synthetic media analysis complete",
            confidence=data.get("confidence", 0.8),
            data=data,
            source_paths=["media/all_media.json"],
        )



