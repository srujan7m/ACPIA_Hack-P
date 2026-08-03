from app.models.schemas import AgentFinding
"""
Agent 10 — Metadata Forensics Agent
"""

import json
from app.agents.base import BaseAgent, AgentContext
from app.agents.registry import register_agent


@register_agent
class MetadataForensicsAgent(BaseAgent):
    agent_id = 10
    agent_name = "Metadata Forensics"
    model = "nvidia/nemotron-3-nano-30b-a3b"
    description = "Extracts and analyzes file metadata (EXIF, timestamps)"

    async def run(self, context: AgentContext) -> AgentFinding:
        metadata = context.get_file("photos.json") or context.get_file("photos_exif.json") or []
        if isinstance(metadata, dict):
            metadata = metadata.get("photos", metadata.get("images", [metadata]))
        if not isinstance(metadata, list):
            metadata = [metadata] if metadata else []
        meta_str = json.dumps(metadata, default=str)[:4000]

        user_msg = f"Analyze file metadata (EXIF, timestamps, GPS) for forensic evidence.\n"
        user_msg += f"Look for: location leaks, timestamps, camera info, editing traces.\n\n"
        user_msg += f"Photo Metadata ({len(metadata)} items):\n{meta_str}\n"

        response = await self.call_nim(user_msg, context, skip_evidence=True)

        data = self.parse_nim_json(response)

        return self.create_finding(
            finding_type="metadata",
            title="Metadata analysis complete",
            confidence=data.get("confidence", 0.8),
            data=data,
            source_paths=["metadata/file_metadata.json"],
        )



