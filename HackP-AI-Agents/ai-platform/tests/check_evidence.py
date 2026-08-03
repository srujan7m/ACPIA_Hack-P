import asyncio
import sys
sys.path.insert(0, r"E:\HackP\ai-platform")
from app.storage.manager import StorageManager
from app.config import Settings
import json

async def main():
    settings = Settings()
    storage = StorageManager(settings)
    await storage.connect()
    
    # Get evidence from MinIO
    inv_id = "INV-953B6283CCF1"
    files = storage.minio.list_files(f"evidence/{inv_id}")
    print(f"Files in MinIO: {files}")
    
    for fname in files:
        content = storage.minio.get_file(f"evidence/{inv_id}/{fname}")
        try:
            data = json.loads(content.decode("utf-8"))
            if isinstance(data, dict):
                print(f"\n=== {fname} === (dict, {len(data)} keys)")
                for k in list(data.keys())[:5]:
                    v = data[k]
                    if isinstance(v, list):
                        print(f"  {k}: list of {len(v)} items")
                    elif isinstance(v, dict):
                        print(f"  {k}: dict with {len(v)} keys")
                    else:
                        print(f"  {k}: {str(v)[:100]}")
            elif isinstance(data, list):
                print(f"\n=== {fname} === (list, {len(data)} items)")
                if data:
                    print(f"  First item keys: {list(data[0].keys()) if isinstance(data[0], dict) else 'N/A'}")
        except:
            print(f"\n=== {fname} === (raw, {len(content)} bytes)")
    
    await storage.disconnect()

asyncio.run(main())
