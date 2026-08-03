"""Check what data keys are in the actual findings"""
import asyncio
from motor.motor_asyncio import AsyncIOMotorClient
import json

async def check():
    client = AsyncIOMotorClient(
        "mongodb+srv://12vsatish1_db_user:1sq0PWjsxUcFt6YP@cluster0.1ebab52.mongodb.net/",
        tlsAllowInvalidCertificates=True, tlsAllowInvalidHostnames=True,
    )
    db = client["investigation_INV-08C65323287B"]
    
    for col_name in ["sms_intel", "call_intel", "contacts_intel", "conversation", "image_forensics", "location_intel"]:
        col = db[col_name]
        doc = await col.find_one()
        if doc:
            data = doc.get("data", {})
            print(f"\n{col_name}:")
            print(f"  keys: {list(data.keys())}")
            # Show non-empty values
            for k, v in data.items():
                if v and v != 0 and v != [] and v != {} and v != "none" and k != "confidence":
                    val = json.dumps(v, default=str)[:300]
                    print(f"  {k}: {val}")
    client.close()

asyncio.run(check())
