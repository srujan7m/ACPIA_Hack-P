"""
Agent 6 — Verification / Critic Agent
Independently checks whether agent conclusions are supported by evidence
"""

import json
from app.agents.base import BaseAgent, AgentContext
from app.models.schemas import AgentFinding
from app.agents.registry import register_agent


@register_agent
class VerificationAgent(BaseAgent):
    agent_id = 6
    agent_name = "Verification / Critic"
    model = "nvidia/nemotron-3-super-120b-a12b"
    description = "Independently verifies agent conclusions against source evidence"

    async def run(self, context: AgentContext) -> AgentFinding:
        findings = context.previous_findings or []

        user_msg = f"Investigation ID: {context.investigation_id}\n\n"
        user_msg += f"Verify {len(findings)} agent findings against source evidence.\n\n"
        user_msg += "For each finding, check:\n"
        user_msg += "1. Does the cited evidence actually exist?\n"
        user_msg += "2. Does the evidence support the stated conclusion?\n"
        user_msg += "3. Is the confidence score justified?\n\n"
        user_msg += "Return JSON with verification status for each finding."

        response = await self.call_nim(user_msg, context)

        data = self.parse_nim_json(response)
        if "verifications" not in data:
            data["verifications"] = []

        return self.create_finding(
            finding_type="verification",
            title=f"Verified {len(data.get('verifications', []))} findings",
            confidence=data.get("confidence", 0.9),
            data=data,
        )



