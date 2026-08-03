"""
Neo4j Storage — Entity relationship graph (CASE/UCO ontology)
"""

from neo4j import AsyncGraphDatabase
from typing import Optional, List, Dict
from app.config import Settings


class Neo4jStorage:
    def __init__(self, settings: Settings):
        self.settings = settings
        self.driver = None

    async def connect(self):
        self.driver = AsyncGraphDatabase.driver(
            self.settings.NEO4J_URI,
            auth=(self.settings.NEO4J_USER, self.settings.NEO4J_PASSWORD),
        )
        # Verify connection
        await self.driver.verify_connectivity()
        await self._init_schema()

    async def disconnect(self):
        if self.driver:
            await self.driver.close()

    async def _init_schema(self):
        """Create CASE/UCO ontology constraints and indexes."""
        async with self.driver.session() as session:
            # Unique constraints
            await session.run(
                "CREATE CONSTRAINT IF NOT EXISTS FOR (n:Person) REQUIRE n.id IS UNIQUE"
            )
            await session.run(
                "CREATE CONSTRAINT IF NOT EXISTS FOR (n:Phone) REQUIRE n.number IS UNIQUE"
            )
            await session.run(
                "CREATE CONSTRAINT IF NOT EXISTS FOR (n:Email) REQUIRE n.address IS UNIQUE"
            )
            await session.run(
                "CREATE CONSTRAINT IF NOT EXISTS FOR (n:Location) REQUIRE n.id IS UNIQUE"
            )
            await session.run(
                "CREATE CONSTRAINT IF NOT EXISTS FOR (n:Device) REQUIRE n.id IS UNIQUE"
            )
            await session.run(
                "CREATE CONSTRAINT IF NOT EXISTS FOR (n:Account) REQUIRE n.id IS UNIQUE"
            )
            await session.run(
                "CREATE CONSTRAINT IF NOT EXISTS FOR (n:Message) REQUIRE n.id IS UNIQUE"
            )
            await session.run(
                "CREATE CONSTRAINT IF NOT EXISTS FOR (n:Call) REQUIRE n.id IS UNIQUE"
            )

    ALLOWED_LABELS = frozenset({
        "Person", "Phone", "Email", "Location", "Device", "Account",
        "Message", "Call", "Organization", "Entity", "App", "URL",
    })

    async def create_entity(self, entity: Dict) -> Dict:
        """Create or update an entity node."""
        entity_type = entity.get("type", "Unknown")
        labels = {
            "person": "Person", "phone": "Phone", "email": "Email",
            "location": "Location", "device": "Device", "account": "Account",
            "message": "Message", "call": "Call", "organization": "Organization",
            "app": "App", "url": "URL",
        }
        label = labels.get(entity_type.lower(), "Entity")
        # Validate label against whitelist to prevent Cypher injection
        if label not in self.ALLOWED_LABELS:
            label = "Entity"

        query = f"""
        MERGE (n:{label} {{id: $id}})
        SET n += $properties
        SET n.updated_at = datetime()
        RETURN n
        """

        async with self.driver.session() as session:
            result = await session.run(
                query, id=entity["id"], properties=entity
            )
            record = await result.single()
            return dict(record["n"]) if record else entity

    async def create_relationship(self, rel: Dict) -> Dict:
        """Create a relationship between two entities with semantic type."""
        rel_type = rel.get("relationship_type", "RELATED").upper()
        # Sanitize relationship type for Cypher
        rel_type = "".join(c for c in rel_type if c.isalnum() or c == "_")
        
        query = f"""
        MATCH (a {{id: $from_id}})
        MATCH (b {{id: $to_id}})
        MERGE (a)-[r:{rel_type}]->(b)
        SET r.confidence = $confidence
        SET r.evidence = $evidence
        SET r.evidence_type = $evidence_type
        SET r.description = $description
        SET r.source_agent = $source_agent
        SET r.investigation_id = $investigation_id
        SET r.created_at = datetime()
        RETURN type(r) as rel_type, r
        """

        async with self.driver.session() as session:
            result = await session.run(
                query,
                from_id=rel["from_id"],
                to_id=rel["to_id"],
                confidence=rel.get("confidence", 0.0),
                evidence=rel.get("evidence", ""),
                evidence_type=rel.get("evidence_type", ""),
                description=rel.get("description", ""),
                source_agent=rel.get("source_agent", 0),
                investigation_id=rel.get("investigation_id", ""),
            )
            record = await result.single()
            return dict(record) if record else rel

    async def get_entity_graph(self, investigation_id: str, depth: int = 2) -> Dict:
        """Get entity graph for visualization."""
        query = """
        MATCH (n)-[r]-(m)
        WHERE n.investigation_id = $inv_id OR m.investigation_id = $inv_id
        RETURN n, r, m
        LIMIT 500
        """

        async with self.driver.session() as session:
            result = await session.run(query, inv_id=investigation_id)
            nodes = {}
            edges = []

            async for record in result:
                n = record["n"]
                m = record["m"]
                r = record["r"]

                # Add nodes
                n_id = n.get("id", str(n.id))
                m_id = m.get("id", str(m.id))

                nodes[n_id] = {
                    "id": n_id,
                    "label": list(n.labels)[0] if n.labels else "Entity",
                    "properties": dict(n),
                }
                nodes[m_id] = {
                    "id": m_id,
                    "label": list(m.labels)[0] if m.labels else "Entity",
                    "properties": dict(m),
                }

                # Add edge
                edges.append({
                    "source": n_id,
                    "target": m_id,
                    "type": r.type,
                    "properties": dict(r),
                })

            return {
                "nodes": list(nodes.values()),
                "edges": edges,
                "node_count": len(nodes),
                "edge_count": len(edges),
            }

    async def query_cypher(self, query: str, params: Dict = None) -> List[Dict]:
        """Execute a raw Cypher query."""
        async with self.driver.session() as session:
            result = await session.run(query, **(params or {}))
            return [dict(record) async for record in result]
