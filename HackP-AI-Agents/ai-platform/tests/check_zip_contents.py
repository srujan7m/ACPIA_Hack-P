import sys
sys.path.insert(0, r"E:\HackP\ai-platform")
import asyncio
from app.storage.manager import StorageManager
from app.config import Settings
import json, zipfile, io

async def main():
    settings = Settings()
    storage = StorageManager(settings)
    await storage.connect()

    # List all MinIO objects
    objs = await storage.minio.list_files("INV-2BE85562EC33")
    print(f"MinIO objects: {objs}")

    if objs:
        for obj in objs:
            fname = obj["name"]
            content = await storage.minio.download_file("INV-2BE85562EC33", fname)
            if not content:
                print(f"  Could not download {fname}")
                continue
            print(f"  {fname}: {len(content)} bytes")
            if fname.endswith(".zip"):
                with zipfile.ZipFile(io.BytesIO(content)) as zf:
                    print(f"  Zip contents:")
                    for zname in zf.namelist():
                        info = zf.getinfo(zname)
                        print(f"    {zname} ({info.file_size} bytes)")
                        if zname.endswith(".json"):
                            data = json.loads(zf.read(zname))
                            if isinstance(data, dict):
                                print(f"      Keys: {list(data.keys())[:10]}")
                            elif isinstance(data, list):
                                print(f"      List: {len(data)} items")

    await storage.disconnect()

asyncio.run(main())
