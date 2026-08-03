from app.models.schemas import AgentFinding
"""
Agent 41 — Financial Forensics Agent
"""

import json
from app.agents.base import BaseAgent, AgentContext
from app.agents.registry import register_agent


@register_agent
class FinancialForensicsAgent(BaseAgent):
    agent_id = 41
    agent_name = "Financial Forensics"
    model = "nvidia/nemotron-3-nano-30b-a3b"
    description = "Analyzes UPI and banking transactions"

    async def run(self, context: AgentContext) -> AgentFinding:
        fin_data = context.get_file("summary.json") or context.get_file("financial_transactions.json") or {}
        if isinstance(fin_data, dict) and "total_transactions" in fin_data:
            fin_str = json.dumps(fin_data, default=str)
        elif isinstance(fin_data, list):
            fin_str = json.dumps(fin_data, default=str)
        else:
            fin_str = json.dumps(fin_data, default=str)

        user_msg = f"Analyze financial data for evidence of exploitation or suspicious payments.\n"
        user_msg += f"Look for: unusual transactions, gift card purchases, money transfers, financial exploitation.\n\n"
        user_msg += f"Financial Data:\n{fin_str[:4000]}\n"

        response = await self.call_nim(user_msg, context, skip_evidence=True)

        data = self.parse_nim_json(response)

        return self.create_finding(
            finding_type="financial_forensics",
            title=f"Financial analysis complete — {data.get('total_transactions', 'N/A')} transactions analyzed",
            confidence=data.get("confidence", 0.8),
            data=data,
            source_paths=["financial_transactions.json"],
        )



