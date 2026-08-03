from app.models.schemas import AgentFinding
"""
Agent 28 — Activity Patterns Agent
"""

import json
from app.agents.base import BaseAgent, AgentContext
from app.agents.registry import register_agent


@register_agent
class ActivityPatternsAgent(BaseAgent):
    agent_id = 28
    agent_name = "Activity Patterns"
    model = "nvidia/nemotron-3-nano-30b-a3b"
    description = "Analyzes device usage patterns and correlations"

    async def run(self, context: AgentContext) -> AgentFinding:
        logcat = context.get_file("logcat.txt") or {}
        event_log = context.get_file("event_log.txt") or {}
        if isinstance(logcat, dict):
            logcat = logcat.get("log", str(logcat))
        if isinstance(event_log, dict):
            event_log = event_log.get("log", str(event_log))

        user_msg = f"Analyze device activity patterns from logs.\n"
        user_msg += f"Look for: unusual app usage, time patterns, background activity.\n\n"
        user_msg += f"Logcat (first 3000 chars):\n{str(logcat)[:3000]}\n\n"
        user_msg += f"Event Log (first 2000 chars):\n{str(event_log)[:2000]}\n"

        response = await self.call_nim(user_msg, context, skip_evidence=True)

        data = self.parse_nim_json(response)

        return self.create_finding(
            finding_type="activity_patterns",
            title="Activity pattern analysis complete",
            confidence=data.get("confidence", 0.8),
            data=data,
            source_paths=["usage/app_usage.json", "notifications/notifications.json"],
        )



