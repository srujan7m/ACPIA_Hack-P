from app.models.schemas import AgentFinding
"""
Agent 27 — Location Intelligence Agent
"""

import json
from app.agents.base import BaseAgent, AgentContext
from app.agents.registry import register_agent


@register_agent
class LocationIntelAgent(BaseAgent):
    agent_id = 27
    agent_name = "Location Intelligence"
    model = "nvidia/nemotron-3-nano-30b-a3b"
    description = "Analyzes GPS and location data"

    async def run(self, context: AgentContext) -> AgentFinding:
        loc_services = context.get_file("location_services.json") or {}
        wifi_scan = context.get_file("wifi_scan.json") or []
        cell_info = context.get_file("cell_info.json") or {}
        if isinstance(wifi_scan, dict):
            wifi_scan = [wifi_scan]

        loc_str = json.dumps(loc_services, default=str)[:1500]
        wifi_str = json.dumps(wifi_scan, default=str)[:1500]
        cell_str = json.dumps(cell_info, default=str)[:1000]

        user_msg = f"Analyze location data for a child protection investigation.\n"
        user_msg += f"Look for: unusual locations, GPS tracking, meetup locations, school/home patterns.\n\n"
        user_msg += f"Location Services:\n{loc_str}\n\n"
        user_msg += f"WiFi Scans ({len(wifi_scan)} networks):\n{wifi_str}\n\n"
        user_msg += f"Cell Info:\n{cell_str}\n"

        response = await self.call_nim(user_msg, context, skip_evidence=True)

        data = self.parse_nim_json(response)

        return self.create_finding(
            finding_type="location_analysis",
            title="Location analysis complete",
            confidence=data.get("confidence", 0.8),
            data=data,
            source_paths=["location/gps_history.json"],
        )



