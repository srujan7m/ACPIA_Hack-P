"""
Agent 3 — Agent Routing Agent
Selects only required agents for the current investigation
"""

import json
from app.agents.base import BaseAgent, AgentContext
from app.models.schemas import AgentFinding
from app.agents.registry import register_agent


@register_agent
class AgentRoutingAgent(BaseAgent):
    agent_id = 3
    agent_name = "Agent Routing"
    model = "nvidia/nvidia-nemotron-nano-9b-v2"
    description = "Selects only required agents to reduce cost and latency"

    async def run(self, context: AgentContext) -> AgentFinding:
        user_msg = f"Investigation ID: {context.investigation_id}\n\n"
        user_msg += "Based on available evidence, select which agents to activate.\n"
        user_msg += "Return JSON with filtered list of agent IDs and reasons."

        response = await self.call_nim(user_msg, context)

        data = self.parse_nim_json(response)
        # Ensure expected structure
        if "selected_agents" not in data:
            data["selected_agents"] = []

        return self.create_finding(
            finding_type="agent_routing",
            title=f"Selected {len(data.get('selected_agents', []))} agents",
            confidence=data.get("confidence", 0.9),
            data=data,
        )



