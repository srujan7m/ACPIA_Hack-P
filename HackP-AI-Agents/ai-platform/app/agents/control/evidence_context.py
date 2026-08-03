"""
Agent 4 — Evidence Context Agent
Retrieves relevant case artifacts using embeddings
"""

import json
from app.agents.base import BaseAgent, AgentContext
from app.models.schemas import AgentFinding
from app.agents.registry import register_agent


@register_agent
class EvidenceContextAgent(BaseAgent):
    agent_id = 4
    agent_name = "Evidence Context"
    model = "nvidia/llama-nemotron-embed-1b-v2"
    description = "Retrieves relevant evidence using RAG + embeddings"

    async def run(self, context: AgentContext) -> AgentFinding:
        # Build query text from investigation context
        query_text = f"Investigation {context.investigation_id}: child safety threats grooming patterns"

        # Use semantic search if available
        search_results = []
        if context.data_access:
            search_results = await context.data_access.semantic_search(query_text, limit=10)

        # Generate embedding for the query
        embedding = await self.nim.embed_with_agent(
            agent_id=self.agent_id,
            text=query_text,
        )

        data = {
            "query": query_text,
            "embedding_dim": len(embedding),
            "semantic_results_count": len(search_results),
            "semantic_results": search_results[:5] if search_results else [],
            "confidence": 0.85,
        }

        return self.create_finding(
            finding_type="evidence_context",
            title=f"Generated {len(embedding)}-dim embedding, found {len(search_results)} semantic matches",
            confidence=0.85,
            data=data,
        )



