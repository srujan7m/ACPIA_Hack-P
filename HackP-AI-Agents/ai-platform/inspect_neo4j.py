from neo4j import GraphDatabase

driver = GraphDatabase.driver('bolt://localhost:7687', auth=('neo4j', 'acpia_secret'))
with driver.session() as session:
    result = session.run('CALL db.labels()')
    labels = [r['label'] for r in result]
    print('Labels:', labels)
    for label in labels:
        count = session.run(f'MATCH (n:{label}) RETURN count(n) as c').single()['c']
        print(f'  {label}: {count}')
    
    result = session.run('CALL db.relationshipTypes()')
    rel_types = [r['relationshipType'] for r in result]
    print('Relationship types:', rel_types)
    for rt in rel_types:
        count = session.run(f'MATCH ()-[r:{rt}]->() RETURN count(r) as c').single()['c']
        print(f'  {rt}: {count}')
    
    result = session.run('''
        MATCH (n)
        WITH n.id as id, count(n) as cnt, collect(n) as nodes
        WHERE cnt > 1
        RETURN id, cnt, labels(nodes[0]) as label
    ''')
    print('\nDuplicate nodes (same id):')
    for r in result:
        print(f'  ID: {r["id"]}, Count: {r["cnt"]}, Label: {r["label"]}')
    
    result = session.run('MATCH (n) WHERE n.investigation_id IS NOT NULL RETURN DISTINCT n.investigation_id as inv_id, count(n) as cnt')
    print('\nInvestigation IDs:')
    for r in result:
        print(f'  {r["inv_id"]}: {r["cnt"]} nodes')

driver.close()