import pymongo
import json

client = pymongo.MongoClient(
    "mongodb+srv://12vsatish1_db_user:1sq0PWjsxUcFt6YP@cluster0.1ebab52.mongodb.net/acpia?retryWrites=true&w=majority",
    tls=True,
)

# Check the latest investigation
db = client["investigation_INV-2BE85562EC33"]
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
    
    # Check if data has real content or is empty
    empty = False
    if isinstance(data, dict):
        # Check for "0" counts
        for k, v in data.items():
            if k == "confidence":
                continue
            if v == 0 or v == "0" or v == [] or v == {}:
                continue
            if isinstance(v, list) and len(v) > 0:
                empty = False
                break
            if isinstance(v, dict) and len(v) > 0:
                empty = False
                break
            if isinstance(v, str) and len(v) > 10:
                empty = False
                break
        else:
            empty = True
    
    status = "EMPTY" if empty else "HAS DATA"
    print(f"Agent {coll_name}: [{status}] {title} (conf={conf})")
    if not empty and isinstance(data, dict):
        for k, v in list(data.items())[:3]:
            if k == "confidence":
                continue
            if isinstance(v, list):
                print(f"  {k}: list[{len(v)}]")
            elif isinstance(v, dict):
                print(f"  {k}: dict[{len(v)}]")
            else:
                print(f"  {k}: {str(v)[:80]}")
