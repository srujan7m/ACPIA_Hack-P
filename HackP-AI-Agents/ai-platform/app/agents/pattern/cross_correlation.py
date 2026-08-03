from app.models.schemas import AgentFinding
"""
Agent 32 — Cross-Correlation Agent
"""

import json
from app.agents.base import BaseAgent, AgentContext
from app.agents.registry import register_agent


@register_agent
class CrossCorrelationAgent(BaseAgent):
    agent_id = 32
    agent_name = "Cross-Correlation"
    model = "nvidia/nemotron-3-super-120b-a12b"
    description = "Finds correlations across all agent outputs"

    async def run(self, context: AgentContext) -> AgentFinding:
        all_findings = context.previous_findings or []

        user_msg = f"Find cross-correlations across {len(all_findings)} findings:\n\n"
        for f in all_findings[:15]:
            user_msg += f"Agent {f.get('agent_id')}: {f.get('title', '')} (confidence: {f.get('confidence', 0)})\n"

        response = await self.call_nim(user_msg, context)

        data = self.parse_nim_json(response)

        return self.create_finding(
            finding_type="cross_correlation",
            title=f"Found {len(data.get('correlations_found', []))} correlations",
            confidence=data.get("confidence", 0.8),
            data=data,
        )



