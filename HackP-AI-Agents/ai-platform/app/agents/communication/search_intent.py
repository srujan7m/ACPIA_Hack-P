from app.models.schemas import AgentFinding
"""
Agent 26 — Search Intent Analysis Agent
"""

import json
from app.agents.base import BaseAgent, AgentContext
from app.agents.registry import register_agent


@register_agent
class SearchIntentAgent(BaseAgent):
    agent_id = 26
    agent_name = "Search Intent Analysis"
    model = "nvidia/nemotron-3-nano-30b-a3b"
    description = "Analyzes search queries for concerning intent"

    async def run(self, context: AgentContext) -> AgentFinding:
        browser = context.get_file("browser_history.json") or []
        if isinstance(browser, dict):
            browser = browser.get("browser_history", browser.get("history", [browser]))
        if not isinstance(browser, list):
            browser = [browser] if browser else []
        browser_str = json.dumps(browser, default=str)[:4000]

        user_msg = f"Analyze search queries and browsing for concerning intent.\n"
        user_msg += f"Look for: inappropriate search terms, suspicious queries, grooming-related searches.\n\n"
        user_msg += f"Browser/Search Data ({len(browser)} entries):\n{browser_str}\n"

        response = await self.call_nim(user_msg, context, skip_evidence=True)

        data = self.parse_nim_json(response)

        return self.create_finding(
            finding_type="search_analysis",
            title="Search intent analysis complete",
            confidence=data.get("confidence", 0.8),
            data=data,
            source_paths=["browser/searches.json"],
        )



