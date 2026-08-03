from app.models.schemas import AgentFinding
"""
Agent 16 — Conversation Analysis Agent
"""

import json
from app.agents.base import BaseAgent, AgentContext
from app.agents.registry import register_agent


@register_agent
class ConversationAgent(BaseAgent):
    agent_id = 16
    agent_name = "Conversation Analysis"
    model = "nvidia/nemotron-3-nano-30b-a3b"
    description = "Analyzes conversation flow and manipulation patterns"

    async def run(self, context: AgentContext) -> AgentFinding:
        convos = context.get_file("telegram_chats.json") or context.get_file("chats.json") or []
        if isinstance(convos, dict):
            convos = convos.get("chats", convos.get("conversations", [convos]))
        if not isinstance(convos, list):
            convos = [convos] if convos else []
        convos_str = json.dumps(convos, default=str)[:4000]

        user_msg = f"Analyze conversations for manipulation and grooming patterns.\n"
        user_msg += f"Look for: grooming stages, secrecy requests, isolation tactics, gift offers.\n\n"
        user_msg += f"Conversations ({len(convos)} entries):\n{convos_str}\n"

        response = await self.call_nim(user_msg, context, skip_evidence=True)

        data = self.parse_nim_json(response)

        return self.create_finding(
            finding_type="conversation_analysis",
            title="Conversation analysis complete",
            confidence=data.get("confidence", 0.8),
            data=data,
            source_paths=["messaging/conversations.json"],
        )



