from app.models.schemas import AgentFinding
"""
Agent 42 — Deleted Evidence Recovery Agent
"""

import json
from app.agents.base import BaseAgent, AgentContext
from app.agents.registry import register_agent


@register_agent
class DeletedEvidenceAgent(BaseAgent):
    agent_id = 42
    agent_name = "Deleted Evidence Recovery"
    model = "nvidia/nemotron-3-nano-30b-a3b"
    description = "Recovers deleted messages, files, and app data"

    async def run(self, context: AgentContext) -> AgentFinding:
        manifest = context.get_file("manifest.json") or {}
        file_data = context.get_file("file_listing.json") or {}
        deleted = []
        if isinstance(file_data, dict):
            deleted = file_data.get("deleted_files", [])
        if isinstance(manifest, dict) and "files" in manifest:
            deleted = deleted or manifest.get("files", [])[:5]

        user_msg = f"Analyze deleted/recovered evidence in a child protection investigation.\n"
        user_msg += f"Look for: recently deleted files, hidden partitions, file recovery artifacts.\n\n"
        user_msg += f"Deleted/Recovered Files ({len(deleted)} items):\n{json.dumps(deleted, default=str)[:4000]}\n"

        response = await self.call_nim(user_msg, context, skip_evidence=True)

        data = self.parse_nim_json(response)

        return self.create_finding(
            finding_type="deleted_evidence",
            title=f"Recovered {data.get('total_recovered', 0)} items",
            confidence=data.get("confidence", 0.8),
            data=data,
            source_paths=["recovery/deleted_data.json"],
        )



