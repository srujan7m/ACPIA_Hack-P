import asyncio, asyncpg, sys
sys.stdout.reconfigure(encoding='utf-8')

async def clean_all():
    # Clean PG
    conn = await asyncpg.connect(
        'postgresql://postgres.dfctjlgdazohqrchmhfz:HackP2026win@aws-0-ap-southeast-2.pooler.supabase.com:6543/postgres',
        ssl='require'
    )
    for t in ['agent_tasks','cross_references','audit_log','investigations']:
        r = await conn.execute('DELETE FROM ' + t)
        print(t + ': ' + r)
    await conn.close()
    
    # Clean Mongo
    import urllib.request, json
    req = urllib.request.Request('http://localhost:8000/api/admin/cleanup-mongo?keep=0', data=b'{}', headers={'Content-Type': 'application/json'})
    resp = urllib.request.urlopen(req)
    print('Mongo:', json.loads(resp.read()))
    
    # Clean Neo4j
    from neo4j import AsyncGraphDatabase
    driver = AsyncGraphDatabase.driver('bolt://localhost:7687', auth=('neo4j', 'acpia_secret'))
    await driver.execute_query('MATCH (n) DETACH DELETE n')
    r = await driver.execute_query('MATCH (n) RETURN count(n) as cnt')
    print('Neo4j nodes after clean:', r[0][0].get('cnt', 0))
    await driver.close()

asyncio.run(clean_all())