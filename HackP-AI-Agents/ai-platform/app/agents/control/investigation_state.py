"""
Agent 5 — Investigation State Agent
Maintains investigation state, progress, and task tracking
"""

import json
from app.agents.base import BaseAgent, AgentContext
from app.models.schemas import AgentFinding
from app.agents.registry import register_agent


@register_agent
class InvestigationStateAgent(BaseAgent):
    agent_id = 5
    agent_name = "Investigation State"
    model = "deterministic"  # No LLM needed
    description = "Maintains investigation state and progress tracking"

    async def run(self, context: AgentContext) -> AgentFinding:
        # This agent is mostly deterministic
        completed = len(context.previous_findings)
        total_agents = 45

        data = {
            "investigation_id": context.investigation_id,
            "status": "IN_PROGRESS",
            "progress": completed / total_agents,
            "completed_tasks": completed,
            "pending_tasks": total_agents - completed,
            "findings_count": completed,
        }

        return self.create_finding(
            finding_type="investigation_state",
            title=f"Progress: {completed}/{total_agents} agents completed",
            confidence=1.0,
            data=data,
        )



