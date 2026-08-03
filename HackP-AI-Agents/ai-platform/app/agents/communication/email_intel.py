from app.models.schemas import AgentFinding
"""
Agent 18 — Email Intelligence Agent
"""

import json
from app.agents.base import BaseAgent, AgentContext
from app.agents.registry import register_agent


@register_agent
class EmailIntelAgent(BaseAgent):
    agent_id = 18
    agent_name = "Email Intelligence"
    model = "nvidia/nemotron-3-nano-30b-a3b"
    description = "Analyzes email headers, content, and authentication"

    async def run(self, context: AgentContext) -> AgentFinding:
        emails = context.get_file("email_export.json") or context.get_file("emails.json") or []
        if isinstance(emails, dict):
            emails = emails.get("emails", emails.get("messages", [emails]))
        if not isinstance(emails, list):
            emails = [emails] if emails else []
        emails_str = json.dumps(emails, default=str)[:4000]

        user_msg = f"Analyze emails for suspicious content in a child protection investigation.\n"
        user_msg += f"Look for: phishing, suspicious attachments, inappropriate content, financial requests.\n\n"
        user_msg += f"Emails ({len(emails)} total):\n{emails_str}\n"

        response = await self.call_nim(user_msg, context, skip_evidence=True)

        data = self.parse_nim_json(response)

        return self.create_finding(
            finding_type="email_analysis",
            title="Email analysis complete",
            confidence=data.get("confidence", 0.8),
            data=data,
            source_paths=["email/emails.json"],
        )



