from neo4j import GraphDatabase

driver = GraphDatabase.driver('bolt://localhost:7687', auth=('neo4j', 'acpia_secret'))

def run_query(session, query, params=None):
    result = session.run(query, **(params or {}))
    return [dict(r) for r in result]

with driver.session() as session:
    print("=" * 60)
    print("FINAL GRAPH STATE VERIFICATION")
    print("=" * 60)
    
    # Node counts
    result = run_query(session, '''
        MATCH (n)
        WHERE n.investigation_id = $inv_id
        RETURN labels(n) as labels, count(n) as cnt
    ''', {'inv_id': 'INV-6B384E5B3EDD'})
    print("\nNode counts:")
    for r in result:
        print(f"  {r['labels']}: {r['cnt']}")
    
    # Relationship counts by type (using type(r) not r.type)
    result = run_query(session, '''
        MATCH (a)-[r]->(b)
        WHERE a.investigation_id = $inv_id OR b.investigation_id = $inv_id
        RETURN type(r) as rel_type, count(r) as cnt
    ''', {'inv_id': 'INV-6B384E5B3EDD'})
    print("\nRelationship counts:")
    for r in result:
        print(f"  {r['rel_type']}: {r['cnt']}")
    
    # All relationships with details
    result = run_query(session, '''
        MATCH (a)-[r]->(b)
        WHERE a.investigation_id = $inv_id OR b.investigation_id = $inv_id
        RETURN a.id as from_id, labels(a) as from_labels, type(r) as rel_type, r.confidence as conf, r.evidence as ev, b.id as to_id, labels(b) as to_labels
        ORDER BY rel_type, from_id
    ''', {'inv_id': 'INV-6B384E5B3EDD'})
    print("\nAll relationships:")
    for r in result:
        print(f"  {r['from_id']} ({r['from_labels']}) -[{r['rel_type']} (conf={r['conf']})]-> {r['to_id']} ({r['to_labels']})")
        print(f"    Evidence: {r['ev']}")

    # Check for any remaining duplicates
    result = run_query(session, '''
        MATCH (n)
        WHERE n.investigation_id = $inv_id
        WITH n.id as id, count(n) as cnt, collect(n) as nodes
        WHERE cnt > 1
        RETURN id, cnt, labels(nodes[0]) as label
    ''', {'inv_id': 'INV-6B384E5B3EDD'})
    print("\nDuplicate check:")
    for r in result:
        print(f"  ID: {r['id']}, Count: {r['cnt']}, Label: {r['label']}")
    if not result:
        print("  No duplicates found!")

driver.close()
print("\nDone!")