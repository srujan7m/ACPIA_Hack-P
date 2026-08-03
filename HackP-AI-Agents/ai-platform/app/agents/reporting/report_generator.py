from app.models.schemas import AgentFinding
"""
Agent 37 — Report Generator Agent
"""

import json
from app.agents.base import BaseAgent, AgentContext
from app.agents.registry import register_agent


@register_agent
class ReportGeneratorAgent(BaseAgent):
    agent_id = 37
    agent_name = "Report Generator"
    model = "nvidia/nemotron-3-super-120b-a12b"
    description = "Generates comprehensive investigation reports"

    async def run(self, context: AgentContext) -> AgentFinding:
        all_findings = context.previous_findings or []

        user_msg = f"Generate investigation report from {len(all_findings)} findings:\n\n"
        for f in all_findings:
            user_msg += f"Agent {f.get('agent_id')}: {f.get('title', '')} (confidence: {f.get('confidence', 0)})\n"

        response = await self.call_nim(user_msg, context)

        data = self.parse_nim_json(response)

        return self.create_finding(
            finding_type="report",
            title="Investigation Report Generated",
            confidence=data.get("confidence", 0.9),
            data=data,
        )



