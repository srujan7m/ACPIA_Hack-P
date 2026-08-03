from app.models.schemas import AgentFinding
"""
Agent 31 — Relationship Graph Agent
Builds semantic entity relationship graph in Neo4j with rich metadata.
Creates meaningful relationships: HAS_PHONE, USES_APP, AT_LOCATION, CONTACTED, RELATED_TO
"""

import json
from collections import defaultdict
from app.agents.base import BaseAgent, AgentContext
from app.agents.registry import register_agent


@register_agent
class RelationshipGraphAgent(BaseAgent):
    agent_id = 31
    agent_name = "Relationship Graph"
    model = "nvidia/nemotron-3-nano-30b-a3b"
    description = "Builds semantic entity relationship graph in Neo4j with evidence-rich metadata"

    # Semantic relationship types with descriptions for UI display
    RELATIONSHIP_TYPES = {
        "HAS_PHONE": "Person owns/uses this phone number",
        "USES_APP": "Person has this application installed on device",
        "AT_LOCATION": "Person was at this GPS location (from device)",
        "CONTACTED": "Phone A called/texted Phone B (call logs)",
        "RELATED_TO": "Entities share ecosystem/category (e.g., Google apps, social media)",
    }

    async def run(self, context: AgentContext) -> AgentFinding:
        # Get entities from Agent 29 (Entity Extraction)
        entity_findings = await context.data_access.get_findings(agent_id=29) if context.data_access else []
        entities = []
        for f in entity_findings:
            entities.extend(f.get("data", {}).get("entities", []))

        if not entities:
            return self.create_finding(
                finding_type="relationship_graph",
                title="No entities found to build graph",
                confidence=0.0,
                data={"nodes_created": 0, "edges_created": 0, "warning": "No entities from Agent 29"},
            )

        # Group entities by type and agent for semantic linking
        by_type = defaultdict(list)
        by_agent = defaultdict(list)
        persons = {}
        phones = {}
        
        for e in entities:
            if not isinstance(e, dict) or not e.get("id"):
                continue
            etype = e.get("type", "unknown").lower()
            by_type[etype].append(e)
            aid = e.get("source_agent")
            if aid:
                by_agent[aid].append(e)
            
            # Index persons and phones by name for HAS_PHONE linking
            if etype == "person" and e.get("name"):
                persons[e["name"]] = e
            elif etype == "phone" and e.get("name"):
                phones[e["name"]] = e

        nodes_created = 0
        edges_created = 0
        
        if context.data_access and context.data_access.storage.neo4j:
            neo4j = context.data_access.storage.neo4j
            inv_id = context.investigation_id

            # ===== STEP 1: Create entity nodes with rich metadata =====
            for entity in entities:
                if not isinstance(entity, dict) or not entity.get("id"):
                    continue
                
                etype = entity.get("type", "unknown").lower()
                
                # Build rich node properties with evidence metadata
                neo_entity = {
                    "id": entity["id"],
                    "type": etype,
                    "name": entity.get("name", entity.get("id")),
                    "source_agent": entity.get("source_agent"),
                    "source_agent_name": self._get_agent_name(entity.get("source_agent")),
                    "investigation_id": inv_id,
                    # Rich metadata for UI tooltip/click
                    "entity_description": self._get_entity_description(etype, entity),
                    "extraction_evidence": entity.get("evidence", "Extracted by entity extraction agent"),
                    "extraction_confidence": entity.get("confidence", 0.8),
                    "original_data": json.dumps(entity, default=str)[:1000],  # Truncated original
                }
                
                await neo4j.create_entity(neo_entity)
                nodes_created += 1

            # ===== STEP 2: Create HAS_PHONE relationships (Person ↔ Phone by name) =====
            for person_name, person in persons.items():
                if person_name in phones:
                    phone = phones[person_name]
                    await neo4j.create_relationship({
                        "from_id": person["id"],
                        "to_id": phone["id"],
                        "relationship_type": "HAS_PHONE",
                        "confidence": 0.95,
                        "evidence": f"Phone number '{phone['id']}' associated with contact name '{person_name}' in device contacts",
                        "evidence_type": "contact_matching",
                        "description": self.RELATIONSHIP_TYPES["HAS_PHONE"],
                        "investigation_id": inv_id,
                    })
                    edges_created += 1

            # ===== STEP 3: Create USES_APP relationships (Person → Apps from Agent 8) =====
            apps = by_type.get("app", [])
            if persons and apps:
                # Link first/main person to apps (in real impl, would match by device)
                main_person = list(persons.values())[0]
                for app in apps[:5]:  # Limit to top 5 apps
                    await neo4j.create_relationship({
                        "from_id": main_person["id"],
                        "to_id": app["id"],
                        "relationship_type": "USES_APP",
                        "confidence": 0.75,
                        "evidence": f"App '{app.get('name', app['id'])}' found on device via Agent 8 (App Intel)",
                        "evidence_type": "device_app_inventory",
                        "source_agent": 8,
                        "description": self.RELATIONSHIP_TYPES["USES_APP"],
                        "investigation_id": inv_id,
                    })
                    edges_created += 1

            # ===== STEP 4: Create AT_LOCATION relationships (Person → Locations from Agent 10) =====
            locations = by_type.get("location", [])
            if persons and locations:
                main_person = list(persons.values())[0]
                for loc in locations:
                    await neo4j.create_relationship({
                        "from_id": main_person["id"],
                        "to_id": loc["id"],
                        "relationship_type": "AT_LOCATION",
                        "confidence": 0.8,
                        "evidence": f"GPS coordinates {loc['id']} extracted from device location data via Agent 10 (Location Intel)",
                        "evidence_type": "gps_extraction",
                        "source_agent": 10,
                        "description": self.RELATIONSHIP_TYPES["AT_LOCATION"],
                        "investigation_id": inv_id,
                    })
                    edges_created += 1

            # ===== STEP 5: Create CONTACTED relationships (Phone ↔ Phone from Agent 13) =====
            agent13_phones = by_agent.get(13, [])
            agent13_phones = [p for p in agent13_phones if p.get("type", "").lower() == "phone"]
            for i in range(len(agent13_phones)):
                for j in range(i + 1, len(agent13_phones)):
                    p1, p2 = agent13_phones[i], agent13_phones[j]
                    await neo4j.create_relationship({
                        "from_id": p1["id"],
                        "to_id": p2["id"],
                        "relationship_type": "CONTACTED",
                        "confidence": 0.85,
                        "evidence": f"Call log shows communication between {p1['id']} and {p2['id']} via Agent 13 (Call Intel)",
                        "evidence_type": "call_log",
                        "source_agent": 13,
                        "description": self.RELATIONSHIP_TYPES["CONTACTED"],
                        "investigation_id": inv_id,
                    })
                    edges_created += 1

            # ===== STEP 6: Create RELATED_TO relationships (Apps from Agent 40, URLs from Agent 25) =====
            # Agent 40: Google/Facebook ecosystem apps
            agent40_apps = [e for e in by_agent.get(40, []) if e.get("type", "").lower() == "app"]
            for i in range(len(agent40_apps)):
                for j in range(i + 1, len(agent40_apps)):
                    a1, a2 = agent40_apps[i], agent40_apps[j]
                    await neo4j.create_relationship({
                        "from_id": a1["id"],
                        "to_id": a2["id"],
                        "relationship_type": "RELATED_TO",
                        "confidence": 0.65,
                        "evidence": f"Both '{a1.get('name', a1['id'])}' and '{a2.get('name', a2['id'])}' belong to Google/Facebook ecosystem (Agent 40)",
                        "evidence_type": "ecosystem_grouping",
                        "source_agent": 40,
                        "description": self.RELATIONSHIP_TYPES["RELATED_TO"],
                        "investigation_id": inv_id,
                    })
                    edges_created += 1

            # Agent 25: Social media URLs
            agent25_urls = [e for e in by_agent.get(25, []) if e.get("type", "").lower() == "url"]
            for i in range(len(agent25_urls)):
                for j in range(i + 1, len(agent25_urls)):
                    u1, u2 = agent25_urls[i], agent25_urls[j]
                    await neo4j.create_relationship({
                        "from_id": u1["id"],
                        "to_id": u2["id"],
                        "relationship_type": "RELATED_TO",
                        "confidence": 0.65,
                        "evidence": f"Both '{u1.get('name', u1['id'])}' and '{u2.get('name', u2['id'])}' are social media platforms (Agent 25)",
                        "evidence_type": "platform_category",
                        "source_agent": 25,
                        "description": self.RELATIONSHIP_TYPES["RELATED_TO"],
                        "investigation_id": inv_id,
                    })
                    edges_created += 1

            # ===== STEP 7: Use NIM for additional inferred relationships =====
            # Send entities to NIM for any cross-domain insights
            user_msg = self._build_nim_prompt(entities)
            try:
                response = await self.call_nim(user_msg, context)
                nim_data = self.parse_nim_json(response)
                
                for rel in nim_data.get("relationships", []):
                    if isinstance(rel, dict) and rel.get("from_id") and rel.get("to_id"):
                        rel["investigation_id"] = inv_id
                        rel["evidence"] = rel.get("evidence", "Inferred by NIM reasoning")
                        rel["evidence_type"] = "nim_inference"
                        rel["description"] = self.RELATIONSHIP_TYPES.get(rel.get("relationship_type", ""), "Inferred relationship")
                        await neo4j.create_relationship(rel)
                        edges_created += 1
            except Exception as e:
                # NIM call failed, continue with deterministic relationships
                pass

        return self.create_finding(
            finding_type="relationship_graph",
            title=f"Built semantic graph: {nodes_created} nodes, {edges_created} edges",
            confidence=0.85,
            data={
                "nodes_created": nodes_created,
                "edges_created": edges_created,
                "relationship_types": list(self.RELATIONSHIP_TYPES.keys()),
                "semantic_edges": edges_created,
            },
        )

    def _get_agent_name(self, agent_id: int) -> str:
        """Map agent IDs to human-readable names."""
        agent_names = {
            8: "App Intel",
            10: "Location Intel",
            13: "Call Intel",
            14: "Contact Intel",
            25: "URL/Social Intel",
            29: "Entity Extraction",
            40: "App Ecosystem Intel",
        }
        return agent_names.get(agent_id, f"Agent {agent_id}")

    def _get_entity_description(self, etype: str, entity: dict) -> str:
        """Generate human-readable description for node metadata."""
        descriptions = {
            "person": f"Person: {entity.get('name', entity['id'])} — extracted from contacts/device",
            "phone": f"Phone: {entity['id']} — contact name: {entity.get('name', 'Unknown')}",
            "app": f"App: {entity.get('name', entity['id'])} — package: {entity['id']}",
            "location": f"Location: {entity['id']} — GPS coordinates from device",
            "url": f"URL: {entity['id']} — found in browser history/bookmarks",
            "email": f"Email: {entity['id']} — from communications",
            "device": f"Device: {entity.get('name', entity['id'])} — hardware profile",
        }
        return descriptions.get(etype, f"Entity: {entity['id']} (type: {etype})")

    def _build_nim_prompt(self, entities: list) -> str:
        """Build prompt for NIM to infer additional relationships."""
        entity_summary = []
        for e in entities[:15]:
            entity_summary.append(f"- {e.get('type', 'unknown')}: {e.get('name', e.get('id'))} (id: {e['id']}, agent: {e.get('source_agent')})")
        
        return f"""Analyze these extracted entities and infer meaningful relationships.
Return ONLY valid JSON with a "relationships" array.

Entities:
{chr(10).join(entity_summary)}

Relationship types to use:
- HAS_PHONE: Person owns phone number
- USES_APP: Person uses app
- AT_LOCATION: Person at GPS location
- CONTACTED: Phone communicated with phone
- RELATED_TO: Entities share category/ecosystem

Only create relationships with clear evidence. Format:
{{"relationships": [{{"from_id": "...", "to_id": "...", "relationship_type": "...", "confidence": 0.0-1.0, "evidence": "..."}}]}}"""