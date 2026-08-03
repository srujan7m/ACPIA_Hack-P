from minio import Minio
import json, zipfile, io

c = Minio("localhost:9000", "minioadmin", "minioadmin", secure=False)

# Find the evidence zip for any investigation
for bucket in c.list_buckets():
    print(f"Bucket: {bucket.name}")
    objs = list(c.list_objects(bucket.name))
    for o in objs:
        print(f"  {o.object_name} ({o.size} bytes)")
        if o.object_name.endswith(".zip"):
            data = c.get_object(bucket.name, o.object_name).read()
            with zipfile.ZipFile(io.BytesIO(data)) as zf:
                for zname in zf.namelist():
                    info = zf.getinfo(zname)
                    print(f"    {zname} ({info.file_size} bytes)")
                    if zname.endswith(".json"):
                        raw = zf.read(zname)
                        d = json.loads(raw)
                        if isinstance(d, dict):
                            print(f"      Dict keys: {list(d.keys())[:15]}")
                        elif isinstance(d, list):
                            print(f"      List: {len(d)} items")
                            if d and isinstance(d[0], dict):
                                print(f"      First item keys: {list(d[0].keys())[:10]}")
