from app.models.schemas import AgentFinding
"""
Agent 40 — App Behavior Intelligence Agent
Analyzes app behavior patterns, background activity, inter-app communication
"""

import json
from app.agents.base import BaseAgent, AgentContext
from app.agents.registry import register_agent


@register_agent
class AppBehaviorAgent(BaseAgent):
    agent_id = 40
    agent_name = "App Behavior Intelligence"
    model = "nvidia/nemotron-3-nano-30b-a3b"
    description = "Analyzes app behavior patterns, background activity, data sharing"

    async def run(self, context: AgentContext) -> AgentFinding:
        app_data = context.get_file("installed_apps.json") or []
        if isinstance(app_data, dict):
            app_data = app_data.get("installed_apps", [app_data])
        if not isinstance(app_data, list):
            app_data = [app_data] if app_data else []
        connectivity = context.get_file("connectivity.json") or {}
        wifi_info = context.get_file("wifi_info.json") or {}

        user_msg = f"Analyze app behavior patterns for suspicious activity.\n"
        user_msg += f"Look for: apps with excessive permissions, background data usage, suspicious network activity.\n\n"
        user_msg += f"Installed Apps ({len(app_data)} total):\n{json.dumps(app_data, default=str)[:2000]}\n\n"
        user_msg += f"Network State:\n{json.dumps(connectivity, default=str)[:1000]}\n"

        response = await self.call_nim(user_msg, context, skip_evidence=True)

        data = self.parse_nim_json(response)

        return self.create_finding(
            finding_type="app_behavior",
            title="App behavior analysis complete",
            confidence=data.get("confidence", 0.8),
            data=data,
            source_paths=["apps/app_usage.json", "network/app_network.json"],
        )



