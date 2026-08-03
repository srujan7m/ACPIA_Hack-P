from app.models.schemas import AgentFinding
"""
Agent 14 — Contacts Intelligence Agent
"""

import json
from app.agents.base import BaseAgent, AgentContext
from app.agents.registry import register_agent


@register_agent
class ContactsIntelAgent(BaseAgent):
    agent_id = 14
    agent_name = "Contacts Intelligence"
    model = "nvidia/nemotron-3-nano-30b-a3b"
    description = "Analyzes contact list for suspicious contacts"

    async def run(self, context: AgentContext) -> AgentFinding:
        contacts = context.get_file("contacts.json") or []
        if isinstance(contacts, dict):
            contacts = contacts.get("contacts", contacts.get("entries", [contacts]))
        if not isinstance(contacts, list):
            contacts = [contacts] if contacts else []
        contacts_str = json.dumps(contacts, default=str)[:4000]

        user_msg = f"Analyze contacts for suspicious entries in a child protection investigation.\n"
        user_msg += f"Look for: unknown contacts, suspicious names, multiple numbers per contact.\n\n"
        user_msg += f"Contacts ({len(contacts)} total):\n{contacts_str}\n"

        response = await self.call_nim(user_msg, context, skip_evidence=True)

        data = self.parse_nim_json(response)

        count = len(contacts) if contacts else 0

        return self.create_finding(
            finding_type="contacts_analysis",
            title=f"Analyzed {count} contacts",
            confidence=data.get("confidence", 0.8),
            data=data,
            source_paths=["contacts/contacts.json"],
        )



