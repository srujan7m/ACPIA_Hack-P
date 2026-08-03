from neo4j import GraphDatabase

driver = GraphDatabase.driver('bolt://localhost:7687', auth=('neo4j', 'acpia_secret'))

with driver.session() as session:
    # Clear all data for investigation
    result = session.run('''
        MATCH (n)
        WHERE n.investigation_id = $inv_id
        DETACH DELETE n
        RETURN count(n) as deleted
    ''', {'inv_id': 'INV-6B384E5B3EDD'})
    print(f"Deleted {result.single()['deleted']} nodes and their relationships")

driver.close()
print("Database cleared for fresh run")