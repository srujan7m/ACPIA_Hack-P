from app.models.schemas import AgentFinding
"""
Agent 8 — Application Intelligence Agent
"""

import json
from app.agents.base import BaseAgent, AgentContext
from app.agents.registry import register_agent


@register_agent
class AppIntelAgent(BaseAgent):
    agent_id = 8
    agent_name = "Application Intelligence"
    model = "nvidia/nemotron-3-nano-30b-a3b"
    description = "Analyzes installed applications for suspicious apps"

    async def run(self, context: AgentContext) -> AgentFinding:
        app_data = context.get_file("installed_apps.json") or []
        if isinstance(app_data, dict):
            app_data = app_data.get("installed_apps", app_data.get("packages", [app_data]))
        if not isinstance(app_data, list):
            app_data = [app_data] if app_data else []
        app_list = json.dumps(app_data, default=str)

        count = len(app_data)
        user_msg = f"Analyze {count} installed apps for suspicious or dangerous applications in a child protection investigation.\n"
        user_msg += f"Look for: VPNs, encrypted messaging, file shredders, fake apps, stalkerware, dating apps.\n\n"
        user_msg += f"Installed Apps ({count} total):\n{app_list[:4000]}\n"

        response = await self.call_nim(user_msg, context, skip_evidence=True)

        data = self.parse_nim_json(response)

        try:
            count = len(json.loads(app_list)) if app_list else 0
        except json.JSONDecodeError:
            count = 0

        return self.create_finding(
            finding_type="app_intel",
            title=f"Analyzed {count} apps",
            confidence=data.get("confidence", 0.8),
            data=data,
            source_paths=["apps/installed_packages.json", "apps/permissions.json"],
        )



