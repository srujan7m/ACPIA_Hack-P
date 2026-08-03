from minio import Minio
import json, zipfile, io

c = Minio("localhost:9000", "minioadmin", "minioadmin", secure=False)
data = c.get_object("acpia-evidence", "INV-2BE85562EC33/evidence.zip").read()
with zipfile.ZipFile(io.BytesIO(data)) as zf:
    for zname in zf.namelist():
        if zname.endswith(".json"):
            raw = zf.read(zname)
            d = json.loads(raw)
            print(f"\n=== {zname} ===")
            print(json.dumps(d, indent=2)[:800])
