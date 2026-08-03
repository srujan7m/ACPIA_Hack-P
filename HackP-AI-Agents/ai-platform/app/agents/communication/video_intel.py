from app.models.schemas import AgentFinding
"""
Agent 21 — Video Intelligence Agent
"""

import json
from app.agents.base import BaseAgent, AgentContext
from app.agents.registry import register_agent


@register_agent
class VideoIntelAgent(BaseAgent):
    agent_id = 21
    agent_name = "Video Intelligence"
    model = "nvidia/nemotron-nano-12b-v2-vl"
    description = "Analyzes video files for concerning content"

    async def run(self, context: AgentContext) -> AgentFinding:
        images = context.get_file("photos.json") or context.get_file("photos_exif.json") or []
        if isinstance(images, dict):
            images = images.get("photos", [images])
        if not isinstance(images, list):
            images = [images] if images else []
        images_str = json.dumps(images, default=str)[:4000]

        user_msg = f"Analyze media files for concerning content in a child protection investigation.\n"
        user_msg += f"Look for: video files, suspicious media, inappropriate content indicators.\n\n"
        user_msg += f"Media Data ({len(images)} items):\n{images_str}\n"

        response = await self.call_nim(user_msg, context, skip_evidence=True)

        data = self.parse_nim_json(response)

        return self.create_finding(
            finding_type="video_analysis",
            title="Video analysis complete",
            confidence=data.get("confidence", 0.8),
            data=data,
            source_paths=["media/videos.json"],
        )



