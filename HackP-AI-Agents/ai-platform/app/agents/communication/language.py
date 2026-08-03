from app.models.schemas import AgentFinding
"""
Agent 17 — Language & Translation Agent
"""

import json
from app.agents.base import BaseAgent, AgentContext
from app.agents.registry import register_agent


@register_agent
class LanguageAgent(BaseAgent):
    agent_id = 17
    agent_name = "Language & Translation"
    model = "nvidia/nemotron-3-nano-30b-a3b"
    description = "Translates Malayalam/Hindi/Tamil and detects code-switching"

    async def run(self, context: AgentContext) -> AgentFinding:
        sms = context.get_file("sms.json") or context.get_file("sms_backup.json") or []
        emails = context.get_file("email_export.json") or []
        if isinstance(sms, dict):
            sms = sms.get("sms_messages", sms.get("messages", [sms]))
        if isinstance(emails, dict):
            emails = emails.get("emails", emails.get("messages", [emails]))
        if not isinstance(sms, list):
            sms = [sms] if sms else []
        if not isinstance(emails, list):
            emails = [emails] if emails else []
        sms_str = json.dumps(sms, default=str)[:2000]
        email_str = json.dumps(emails, default=str)[:2000]

        user_msg = f"Analyze language patterns and translate non-English content.\n"
        user_msg += f"Detect code-switching, sentiment, concerning language.\n\n"
        user_msg += f"SMS ({len(sms)} messages):\n{sms_str}\n\n"
        user_msg += f"Emails ({len(emails)} messages):\n{email_str}\n"

        response = await self.call_nim(user_msg, context, skip_evidence=True)

        data = self.parse_nim_json(response)

        return self.create_finding(
            finding_type="language_analysis",
            title="Language analysis complete",
            confidence=data.get("confidence", 0.8),
            data=data,
            source_paths=["sms/sms_messages.json", "messaging/whatsapp.json"],
        )



