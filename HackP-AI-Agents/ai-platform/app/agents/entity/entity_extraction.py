from app.models.schemas import AgentFinding
"""
Agent 29 — Entity Extraction Agent
"""

import json
from app.agents.base import BaseAgent, AgentContext
from app.agents.registry import register_agent


@register_agent
class EntityExtractionAgent(BaseAgent):
    agent_id = 29
    agent_name = "Entity Extraction"
    model = "nvidia/nemotron-3-nano-30b-a3b"
    description = "Extracts people, places, organizations from all findings"

    async def run(self, context: AgentContext) -> AgentFinding:
        all_findings = context.previous_findings or []

        entities = []

        def extract_from_item(item, agent_id):
            """Extract entities from a single dict item."""
            if not isinstance(item, dict):
                return
            # Phone numbers
            for key in ["phone_number", "number", "phone", "address"]:
                val = item.get(key)
                if val and isinstance(val, str) and (val.startswith("+") or val.replace(" ","").replace("-","").isdigit() and len(val.replace(" ","").replace("-","")) >= 7):
                    entities.append({"id": str(val), "type": "phone", "name": item.get("name") or item.get("contact") or item.get("display_name", ""), "source_agent": agent_id})
                    break
            # Emails
            for key in ["email", "from", "to"]:
                val = item.get(key)
                if val and isinstance(val, str) and "@" in val and "." in val:
                    entities.append({"id": str(val), "type": "email", "name": item.get("name", ""), "source_agent": agent_id})
                    break
            # People / contacts
            for key in ["name", "contact", "chat_name", "display_name"]:
                val = item.get(key)
                if val and isinstance(val, str) and len(val) > 1:
                    # Skip if it's just a package name or url
                    if not val.startswith("com.") and not val.startswith("http") and "." not in val:
                        entities.append({"id": str(val), "type": "person", "name": str(val), "source_agent": agent_id})
                        break
            # Locations
            lat = item.get("lat") or item.get("latitude")
            lon = item.get("lon") or item.get("lng") or item.get("longitude")
            if lat and lon:
                loc_id = f"{float(lat):.4f},{float(lon):.4f}"
                entities.append({"id": loc_id, "type": "location", "name": item.get("ssid") or item.get("label", ""), "source_agent": agent_id})
            # Apps
            pkg = item.get("package_name") or item.get("package")
            if pkg and isinstance(pkg, str) and (pkg.startswith("com.") or pkg.startswith("org.") or pkg.startswith("net.")):
                entities.append({"id": str(pkg), "type": "app", "name": item.get("app_name", str(pkg)), "source_agent": agent_id})
            # URLs
            url = item.get("url")
            if url and isinstance(url, str) and url.startswith("http"):
                entities.append({"id": str(url), "type": "url", "name": item.get("title", str(url)[:50]), "source_agent": agent_id})

        for f in all_findings:
            fdata = f.get("data", {})
            agent_id = f.get("agent_id")

            if not isinstance(fdata, dict):
                continue

            # Scan all list-valued fields in finding data
            for key, val in fdata.items():
                if isinstance(val, list):
                    for item in val[:50]:  # limit per field
                        extract_from_item(item, agent_id)
                elif isinstance(val, dict):
                    # Scan nested dicts too
                    for k2, v2 in val.items():
                        if isinstance(v2, list):
                            for item in v2[:30]:
                                extract_from_item(item, agent_id)

        # Deduplicate
        seen = set()
        unique_entities = []
        for e in entities:
            eid = e.get("id", "")
            if eid and eid not in seen:
                seen.add(eid)
                unique_entities.append(e)

        data = {
            "entities": unique_entities,
            "entity_count": len(unique_entities),
            "by_type": {},
            "source_agents": list(set(f.get("agent_id") for f in all_findings)),
            "confidence": 0.85 if unique_entities else 0.0,
        }
        # Count by type
        for e in unique_entities:
            t = e.get("type", "unknown")
            data["by_type"][t] = data["by_type"].get(t, 0) + 1

        return self.create_finding(
            finding_type="entity_extraction",
            title=f"Extracted {len(unique_entities)} entities ({', '.join(f'{v} {k}' for k, v in data['by_type'].items())})",
            confidence=0.85 if unique_entities else 0.0,
            data=data,
        )



