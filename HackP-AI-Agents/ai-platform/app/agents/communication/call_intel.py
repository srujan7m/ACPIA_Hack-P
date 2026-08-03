from app.models.schemas import AgentFinding
"""
Agent 13 — Call Intelligence Agent
"""

import json
from app.agents.base import BaseAgent, AgentContext
from app.agents.registry import register_agent


@register_agent
class CallIntelAgent(BaseAgent):
    agent_id = 13
    agent_name = "Call Intelligence"
    model = "nvidia/nemotron-3-nano-30b-a3b"
    description = "Analyzes call logs for patterns and anomalies"

    async def run(self, context: AgentContext) -> AgentFinding:
        call_data = context.get_file("calls.json") or context.get_file("call_log.json") or []
        if isinstance(call_data, dict):
            call_data = call_data.get("calls", call_data.get("call_log", [call_data]))
        if not isinstance(call_data, list):
            call_data = [call_data] if call_data else []
        calls_str = json.dumps(call_data, default=str)[:4000]

        contacts_findings = await context.data_access.get_findings(agent_id=14) if context.data_access else []

        user_msg = f"Analyze call logs for suspicious patterns in a child protection investigation.\n"
        user_msg += f"Look for: unknown numbers, unusual call times, frequent short calls, rejected calls.\n\n"
        user_msg += f"Call Logs ({len(call_data)} calls):\n{calls_str}\n\n"
        user_msg += f"Known Contacts Findings: {len(contacts_findings)}\n"

        response = await self.call_nim(user_msg, context, skip_evidence=True)

        data = self.parse_nim_json(response)

        return self.create_finding(
            finding_type="call_analysis",
            title="Call pattern analysis complete",
            confidence=data.get("confidence", 0.8),
            data=data,
            source_paths=["calls/call_log.json"],
            cross_references=[f.get("finding_id") for f in contacts_findings[:3]],
        )



