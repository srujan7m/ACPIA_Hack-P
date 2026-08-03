from app.models.schemas import AgentFinding
"""
Agent 44 — Voice Assistant Intelligence Agent
"""

import json
from app.agents.base import BaseAgent, AgentContext
from app.agents.registry import register_agent


@register_agent
class VoiceAssistantAgent(BaseAgent):
    agent_id = 44
    agent_name = "Voice Assistant Intel"
    model = "nvidia/nemotron-3-nano-30b-a3b"
    description = "Analyzes voice assistant data (Google Assistant, Alexa)"

    async def run(self, context: AgentContext) -> AgentFinding:
        voice = context.get_file("google_assistant.json") or context.get_file("voice_notes.json") or {}
        if isinstance(voice, dict):
            voice_str = json.dumps(voice, default=str)[:3000]
        elif isinstance(voice, list):
            voice_str = json.dumps(voice, default=str)[:3000]
        else:
            voice_str = str(voice)[:3000]

        user_msg = f"Analyze voice assistant data for evidence.\n"
        user_msg += f"Look for: voice commands, recorded conversations, smart home data.\n\n"
        user_msg += f"Voice Assistant Data:\n{voice_str}\n"

        response = await self.call_nim(user_msg, context, skip_evidence=True)

        data = self.parse_nim_json(response)

        return self.create_finding(
            finding_type="voice_assistant",
            title="Voice assistant analysis complete",
            confidence=data.get("confidence", 0.8),
            data=data,
            source_paths=["voice/voice_commands.json"],
        )



