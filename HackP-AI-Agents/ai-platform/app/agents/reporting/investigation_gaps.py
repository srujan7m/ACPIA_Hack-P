from app.models.schemas import AgentFinding
"""
Agent 36 — Investigation Gaps Agent
"""

import json
from app.agents.base import BaseAgent, AgentContext
from app.agents.registry import register_agent


@register_agent
class InvestigationGapsAgent(BaseAgent):
    agent_id = 36
    agent_name = "Investigation Gaps"
    model = "nvidia/nemotron-3-nano-30b-a3b"
    description = "Identifies missing evidence and drafts data requests"

    async def run(self, context: AgentContext) -> AgentFinding:
        all_findings = context.previous_findings or []

        user_msg = f"Identify investigation gaps from {len(all_findings)} findings:\n\n"
        for f in all_findings[:15]:
            user_msg += f"Agent {f.get('agent_id')}: {f.get('title', '')}\n"

        response = await self.call_nim(user_msg, context)

        data = self.parse_nim_json(response)

        return self.create_finding(
            finding_type="investigation_gaps",
            title=f"Identified {len(data.get('missing_evidence', []))} gaps",
            confidence=data.get("confidence", 0.8),
            data=data,
        )



