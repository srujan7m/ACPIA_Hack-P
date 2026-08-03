"""
Agent 7 — Device Profile Agent
"""

import json
from app.agents.base import BaseAgent, AgentContext
from app.agents.registry import register_agent
from app.models.schemas import AgentFinding


@register_agent
class DeviceProfileAgent(BaseAgent):
    agent_id = 7
    agent_name = "Device Profile"
    model = "nvidia/nemotron-3-nano-30b-a3b"
    description = "Analyzes device information and system properties"

    async def run(self, context: AgentContext) -> AgentFinding:
        info = context.get_file("info.json") or context.get_file("manifest.json") or {}
        if isinstance(info, dict):
            # info.json has device fields directly; manifest.json has nested "device" key
            if "manufacturer" in info:
                device_info = info
            elif "device" in info:
                device_info = info["device"]
            else:
                device_info = info
        else:
            device_info = {"raw": str(info)}
        device_str = json.dumps(device_info, default=str, indent=2)

        user_msg = f"Analyze this Android device for a child protection investigation.\n"
        user_msg += f"Identify security risks (USB debugging, root, encryption status, etc).\n\n"
        user_msg += f"Device Info:\n{device_str}\n"

        response = await self.call_nim(user_msg, context, skip_evidence=True)

        data = self.parse_nim_json(response)

        return self.create_finding(
            finding_type="device_profile",
            title=f"Device: {data.get('device_info', {}).get('model', 'Unknown')}",
            confidence=data.get("confidence", 0.8),
            data=data,
            source_paths=["device/device_info.json", "device/build.prop"],
        )



