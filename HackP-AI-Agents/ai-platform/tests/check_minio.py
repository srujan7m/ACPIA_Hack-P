from minio import Minio
import json

c = Minio("localhost:9000", "minioadmin", "minioadmin", secure=False)
objs = list(c.list_objects("acpia-evidence", prefix="evidence/"))
print(f"Total objects: {len(objs)}")
for o in objs:
    print(f"  {o.object_name} ({o.size} bytes)")

# Read evidence zip
for o in objs:
    if o.object_name.endswith("evidence.zip"):
        data = c.get_object("acpia-evidence", o.object_name).read()
        import zipfile, io
        with zipfile.ZipFile(io.BytesIO(data)) as zf:
            print(f"\nZip contents:")
            for name in zf.namelist():
                info = zf.getinfo(file_path=name)
                print(f"  {name} ({info.file_size} bytes)")
                if name.endswith(".json"):
                    content = json.loads(zf.read(name))
                    if isinstance(content, dict):
                        print(f"    Dict with {len(content)} keys: {list(content.keys())[:10]}")
                    elif isinstance(content, list):
                        print(f"    List with {len(content)} items")
                        if content and isinstance(content[0], dict):
                            print(f"    First item keys: {list(content[0].keys())[:10]}")
