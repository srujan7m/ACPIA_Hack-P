from app.models.schemas import AgentFinding
"""
Agent 33 — Timeline Reconstruction Agent
"""

import json
from app.agents.base import BaseAgent, AgentContext
from app.agents.registry import register_agent


@register_agent
class TimelineAgent(BaseAgent):
    agent_id = 33
    agent_name = "Timeline Reconstruction"
    model = "nvidia/nemotron-3-nano-30b-a3b"
    description = "Builds unified timeline from all timestamped data"

    async def run(self, context: AgentContext) -> AgentFinding:
        all_findings = context.previous_findings or []

        user_msg = f"Build timeline from {len(all_findings)} findings:\n\n"
        for f in all_findings[:15]:
            user_msg += f"Agent {f.get('agent_id')}: {f.get('title', '')}\n"

        response = await self.call_nim(user_msg, context)

        data = self.parse_nim_json(response)

        return self.create_finding(
            finding_type="timeline",
            title=f"Timeline with {data.get('total_events', 0)} events",
            confidence=data.get("confidence", 0.8),
            data=data,
        )



