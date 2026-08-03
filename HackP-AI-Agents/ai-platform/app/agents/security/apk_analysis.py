from app.models.schemas import AgentFinding
"""
Agent 43 — APK Analysis Agent
"""

import json
from app.agents.base import BaseAgent, AgentContext
from app.agents.registry import register_agent


@register_agent
class APKAnalysisAgent(BaseAgent):
    agent_id = 43
    agent_name = "APK Analysis"
    model = "nvidia/nemotron-3-nano-30b-a3b"
    description = "Analyzes APK binaries for spyware and stalkerware"

    async def run(self, context: AgentContext) -> AgentFinding:
        apps = context.get_file("installed_apps.json") or []
        if isinstance(apps, dict):
            apps = apps.get("installed_apps", [apps])
        if not isinstance(apps, list):
            apps = [apps] if apps else []
        apps_str = json.dumps(apps, default=str)[:4000]

        user_msg = f"Analyze installed APKs for spyware, stalkerware, or malicious apps.\n"
        user_msg += f"Look for: apps with excessive permissions, known stalkerware packages, fake apps, VPNs.\n\n"
        user_msg += f"Installed Apps ({len(apps)} total):\n{apps_str}\n"

        response = await self.call_nim(user_msg, context, skip_evidence=True)

        data = self.parse_nim_json(response)

        try:
            count = len(apps)
        except (TypeError, ValueError):
            count = 0

        return self.create_finding(
            finding_type="apk_analysis",
            title=f"Analyzed {count} APKs",
            confidence=data.get("confidence", 0.8),
            data=data,
            source_paths=["apps/apk_analysis.json"],
        )



