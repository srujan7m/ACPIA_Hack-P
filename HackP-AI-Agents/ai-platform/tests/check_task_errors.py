import asyncio, sys
sys.path.insert(0, r"E:\HackP\ai-platform")
from app.storage.postgresql import PostgresStorage
from app.config import Settings

async def main():
    settings = Settings()
    pg = PostgresStorage(settings)
    await pg.connect()
    
    # Get failed tasks for latest investigation
    pool = pg.pool
    rows = await pool.fetch("""
        SELECT agent_id, agent_name, status, error
        FROM tasks
        WHERE investigation_id = 'INV-2BE85562EC33'
        ORDER BY agent_id
    """)
    
    for row in rows:
        status = row["status"]
        error = row.get("error", "")
        if status == "failed":
            print(f"  FAILED Agent {row['agent_id']} ({row['agent_name']}): {error[:120]}")
        else:
            print(f"  {status.upper()} Agent {row['agent_id']} ({row['agent_name']})")
    
    await pg.disconnect()

asyncio.run(main())
