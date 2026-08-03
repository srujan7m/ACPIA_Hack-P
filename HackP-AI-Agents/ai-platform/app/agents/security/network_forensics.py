from app.models.schemas import AgentFinding
"""
Agent 39 — Network Forensics Agent
"""

import json
from app.agents.base import BaseAgent, AgentContext
from app.agents.registry import register_agent


@register_agent
class NetworkForensicsAgent(BaseAgent):
    agent_id = 39
    agent_name = "Network Forensics"
    model = "nvidia/nemotron-3-nano-30b-a3b"
    description = "Analyzes WiFi, VPN, and network activity"

    async def run(self, context: AgentContext) -> AgentFinding:
        connectivity = context.get_file("connectivity.json") or {}
        wifi_info = context.get_file("wifi_info.json") or {}
        bluetooth = context.get_file("bluetooth_info.json") or {}
        proc_net = context.get_file("proc_net.json") or {}
        net_usage = context.get_file("network_usage.json") or {}

        user_msg = f"Analyze network activity for a child protection investigation.\n"
        user_msg += f"Look for: VPN usage, suspicious connections, data exfil, unknown networks.\n\n"
        user_msg += f"Connectivity:\n{json.dumps(connectivity, default=str)[:1000]}\n\n"
        user_msg += f"WiFi Info:\n{json.dumps(wifi_info, default=str)[:1000]}\n\n"
        user_msg += f"Bluetooth:\n{json.dumps(bluetooth, default=str)[:1000]}\n\n"
        user_msg += f"Network Usage:\n{json.dumps(net_usage, default=str)[:1000]}\n"

        response = await self.call_nim(user_msg, context, skip_evidence=True)

        data = self.parse_nim_json(response)

        return self.create_finding(
            finding_type="network_forensics",
            title="Network forensics complete",
            confidence=data.get("confidence", 0.8),
            data=data,
            source_paths=["network/network_config.json"],
        )



