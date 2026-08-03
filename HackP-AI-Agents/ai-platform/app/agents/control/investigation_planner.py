"""
Agent 2 — Investigation Planner Agent
Converts natural language questions into explicit forensic tasks
"""

import json
from app.agents.base import BaseAgent, AgentContext
from app.models.schemas import AgentFinding
from app.agents.registry import register_agent


@register_agent
class InvestigationPlannerAgent(BaseAgent):
    agent_id = 2
    agent_name = "Investigation Planner"
    model = "nvidia/nemotron-3-super-120b-a12b"
    description = "Converts natural language questions into forensic tasks"

    async def run(self, context: AgentContext) -> AgentFinding:
        user_msg = f"Investigation ID: {context.investigation_id}\n\n"
        user_msg += "Create an investigation plan based on available evidence.\n"
        user_msg += "Available evidence types: SMS, Calls, Contacts, Apps, Files, Location\n\n"
        user_msg += "Return JSON with ordered list of forensic tasks with agent assignments."

        response = await self.call_nim(user_msg, context)

        data = self.parse_nim_json(response)
        if "tasks" not in data:
            data["tasks"] = []

        return self.create_finding(
            finding_type="investigation_plan",
            title=f"Created plan with {len(data.get('tasks', []))} tasks",
            confidence=data.get("confidence", 0.9),
            data=data,
        )



