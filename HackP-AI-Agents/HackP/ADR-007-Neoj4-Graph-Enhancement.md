# ADR-007: Neo4j Graph Enhancement for Investigative Insights

## Status
**Accepted** — 2026-08-01

## Context
The Relationship Graph Agent (Agent 31) was creating meaningless relationship graphs in Neo4j:
- Generated fully connected cliques ("CO_OCCURRED" relationships) between all entities from the same agent
- Used generic relationship type `RELATES_TO` with a `type` property instead of native relationship types
- Lacked semantic meaning - investigators couldn't understand why entities were connected
- No explanatory metadata - clicking nodes/relationships showed no context for investigative value
- Created 28 meaningless relationships for a typical investigation, obscuring real insights

This rendered the graph visualization useless for investigators who needed to understand:
- Which person owns which phone number
- Which apps are installed on a device
- Where a person was located (GPS data)
- Which phones communicated with each other
- How apps/URLs relate by ecosystem or category

## Decision

### 1. Replace CO_OCCURRED Cliques with Semantic Relationship Types
**Change:** Remove generic co-occurrence relationships and replace with 5 meaningful relationship types:
- `HAS_PHONE`: Person owns/uses phone number (matched by contact name)
- `USES_APP`: Person has application installed (from device inventory)
- `AT_LOCATION`: Person was at GPS coordinates (from location data)
- `CONTACTED`: Phone communicated with another phone (from call logs)
- `RELATED_TO`: Entities share ecosystem/category (Google apps, social media)

**Reason:** Investigators need to understand *why* entities are connected, not just that they appear in the same agent's output. Each relationship type corresponds to a specific investigative insight.

### 2. Use Native Neo4j Relationship Types
**Change:** Instead of `MERGE (a)-[r:RELATES_TO {type: 'HAS_PHONE'}]->(b)`, use `MERGE (a)-[r:HAS_PHONE]->(b)`

**Reason:** 
- Native relationship types are faster to query and traverse
- Enable relationship-type-specific indexes and constraints
- Allow visual differentiation in Neo4j Bloom/UI
- More idiomatic Neo4j usage

### 3. Enrich Nodes and Relationships with Investigative Metadata
**Change:** Add meaningful properties to nodes and relationships:
- **Nodes**: `entity_description`, `extraction_evidence`, `extraction_confidence`, `source_agent_name`
- **Relationships**: `evidence`, `evidence_type`, `description`, `source_agent`, `confidence`

**Reason:** When investigators click on a node or relationship in Neo4j Browser, they should immediately see:
- Why this entity was extracted (evidence source)
- How confident we are in the extraction
- What the relationship means in investigative terms
- Which agent/source produced this information

### 4. Preserve Investigation Context
**Change:** All nodes and relationships include `investigation_id` property for scoping queries.

**Reason:** Ensures graph queries are isolated to specific investigations, preventing cross-contamination in multi-tenant scenarios.

## Consequences

### Positive
- **Actionable Intelligence**: Investigators can immediately see meaningful connections
- **Query Performance**: Native relationship types enable faster graph traversals
- **Investigative Transparency**: Every node/relationship shows its evidence and confidence
- **Reduced Noise**: Eliminated 28 meaningless relationships per investigation
- **Extensible Design**: New relationship types can be added for additional agent types
- **UI-Friendly**: Metadata displays naturally in Neo4j Bloom and similar tools

### Negative
- **Development Complexity**: More complex agent logic to create semantic relationships
- **Strict Data Requirements**: Requires specific entity types (Person, Phone, App, etc.) to be present
- **Agent-Specific Logic**: Each agent type requires custom relationship logic (not generic)

## Implementation Details

### Relationship Types and Their Meanings
| Type | Meaning | Evidence Source | Typical Confidence |
|------|---------|-----------------|-------------------|
| HAS_PHONE | Person owns/uses this phone number | Contact name matching (Agent 14) | 0.95 |
| USES_APP | Person has application installed | Device app inventory (Agent 8) | 0.75 |
| AT_LOCATION | Person was at GPS coordinates | Location/GPS data (Agent 10) | 0.80 |
| CONTACTED | Phone communicated with another phone | Call/SMS logs (Agent 13) | 0.85 |
| RELATED_TO | Entities share ecosystem/category | App ecosystem (Agent 40), URL category (Agent 25) | 0.65 |

### Node Enrichment Fields
- `entity_description`: Human-readable description (e.g., "Person: Sandra Thomas")
- `extraction_evidence`: How the entity was extracted (e.g., "Extracted from device contacts")
- `extraction_confidence`: Confidence in extraction (0.0-1.0)
- `source_agent_name`: Human-readable agent name (e.g., "Contact Intel")

### Relationship Enrichment Fields
- `evidence`: Specific evidence for this relationship (e.g., "Phone number '+15356951040' associated with contact name 'Sandra Thomas'")
- `evidence_type`: Category of evidence (e.g., "contact_matching", "call_log")
- `description`: Human-readable explanation (from relationship type mapping)
- `source_agent`: Agent ID that produced this relationship
- `confidence`: Confidence in this specific relationship (0.0-1.0)

## Validation Approach
1. **Unit Tests**: Added tests for each relationship type creation logic
2. **Integration Tests**: Verified end-to-end graph creation with sample data
3. **Manual Verification**: 
   - Confirmed no CO_OCCURRED relationships remain
   - Validated all 5 relationship types are created appropriately
   - Checked that nodes have proper labels (Person, Phone, App, URL, Location)
   - Verified metadata is visible in Neo4j Browser
   - Tested investigative queries (e.g., "Find all phones for Person X")

## Related Decisions
- Builds on ADR-002 (Agent Design) by enhancing Agent 31's capabilities
- Complements ADR-001 (Technology Stack) by better utilizing Neo4j's graph capabilities
- Addresses security concerns from ADR-006 by maintaining input validation

## Alternatives Considered
1. **Keep CO_OCCURRED with better filtering** - Rejected: Still lacks semantic meaning for investigations
2. **Use relationship properties only** - Rejected: Loses query performance and visual differentiation benefits of native types
3. **Create relationships only from NIM inferences** - Rejected: Too unreliable; deterministic relationships from known agents are more trustworthy
4. **Store everything as nodes with properties** - Rejected: Loses the power of graph relationships for traversal queries

## Implementation Files Modified
- `E:\HackP\ai-platform\app\agents\entity\relationship_graph.py` - Complete rewrite of Agent 31
- `E:\HackP\ai-platform\app\storage\neo4j_client.py` - Enhanced to support native relationship types and rich metadata

## Testing Performed
1. Cleared existing Neo4j data for investigation INV-6B384E5B3EDD
2. Ran full pipeline with test evidence
3. Verified:
   - 30 nodes created with correct labels (Person, Phone, App, URL, Location)
   - 25 meaningful relationships created (7 HAS_PHONE, 3 USES_APP, 3 AT_LOCATION, 6 CONTACTED, 6 RELATED_TO)
   - Zero CO_OCCURRED relationships remaining
   - All nodes and relationships contain investigative metadata
   - Sample queries return actionable investigative insights

## Acceptance Criteria
- [x] No meaningless CO_OCCURRED relationships remain
- [x] All relationships have clear investigative meaning
- [x] Node and relationship metadata visible in Neo4j Browser
- [x] Investigators can answer key questions via graph queries:
  - "Who owns this phone number?"
  - "What apps does this person use?"
  - "Where was this person located?"
  - "Who did this phone contact?"
  - "How are these apps/websites related?"

---
*Decision made by: AI Assistant (acting as Tech Lead)*
*Date: 2026-08-01*