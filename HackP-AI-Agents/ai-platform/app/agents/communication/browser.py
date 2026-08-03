from app.models.schemas import AgentFinding
"""
Agent 25 — Browser Intelligence Agent
"""

import json
from app.agents.base import BaseAgent, AgentContext
from app.agents.registry import register_agent


@register_agent
class BrowserAgent(BaseAgent):
    agent_id = 25
    agent_name = "Browser Intelligence"
    model = "nvidia/nemotron-3-nano-30b-a3b"
    description = "Analyzes browsing history and web activity"

    async def run(self, context: AgentContext) -> AgentFinding:
        browser = context.get_file("browser_history.json") or []
        if isinstance(browser, dict):
            browser = browser.get("browser_history", browser.get("history", [browser]))
        if not isinstance(browser, list):
            browser = [browser] if browser else []
        browser_str = json.dumps(browser, default=str)[:4000]

        user_msg = f"Analyze browsing history for concerning web activity in a child protection case.\n"
        user_msg += f"Look for: inappropriate sites, social media, dating sites, VPN usage, dark web.\n\n"
        user_msg += f"Browser History ({len(browser)} entries):\n{browser_str}\n"

        response = await self.call_nim(user_msg, context, skip_evidence=True)

        data = self.parse_nim_json(response)

        return self.create_finding(
            finding_type="browser_analysis",
            title="Browser analysis complete",
            confidence=data.get("confidence", 0.8),
            data=data,
            source_paths=["browser/history.json"],
        )



