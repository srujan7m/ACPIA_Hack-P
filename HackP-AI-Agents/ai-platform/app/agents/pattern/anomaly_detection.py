from app.models.schemas import AgentFinding
"""
Agent 34 — Anomaly Detection Agent
"""

import json
from app.agents.base import BaseAgent, AgentContext
from app.agents.registry import register_agent


@register_agent
class AnomalyDetectionAgent(BaseAgent):
    agent_id = 34
    agent_name = "Anomaly Detection"
    model = "nvidia/nemotron-3-nano-30b-a3b"
    description = "Detects unusual patterns and behavioral anomalies"

    async def run(self, context: AgentContext) -> AgentFinding:
        all_findings = context.previous_findings or []

        user_msg = f"Detect anomalies across {len(all_findings)} findings:\n\n"
        for f in all_findings[:15]:
            user_msg += f"Agent {f.get('agent_id')}: {f.get('title', '')}\n"

        response = await self.call_nim(user_msg, context)

        data = self.parse_nim_json(response)

        return self.create_finding(
            finding_type="anomaly_detection",
            title=f"Detected {data.get('total_anomalies', 0)} anomalies",
            confidence=data.get("confidence", 0.8),
            data=data,
        )



