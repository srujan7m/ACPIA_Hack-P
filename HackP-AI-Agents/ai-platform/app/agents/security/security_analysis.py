from app.models.schemas import AgentFinding
"""
Agent 38 — Security Analysis Agent
"""

import json
from app.agents.base import BaseAgent, AgentContext
from app.agents.registry import register_agent


@register_agent
class SecurityAnalysisAgent(BaseAgent):
    agent_id = 38
    agent_name = "Security Analysis"
    model = "nvidia/nemotron-3-nano-30b-a3b"
    description = "Analyzes device security settings and root status"

    async def run(self, context: AgentContext) -> AgentFinding:
        security = context.get_file("security_settings.json") or {}
        info = context.get_file("info.json") or {}
        connectivity = context.get_file("connectivity.json") or {}

        user_msg = f"Perform comprehensive security analysis for a child protection investigation.\n"
        user_msg += f"Check: root status, USB debugging, encryption, network security, app permissions.\n\n"
        user_msg += f"Security Settings:\n{json.dumps(security, default=str)[:2000]}\n\n"
        user_msg += f"Device Info:\n{json.dumps(info, default=str)[:1500]}\n\n"
        user_msg += f"Network:\n{json.dumps(connectivity, default=str)[:1000]}\n"

        response = await self.call_nim(user_msg, context, skip_evidence=True)

        data = self.parse_nim_json(response)

        return self.create_finding(
            finding_type="security_analysis",
            title="Security analysis complete",
            confidence=data.get("confidence", 0.8),
            data=data,
            source_paths=["device/security_settings.json", "device/info.json"],
        )