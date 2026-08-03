"""Check MongoDB data for investigation."""
import asyncio
import json
from motor.motor_asyncio import AsyncIOMotorClient


async def check():
    client = AsyncIOMotorClient(
        "mongodb+srv://1vsatish1_db_user:1sq0PWjsxUcFt6YP@cluster0.1ebab52.mongodb.net/",
        tlsAllowInvalidCertificates=True,
        tlsAllowInvalidHostnames=True,
    )
    
    inv_id = "INV-F1C3FF2846B6"
    db = client["investigation_" + inv_id]
    
    colls = await db.list_collection_names()
    print("Collections:", sorted(colls))
    print()
    
    for coll_name in sorted(colls):
        coll = db[coll_name]
        count = await coll.count_documents({})
        if count > 0:
            doc = await coll.find_one()
            fid = doc.get("finding_id", "?")
            aname = doc.get("agent_name", "?")
            title = doc.get("title", "?")[:80]
            conf = doc.get("confidence", "?")
            
            print("=== {} ({} docs) ===".format(coll_name, count))
            print("  finding_id:", fid)
            print("  agent_name:", aname)
            print("  title:", title)
            print("  confidence:", conf)
            
            data = doc.get("data", {})
            if isinstance(data, dict):
                keys = list(data.keys())[:10]
                print("  data keys:", keys)
                if data:
                    preview = json.dumps(data, default=str)[:500]
                    print("  data preview:", preview)
                else:
                    print("  data: EMPTY {}")
            else:
                print("  data type:", type(data).__name__)
            print()

    # Also check findings_index
    idx = db["findings_index"]
    idx_count = await idx.count_documents({})
    print("=== findings_index ({} docs) ===".format(idx_count))
    async for doc in idx.find().limit(5):
        print("  ", {k: v for k, v in doc.items() if k != "_id"})
    
    client.close()


asyncio.run(check())
