from app.models.schemas import AgentFinding
"""
Agent 12 — SMS Intelligence Agent
"""

import json
from app.agents.base import BaseAgent, AgentContext
from app.agents.registry import register_agent


@register_agent
class SMSIntelAgent(BaseAgent):
    agent_id = 12
    agent_name = "SMS Intelligence"
    model = "nvidia/nemotron-3-nano-30b-a3b"
    description = "Analyzes SMS messages for threats and grooming patterns"

    async def run(self, context: AgentContext) -> AgentFinding:
        sms_data = context.get_file("sms.json") or context.get_file("sms_backup.json") or "[]"
        if isinstance(sms_data, dict):
            # Handle wrapper like {"sms_messages": [...]}
            sms_data = sms_data.get("sms_messages", sms_data.get("messages", sms_data))
        if isinstance(sms_data, dict):
            sms_data = json.dumps(sms_data, default=str)
        elif isinstance(sms_data, list):
            sms_data = json.dumps(sms_data, default=str)

        count = 0
        try:
            parsed_list = json.loads(sms_data)
            if isinstance(parsed_list, list):
                count = len(parsed_list)
        except (json.JSONDecodeError, TypeError):
            pass

        user_msg = f"Analyze SMS messages for child safety threats and grooming patterns.\n\n"
        user_msg += f"SMS Messages ({count} total):\n{sms_data[:4000]}\n"

        response = await self.call_nim(user_msg, context, skip_evidence=True)

        data = self.parse_nim_json(response)

        return self.create_finding(
            finding_type="sms_analysis",
            title=f"Analyzed {count} SMS messages",
            confidence=data.get("confidence", 0.8),
            data=data,
            source_paths=["communication/sms.json"],
        )



