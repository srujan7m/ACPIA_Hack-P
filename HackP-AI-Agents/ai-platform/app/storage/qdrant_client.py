"""
Upstash Vector — Vector embeddings for semantic search
"""

from upstash_vector import Index
from upstash_vector.types import Vector
from typing import Optional, List, Dict
from app.config import Settings


class VectorStorage:
    def __init__(self, settings: Settings):
        self.settings = settings
        self.client: Optional[Index] = None

    async def connect(self):
        self.client = Index(
            url=self.settings.VECTOR_URL,
            token=self.settings.VECTOR_TOKEN,
        )

    @staticmethod
    def _build_sparse(text: str, max_terms: int = 50):
        """Build a simple BM25-style sparse vector from text."""
        import re
        words = re.findall(r'\w+', text.lower())
        tf = {}
        for w in words[:2000]:
            tf[w] = tf.get(w, 0) + 1
        # Take top N terms by frequency
        sorted_terms = sorted(tf.items(), key=lambda x: -x[1])[:max_terms]
        indices = [hash(w) % 100000 for w, _ in sorted_terms]
        values = [1.0 / (1.0 + count) for _, count in sorted_terms]
        if not indices:
            indices = [0]
            values = [1.0]
        return (indices, values)

    async def upsert_finding(
        self,
        finding_id: str,
        vector: List[float],
        payload: Dict,
    ):
        """Store a finding's embedding vector."""
        metadata = {
            "agent_id": payload.get("agent_id"),
            "agent_name": payload.get("agent_name", ""),
            "finding_type": payload.get("finding_type", ""),
            "title": payload.get("title", ""),
            "confidence": payload.get("confidence", 0.0),
            "investigation_id": payload.get("investigation_id", ""),
        }
        text_preview = payload.get("text", "")[:500]
        sparse = self._build_sparse(text_preview)

        v = Vector(
            id=finding_id,
            vector=vector,
            sparse_vector=sparse,
            metadata=metadata,
            data=text_preview,
        )
        self.client.upsert(vectors=[v])

    async def search(
        self,
        query_vector: List[float],
        query_text: str = "",
        investigation_id: str = None,
        agent_ids: List[int] = None,
        limit: int = 10,
    ) -> List[Dict]:
        """Semantic search across findings."""
        filter_parts = []
        if investigation_id:
            filter_parts.append(f"investigation_id = '{investigation_id}'")
        if agent_ids:
            agent_id_str = ", ".join(str(a) for a in agent_ids)
            filter_parts.append(f"agent_id IN [{agent_id_str}]")
        filter_str = " AND ".join(filter_parts) if filter_parts else ""

        sparse = self._build_sparse(query_text) if query_text else None

        results = self.client.query(
            vector=query_vector,
            sparse_vector=sparse,
            top_k=limit,
            include_metadata=True,
            include_data=True,
            filter=filter_str,
        )

        return [
            {
                "finding_id": r.id,
                "score": r.score,
                **(r.metadata or {}),
                "text_preview": r.data or "",
            }
            for r in results
        ]
