"""
Data Access Layer — Cross-agent data reading
"""

from typing import List, Dict, Optional
from app.storage.manager import StorageManager
from app.nim.client import NIMClient


class DataAccessLayer:
    """Provides read access to all agent findings."""

    def __init__(self, storage: StorageManager, investigation_id: str, nim_client: NIMClient):
        self.storage = storage
        self.investigation_id = investigation_id
        self.nim = nim_client

    async def get_findings(
        self,
        agent_id: int,
        finding_type: str = None,
        limit: int = 100,
    ) -> List[Dict]:
        """Get findings from a specific agent."""
        if not self.storage.mongo:
            return []
        return await self.storage.mongo.get_findings(
            self.investigation_id,
            agent_id=agent_id,
            finding_type=finding_type,
            limit=limit,
        )

    async def get_all_findings(self, limit: int = 500) -> List[Dict]:
        """Get all findings across all agents."""
        if not self.storage.mongo:
            return []
        return await self.storage.mongo.get_findings(
            self.investigation_id,
            limit=limit,
        )

    async def graph_query(self, query: str, params: Dict = None) -> List[Dict]:
        """Run a Cypher query against Neo4j."""
        return await self.storage.neo4j.query_cypher(query, params)

    async def get_entity_graph(self, depth: int = 2) -> Dict:
        """Get entity relationship graph."""
        return await self.storage.neo4j.get_entity_graph(
            self.investigation_id, depth
        )

    async def semantic_search(self, query_text: str, agent_ids: List[int] = None, limit: int = 10) -> List[Dict]:
        """Semantic search across all findings."""
        embedding = await self.nim.embed_single(query_text)
        return await self.storage.vector.search(
            query_vector=embedding,
            investigation_id=self.investigation_id,
            agent_ids=agent_ids,
            limit=limit,
        )

    async def get_partial_findings(self, agent_id: int) -> List[Dict]:
        """Get partial results from a still-running agent."""
        if not self.storage.mongo:
            return []
        return await self.storage.mongo.get_partial_findings(
            self.investigation_id, agent_id
        )

    async def cross_reference(self, finding_ids: List[str]) -> List[Dict]:
        """Find connections between findings."""
        if not self.storage.mongo:
            return []
        findings = []
        for fid in finding_ids:
            f = await self.storage.mongo.get_finding(self.investigation_id, fid)
            if f:
                findings.append(f)

        all_evidence = set()
        for f in findings:
            all_evidence.update(f.get("evidence_ids", []))

        return [
            {"finding_id": f["finding_id"], "shared_evidence": all_evidence}
            for f in findings
        ]
