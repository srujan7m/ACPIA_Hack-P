from app.models.schemas import AgentFinding
"""
Agent 30 — Entity Resolution Agent
"""

import json
from app.agents.base import BaseAgent, AgentContext
from app.agents.registry import register_agent


@register_agent
class EntityResolutionAgent(BaseAgent):
    agent_id = 30
    agent_name = "Entity Resolution"
    model = "nvidia/nemotron-3-super-120b-a12b"
    description = "Deduplicates and merges entities across agents"

    async def run(self, context: AgentContext) -> AgentFinding:
        # Get entity extraction findings
        entity_findings = await context.data_access.get_findings(agent_id=29) if context.data_access else []

        user_msg = f"Resolve entity duplicates from {len(entity_findings)} extraction results:\n\n"
        for f in entity_findings[:5]:
            user_msg += f"Entities: {json.dumps(f.get('data', {}))[:1000]}\n\n"

        response = await self.call_nim(user_msg, context)

        data = self.parse_nim_json(response)

        return self.create_finding(
            finding_type="entity_resolution",
            title=f"Resolved to {data.get('total_entities', 0)} canonical entities",
            confidence=data.get("confidence", 0.8),
            data=data,
        )



