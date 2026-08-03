from app.models.schemas import AgentFinding
"""
Agent 19 — Image Forensics Agent
"""

import json
from app.agents.base import BaseAgent, AgentContext
from app.agents.registry import register_agent


@register_agent
class ImageForensicsAgent(BaseAgent):
    agent_id = 19
    agent_name = "Image Forensics"
    model = "nvidia/nemotron-nano-12b-v2-vl"
    description = "Analyzes images for inappropriate content and manipulation"

    async def run(self, context: AgentContext) -> AgentFinding:
        images = context.get_file("photos.json") or context.get_file("photos_exif.json") or []
        if isinstance(images, dict):
            images = images.get("photos", images.get("images", [images]))
        if not isinstance(images, list):
            images = [images] if images else []
        images_str = json.dumps(images, default=str)[:4000]

        user_msg = f"Analyze image metadata for concerning content.\n"
        user_msg += f"Look for: inappropriate filenames, GPS locations, timestamps, camera info.\n\n"
        user_msg += f"Images ({len(images)} total):\n{images_str}\n"

        response = await self.call_nim(user_msg, context, skip_evidence=True)

        data = self.parse_nim_json(response)

        return self.create_finding(
            finding_type="image_analysis",
            title="Image forensics complete",
            confidence=data.get("confidence", 0.8),
            data=data,
            source_paths=["media/images.json"],
        )



