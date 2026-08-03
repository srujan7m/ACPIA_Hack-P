from app.models.schemas import AgentFinding
"""
Agent 22 — Audio Transcription Agent
"""

import json
from app.agents.base import BaseAgent, AgentContext
from app.agents.registry import register_agent


@register_agent
class AudioTranscriptionAgent(BaseAgent):
    agent_id = 22
    agent_name = "Audio Transcription"
    model = "nvidia/nemotron-3-nano-30b-a3b"
    description = "Transcribes audio files and voice messages"

    async def run(self, context: AgentContext) -> AgentFinding:
        audio = context.get_file("voice_notes.json") or context.get_file("google_assistant.json") or []
        if isinstance(audio, dict):
            audio = audio.get("voice_notes", audio.get("recordings", [audio]))
        if not isinstance(audio, list):
            audio = [audio] if audio else []
        audio_str = json.dumps(audio, default=str)[:4000]

        user_msg = f"Analyze audio/voice data for evidence in a child protection investigation.\n"
        user_msg += f"Look for: voice commands, recordings, suspicious audio content.\n\n"
        user_msg += f"Audio Data ({len(audio)} items):\n{audio_str}\n"

        response = await self.call_nim(user_msg, context, skip_evidence=True)

        data = self.parse_nim_json(response)

        return self.create_finding(
            finding_type="audio_transcription",
            title="Audio transcription complete",
            confidence=data.get("confidence", 0.8),
            data=data,
            source_paths=["media/audio.json"],
        )



