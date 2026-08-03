from app.models.schemas import AgentFinding
"""
Agent 23 — Speaker Analysis Agent
"""

import json
from app.agents.base import BaseAgent, AgentContext
from app.agents.registry import register_agent


@register_agent
class SpeakerAnalysisAgent(BaseAgent):
    agent_id = 23
    agent_name = "Speaker Analysis"
    model = "nvidia/nemotron-3-nano-30b-a3b"
    description = "Identifies and diarizes speakers in audio"

    async def run(self, context: AgentContext) -> AgentFinding:
        audio = context.get_file("voice_notes.json") or []
        if isinstance(audio, dict):
            audio = audio.get("voice_notes", [audio])
        if not isinstance(audio, list):
            audio = [audio] if audio else []
        audio_str = json.dumps(audio, default=str)[:4000]

        user_msg = f"Analyze speaker patterns in audio recordings.\n"
        user_msg += f"Identify speakers, detect voice changes, analyze tone.\n\n"
        user_msg += f"Audio Data ({len(audio)} items):\n{audio_str}\n"

        response = await self.call_nim(user_msg, context, skip_evidence=True)

        data = self.parse_nim_json(response)

        return self.create_finding(
            finding_type="speaker_analysis",
            title="Speaker analysis complete",
            confidence=data.get("confidence", 0.8),
            data=data,
            source_paths=["media/speakers.json"],
        )



