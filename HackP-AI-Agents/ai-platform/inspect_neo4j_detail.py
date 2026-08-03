from neo4j import GraphDatabase

driver = GraphDatabase.driver('bolt://localhost:7687', auth=('neo4j', 'acpia_secret'))
with driver.session() as session:
    # Get all nodes with their properties
    result = session.run('MATCH (n) RETURN n.id as id, labels(n) as labels, n')
    print('All nodes:')
    for r in result:
        node = r['n']
        props = dict(node)
        print(f'  ID: {r["id"]}, Labels: {r["labels"]}, Props: {props}')
    
    print('\nAll relationships:')
    result = session.run('MATCH (a)-[r]->(b) RETURN a.id as from_id, type(r) as type, r.confidence as conf, r.evidence as ev, b.id as to_id')
    for r in result:
        print(f'  {r["from_id"]} -[{r["type"]} (conf={r["conf"]}, ev={r["ev"]})]-> {r["to_id"]}')

driver.close()