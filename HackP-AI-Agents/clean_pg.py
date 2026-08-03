import asyncio, asyncpg, sys
sys.stdout.reconfigure(encoding='utf-8')

async def check():
    conn = await asyncpg.connect(
        'postgresql://postgres.dfctjlgdazohqrchmhfz:HackP2026win@aws-0-ap-southeast-2.pooler.supabase.com:6543/postgres',
        ssl='require'
    )
    tables = await conn.fetch("SELECT tablename FROM pg_tables WHERE schemaname = 'public'")
    for t in tables:
        print('Table:', t['tablename'])
    
    # Delete all rows from each table
    for t in tables:
        name = t['tablename']
        try:
            r = await conn.execute(f'DELETE FROM {name}')
            print(f'Deleted from {name}: {r}')
        except Exception as e:
            print(f'Error deleting from {name}: {e}')
    
    await conn.close()

asyncio.run(check())
