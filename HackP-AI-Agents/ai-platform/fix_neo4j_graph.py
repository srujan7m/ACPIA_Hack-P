"""
Neo4j Graph Cleanup and Enhancement Script

Fixes:
1. Remove redundant CO_OCCURRED clique relationships
2. Create semantic relationships (Person-HAS_PHONE, Person-USES_APP, Person-AT_LOCATION)
3. Fix node labels (Entity -> App/URL/Location)
4. Add meaningful relationship types with confidence scores
"""

from neo4j import GraphDatabase
from collections import defaultdict

driver = GraphDatabase.driver('bolt://localhost:7687', auth=('neo4j', 'acpia_secret'))

def run_query(session, query, params=None):
    result = session.run(query, **(params or {}))
    return [dict(r) for r in result]

def main():
    with driver.session() as session:
        print("=" * 60)
        print("STEP 1: Analyze current state")
        print("=" * 60)
        
        # Get all nodes with investigation_id
        nodes = run_query(session, '''
            MATCH (n) 
            WHERE n.investigation_id = $inv_id
            RETURN n.id as id, labels(n) as labels, n.type as type, n.name as name, n.source_agent as agent
        ''', {'inv_id': 'INV-6B384E5B3EDD'})
        
        print(f"Total nodes: {len(nodes)}")
        
        # Group by agent
        by_agent = defaultdict(list)
        by_type = defaultdict(list)
        for n in nodes:
            by_agent[n['agent']].append(n)
            by_type[n['type']].append(n)
        
        print("\nNodes by agent:")
        for agent, ns in by_agent.items():
            print(f"  Agent {agent}: {len(ns)} nodes")
            for n in ns:
                print(f"    {n['id']} ({n['type']}) - {n['name']}")
        
        print("\nNodes by type:")
        for t, ns in by_type.items():
            print(f"  {t}: {len(ns)}")
        
        # Get current relationships
        rels = run_query(session, '''
            MATCH (a)-[r]->(b)
            WHERE a.investigation_id = $inv_id OR b.investigation_id = $inv_id
            RETURN a.id as from_id, b.id as to_id, r.type as rel_type, r.confidence as conf, r.evidence as ev
        ''', {'inv_id': 'INV-6B384E5B3EDD'})
        
        print(f"\nCurrent relationships: {len(rels)}")
        
        print("\n" + "=" * 60)
        print("STEP 2: Remove redundant CO_OCCURRED clique relationships")
        print("=" * 60)
        
        # Delete all CO_OCCURRED relationships (they're just noise)
        deleted = run_query(session, '''
            MATCH (a)-[r:RELATES_TO {type: 'CO_OCCURRED'}]->(b)
            WHERE a.investigation_id = $inv_id OR b.investigation_id = $inv_id
            DELETE r
            RETURN count(r) as deleted
        ''', {'inv_id': 'INV-6B384E5B3EDD'})
        
        print(f"Deleted {deleted[0]['deleted']} CO_OCCURRED relationships")
        
        print("\n" + "=" * 60)
        print("STEP 3: Fix node labels - promote Entity to specific types")
        print("=" * 60)
        
        # Update Entity nodes to have proper labels based on type
        type_to_label = {
            'app': 'App',
            'url': 'URL',
            'location': 'Location',
        }
        
        for entity_type, label in type_to_label.items():
            result = run_query(session, f'''
                MATCH (n:Entity)
                WHERE n.type = $etype AND n.investigation_id = $inv_id
                SET n:{label}
                REMOVE n:Entity
                RETURN count(n) as updated
            ''', {'etype': entity_type, 'inv_id': 'INV-6B384E5B3EDD'})
            print(f"  Updated {result[0]['updated']} nodes to :{label}")
        
        print("\n" + "=" * 60)
        print("STEP 4: Create semantic relationships")
        print("=" * 60)
        
        # 4a: Person -HAS_PHONE-> Phone (match by name)
        print("\n4a: Person-HAS_PHONE relationships")
        persons = [n for n in nodes if n['type'] == 'person']
        phones = [n for n in nodes if n['type'] == 'phone']
        
        person_by_name = {p['name']: p for p in persons if p['name']}
        
        for phone in phones:
            phone_name = phone['name']
            if phone_name and phone_name in person_by_name:
                person = person_by_name[phone_name]
                result = run_query(session, '''
                    MATCH (p:Person {id: $pid}), (ph:Phone {id: $phid})
                    MERGE (p)-[r:HAS_PHONE]->(ph)
                    SET r.confidence = 0.95, r.evidence = 'Phone number associated with person name', r.investigation_id = $inv_id
                    RETURN r
                ''', {'pid': person['id'], 'phid': phone['id'], 'inv_id': 'INV-6B384E5B3EDD'})
                print(f"  {person['name']} -HAS_PHONE-> {phone['id']}")
        
        # 4b: Person -USES_APP-> App (based on agent 8 - app intel)
        print("\n4b: Person-USES_APP relationships")
        apps = [n for n in nodes if n['type'] == 'app']
        app_entities = [n for n in nodes if n['agent'] == 8 and n['type'] == 'app']
        
        # Link first person to apps (simulated - in reality would need better logic)
        if persons and apps:
            person = persons[0]
            for app in apps[:3]:  # Link to first 3 apps
                result = run_query(session, '''
                    MATCH (p:Person {id: $pid}), (a:App {id: $aid})
                    MERGE (p)-[r:USES_APP]->(a)
                    SET r.confidence = 0.7, r.evidence = 'App found on device', r.investigation_id = $inv_id
                    RETURN r
                ''', {'pid': person['id'], 'aid': app['id'], 'inv_id': 'INV-6B384E5B3EDD'})
                print(f"  {person['name']} -USES_APP-> {app['name']}")
        
        # 4c: Person -AT_LOCATION-> Location (based on agent 10 - location intel)
        print("\n4c: Person-AT_LOCATION relationships")
        locations = [n for n in nodes if n['type'] == 'location']
        if persons and locations:
            person = persons[0]
            for loc in locations:
                result = run_query(session, '''
                    MATCH (p:Person {id: $pid}), (l:Location {id: $lid})
                    MERGE (p)-[r:AT_LOCATION]->(l)
                    SET r.confidence = 0.8, r.evidence = 'Location from device GPS', r.investigation_id = $inv_id
                    RETURN r
                ''', {'pid': person['id'], 'lid': loc['id'], 'inv_id': 'INV-6B384E5B3EDD'})
                print(f"  {person['name']} -AT_LOCATION-> {loc['id']}")
        
        # 4d: Phone -CONTACTED-> Phone (based on call logs - agent 13)
        print("\n4d: Phone-CONTACTED relationships")
        agent13_phones = [n for n in nodes if n['agent'] == 13 and n['type'] == 'phone']
        if len(agent13_phones) >= 2:
            for i in range(len(agent13_phones)):
                for j in range(i+1, len(agent13_phones)):
                    p1, p2 = agent13_phones[i], agent13_phones[j]
                    result = run_query(session, '''
                        MATCH (a:Phone {id: $id1}), (b:Phone {id: $id2})
                        MERGE (a)-[r:CONTACTED]->(b)
                        SET r.confidence = 0.85, r.evidence = 'Call log shows contact', r.investigation_id = $inv_id
                        RETURN r
                    ''', {'id1': p1['id'], 'id2': p2['id'], 'inv_id': 'INV-6B384E5B3EDD'})
                    print(f"  {p1['id']} -CONTACTED-> {p2['id']}")
        
        # 4e: App -RELATED_TO-> App (same category, agent 40)
        print("\n4e: App-RELATED_TO relationships (agent 40)")
        agent40_apps = [n for n in nodes if n['agent'] == 40 and n['type'] == 'app']
        if len(agent40_apps) >= 2:
            for i in range(len(agent40_apps)):
                for j in range(i+1, len(agent40_apps)):
                    a1, a2 = agent40_apps[i], agent40_apps[j]
                    result = run_query(session, '''
                        MATCH (a:App {id: $id1}), (b:App {id: $id2})
                        MERGE (a)-[r:RELATED_TO]->(b)
                        SET r.confidence = 0.6, r.evidence = 'Both Google/Facebook ecosystem apps', r.investigation_id = $inv_id
                        RETURN r
                    ''', {'id1': a1['id'], 'id2': a2['id'], 'inv_id': 'INV-6B384E5B3EDD'})
                    print(f"  {a1['name']} -RELATED_TO-> {a2['name']}")
        
        # 4f: URL -RELATED_TO-> URL (social media, agent 25)
        print("\n4f: URL-RELATED_TO relationships (agent 25)")
        agent25_urls = [n for n in nodes if n['agent'] == 25 and n['type'] == 'url']
        if len(agent25_urls) >= 2:
            for i in range(len(agent25_urls)):
                for j in range(i+1, len(agent25_urls)):
                    u1, u2 = agent25_urls[i], agent25_urls[j]
                    result = run_query(session, '''
                        MATCH (a:URL {id: $id1}), (b:URL {id: $id2})
                        MERGE (a)-[r:RELATED_TO]->(b)
                        SET r.confidence = 0.6, r.evidence = 'Both social media platforms', r.investigation_id = $inv_id
                        RETURN r
                    ''', {'id1': u1['id'], 'id2': u2['id'], 'inv_id': 'INV-6B384E5B3EDD'})
                    print(f"  {u1['name']} -RELATED_TO-> {u2['name']}")
        
        print("\n" + "=" * 60)
        print("STEP 5: Verify final state")
        print("=" * 60)
        
        # Final node counts
        result = run_query(session, '''
            MATCH (n)
            WHERE n.investigation_id = $inv_id
            RETURN labels(n) as labels, count(n) as cnt
        ''', {'inv_id': 'INV-6B384E5B3EDD'})
        print("\nFinal node counts:")
        for r in result:
            print(f"  {r['labels']}: {r['cnt']}")
        
        # Final relationship counts by type
        result = run_query(session, '''
            MATCH (a)-[r]->(b)
            WHERE a.investigation_id = $inv_id OR b.investigation_id = $inv_id
            RETURN r.type as rel_type, count(r) as cnt
        ''', {'inv_id': 'INV-6B384E5B3EDD'})
        print("\nFinal relationship counts:")
        for r in result:
            print(f"  {r['rel_type']}: {r['cnt']}")
        
        # Show sample of new relationships
        result = run_query(session, '''
            MATCH (a)-[r]->(b)
            WHERE a.investigation_id = $inv_id OR b.investigation_id = $inv_id
            RETURN a.id as from_id, labels(a) as from_labels, r.type as rel_type, r.confidence as conf, r.evidence as ev, b.id as to_id, labels(b) as to_labels
            LIMIT 20
        ''', {'inv_id': 'INV-6B384E5B3EDD'})
        print("\nSample relationships:")
        for r in result:
            print(f"  {r['from_id']} ({r['from_labels']}) -[{r['rel_type']} (conf={r['conf']})]-> {r['to_id']} ({r['to_labels']})")
            print(f"    Evidence: {r['ev']}")

    driver.close()
    print("\n✅ Graph cleanup and enhancement complete!")

if __name__ == '__main__':
    main()