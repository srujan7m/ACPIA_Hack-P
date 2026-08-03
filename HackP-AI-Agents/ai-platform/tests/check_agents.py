"""Check MongoDB findings for agents 29, 30, 31, 35"""
import asyncio
from motor.motor_asyncio import AsyncIOMotorClient
import json

async def check():
    client = AsyncIOMotorClient(
        'mongodb+srv://12vsatish1_db_user:1sq0PWjsxUcFt6YP@cluster0.1ebab52.mongodb.net/',
        tlsAllowInvalidCertificates=True,
        tlsAllowInvalidHostnames=True,
    )
    db = client['investigation_INV-8415BE102D77']
    
    for agent_id, col_name, label in [
        (29, 'entity_extraction', 'Entity Extraction'),
        (30, 'entity_resolution', 'Entity Resolution'),
        (31, 'relationship_graph', 'Relationship Graph'),
        (35, 'risk_assessment', 'Risk Assessment'),
    ]:
        col = db[col_name]
        doc = await col.find_one()
        print(f'=== Agent {agent_id} ({label}) ===')
        if doc:
            print(f'  Title: {doc.get("title", "?")}')
            print(f'  Confidence: {doc.get("confidence", "?")}')
            data = doc.get('data', {})
            print(f'  Data keys: {list(data.keys())[:10]}')
            if agent_id == 29:
                entities = data.get('entities', [])
                print(f'  Entities: {len(entities)}')
                for e in entities[:5]:
                    print(f'    {e}')
            elif agent_id == 30:
                entities = data.get('entities', data.get('resolved_entities', []))
                print(f'  Resolved entities: {len(entities)}')
                print(f'  Raw data: {json.dumps(data, default=str)[:500]}')
            elif agent_id == 31:
                print(f'  Nodes created: {data.get("nodes_created", "?")}')
                print(f'  Edges created: {data.get("edges_created", "?")}')
            elif agent_id == 35:
                print(f'  Risk score: {data.get("risk_score", "?")}')
                print(f'  Raw data: {json.dumps(data, default=str)[:500]}')
        else:
            print('  NO DOCUMENT FOUND')
        print()
    
    client.close()

asyncio.run(check())
