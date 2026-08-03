"""
Agent 1 — Chief Investigation Agent (Decision Agent)
"""

from app.agents.base import BaseAgent, AgentContext
from app.agents.registry import register_agent
from app.models.schemas import AgentFinding


@register_agent
class DecisionAgent(BaseAgent):
    agent_id = 1
    agent_name = "Chief Investigation Agent"
    model = "nvidia/llama-3.1-nemotron-ultra-253b-v1"
    description = "Orchestrates all specialist agents and synthesizes findings"

    async def run(self, context: AgentContext) -> AgentFinding:
        # Decision agent doesn't run in pipeline — it orchestrates
        # This is called only for standalone analysis
        user_msg = f"Investigation ID: {context.investigation_id}\n"
        user_msg += f"Previous findings: {len(context.previous_findings)}\n"
        user_msg += "Analyze the investigation status and provide a summary."

        response = await self.call_nim(user_msg, context)

        return self.create_finding(
            finding_type="orchestration",
            title="Investigation Summary",
            confidence=0.95,
            data={"summary": response},
            description=response,
        )



