from app.models.schemas import AgentFinding
"""
Agent 45 — External Data Request Agent
"""

import json
from app.agents.base import BaseAgent, AgentContext
from app.agents.registry import register_agent


@register_agent
class DataRequestsAgent(BaseAgent):
    agent_id = 45
    agent_name = "External Data Requests"
    model = "nvidia/nemotron-3-nano-30b-a3b"
    description = "Drafts formal data requests to external providers (NEVER sends)"

    async def run(self, context: AgentContext) -> AgentFinding:
        gaps_findings = await context.data_access.get_findings(agent_id=36) if context.data_access else []

        user_msg = f"Draft external data requests based on investigation gaps:\n\n"
        for f in gaps_findings[:5]:
            user_msg += f"Gaps: {json.dumps(f.get('data', {}))[:2000]}\n\n"

        user_msg += "\nIMPORTANT: Draft emails only. NEVER send without human approval."

        response = await self.call_nim(user_msg, context)

        data = self.parse_nim_json(response)

        data["approval_status"] = "pending_human_review"

        return self.create_finding(
            finding_type="data_requests",
            title=f"Drafted {len(data.get('draft_emails', []))} data requests",
            confidence=data.get("confidence", 0.8),
            data=data,
            limitations="NEVER sends without human approval",
        )



