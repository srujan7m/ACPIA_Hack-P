from app.models.schemas import AgentFinding
"""
Agent 20 — OCR Intelligence Agent
"""

import json
from app.agents.base import BaseAgent, AgentContext
from app.agents.registry import register_agent


@register_agent
class OCRAgent(BaseAgent):
    agent_id = 20
    agent_name = "OCR Intelligence"
    model = "nvidia/nemotron-nano-12b-v2-vl"
    description = "Extracts and analyzes text from images"

    async def run(self, context: AgentContext) -> AgentFinding:
        images = context.get_file("photos.json") or context.get_file("photos_exif.json") or []
        if isinstance(images, dict):
            images = images.get("photos", [images])
        if not isinstance(images, list):
            images = [images] if images else []
        images_str = json.dumps(images, default=str)[:4000]

        user_msg = f"Analyze image metadata for text content (OCR) in a child protection investigation.\n"
        user_msg += f"Look for: text in screenshots, messages in images, document photos.\n\n"
        user_msg += f"Image Data ({len(images)} items):\n{images_str}\n"

        response = await self.call_nim(user_msg, context, skip_evidence=True)

        data = self.parse_nim_json(response)

        return self.create_finding(
            finding_type="ocr_analysis",
            title="OCR analysis complete",
            confidence=data.get("confidence", 0.8),
            data=data,
            source_paths=["media/ocr_results.json"],
        )



