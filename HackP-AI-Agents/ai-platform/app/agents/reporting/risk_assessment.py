from app.models.schemas import AgentFinding
"""
Agent 35 — Risk Assessment Agent
"""

import json
from app.agents.base import BaseAgent, AgentContext
from app.agents.registry import register_agent


@register_agent
class RiskAssessmentAgent(BaseAgent):
    agent_id = 35
    agent_name = "Risk Assessment"
    model = "nvidia/nemotron-3-super-120b-a12b"
    description = "Calculates risk score and justifies with evidence"

    async def run(self, context: AgentContext) -> AgentFinding:
        all_findings = context.previous_findings or []

        user_msg = f"Calculate risk score based on {len(all_findings)} findings:\n\n"
        for f in all_findings[:20]:
            user_msg += f"Agent {f.get('agent_id')}: {f.get('title', '')} (confidence: {f.get('confidence', 0)})\n"
            user_msg += f"  Type: {f.get('finding_type', '')}\n\n"

        response = await self.call_nim(user_msg, context)

        data = self.parse_nim_json(response)

        # If no risk_score found, try regex extraction
        if "risk_score" not in data:
            import re
            match = re.search(r'\{[^{}]*"risk_score"[^{}]*\}', response, re.DOTALL)
            if match:
                try:
                    data = json.loads(match.group())
                except json.JSONDecodeError:
                    pass

        risk_score = data.get("risk_score", 0)
        risk_level = data.get("risk_level", "unknown")
        justification = data.get("justification", data.get("raw_analysis", ""))

        # If risk_score still 0, estimate from findings confidence
        if risk_score == 0 and all_findings:
            high_conf = sum(1 for f in all_findings if f.get("confidence", 0) > 0.7)
            risk_score = min(95, high_conf * 3)
            if risk_score > 70:
                risk_level = "high"
            elif risk_score > 40:
                risk_level = "medium"
            else:
                risk_level = "low"

        return self.create_finding(
            finding_type="risk_assessment",
            title=f"Risk Score: {risk_score}/100 ({risk_level})",
            confidence=data.get("confidence", 0.9),
            data={
                "risk_score": risk_score,
                "risk_level": risk_level,
                "justification": justification,
                "findings_analyzed": len(all_findings),
            },
        )



