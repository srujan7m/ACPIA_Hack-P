from app.models.schemas import AgentFinding
"""
Agent 15 — Messaging Apps Intelligence Agent
"""

import json
from app.agents.base import BaseAgent, AgentContext
from app.agents.registry import register_agent


@register_agent
class MessagingAppsAgent(BaseAgent):
    agent_id = 15
    agent_name = "Messaging Apps Intelligence"
    model = "nvidia/nemotron-3-nano-30b-a3b"
    description = "Analyzes WhatsApp, Telegram, Signal chat data"

    async def run(self, context: AgentContext) -> AgentFinding:
        chats = context.get_file("telegram_chats.json") or context.get_file("chats.json") or []
        if isinstance(chats, dict):
            chats = chats.get("chats", chats.get("conversations", [chats]))
        if not isinstance(chats, list):
            chats = [chats] if chats else []
        chats_str = json.dumps(chats, default=str)[:4000]

        user_msg = f"Analyze messaging app data for grooming indicators and child safety threats.\n"
        user_msg += f"Look for: age-inappropriate conversations, secret chats, encrypted channels, suspicious contacts.\n\n"
        user_msg += f"Chat Data ({len(chats)} entries):\n{chats_str}\n"

        response = await self.call_nim(user_msg, context, skip_evidence=True)

        data = self.parse_nim_json(response)

        return self.create_finding(
            finding_type="messaging_analysis",
            title="Messaging apps analysis complete",
            confidence=data.get("confidence", 0.8),
            data=data,
            source_paths=["messaging/whatsapp.json", "messaging/telegram.json"],
        )



