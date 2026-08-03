import pymongo
import json

client = pymongo.MongoClient(
    "mongodb+srv://12vsatish1_db_user:1sq0PWjsxUcFt6YP@cluster0.1ebab52.mongodb.net/acpia?retryWrites=true&w=majority",
    tls=True,
)

db = client["investigation_INV-49565D20A86B"]
colls = db.list_collection_names()
print(f"Collections: {len(colls)}\n")

for coll_name in sorted(colls):
    if coll_name == "findings_index":
        continue
    doc = db[coll_name].find_one()
    if not doc:
        continue
    data = doc.get("data", {})
    title = doc.get("title", "N/A")
    conf = data.get("confidence", doc.get("confidence", 0))
    
    # Show actual content
    if isinstance(data, dict):
        non_empty = {k: v for k, v in data.items() if k != "confidence" and v and v != 0 and v != [] and v != {}}
        if non_empty:
            print(f"OK {coll_name}: {title} (conf={conf})")
            for k, v in list(non_empty.items())[:3]:
                if isinstance(v, list):
                    print(f"    {k}: {len(v)} items")
                elif isinstance(v, dict):
                    print(f"    {k}: {len(v)} keys")
                else:
                    print(f"    {k}: {str(v)[:80]}")
        else:
            print(f"EMPTY {coll_name}: {title} (conf={conf})")
    else:
        print(f"RAW {coll_name}: {title} (conf={conf})")
