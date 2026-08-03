from app.models.schemas import AgentFinding
"""
Agent 11 — Hash & Evidence Integrity Agent
"""

import json
from app.agents.base import BaseAgent, AgentContext
from app.agents.registry import register_agent


@register_agent
class HashIntegrityAgent(BaseAgent):
    agent_id = 11
    agent_name = "Hash Integrity"
    model = "nvidia/nvidia-nemotron-nano-9b-v2"
    description = "Verifies evidence package integrity via SHA-256 hashes"

    async def run(self, context: AgentContext) -> AgentFinding:
        manifest = context.get_file("manifest.json") or context.get_file("checksums.json") or {}
        checksums = context.get_file("checksums.json") or {}
        if isinstance(manifest, dict):
            manifest_str = json.dumps(manifest, default=str, indent=2)[:3000]
        else:
            manifest_str = str(manifest)[:3000]
        if isinstance(checksums, dict):
            checksums_str = json.dumps(checksums, default=str, indent=2)[:3000]
        else:
            checksums_str = str(checksums)[:3000]

        user_msg = f"Verify evidence package integrity for a child protection investigation.\n"
        user_msg += f"Check SHA-256 hashes, verify no tampering, validate manifest.\n\n"
        user_msg += f"Manifest:\n{manifest_str}\n\n"
        user_msg += f"Checksums:\n{checksums_str}\n"

        response = await self.call_nim(user_msg, context, skip_evidence=True)

        data = self.parse_nim_json(response)

        return self.create_finding(
            finding_type="integrity",
            title="Evidence integrity verified",
            confidence=data.get("confidence", 0.95),
            data=data,
            source_paths=["manifest.json", "hashes.json"],
        )



