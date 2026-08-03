import pymongo
import json

client = pymongo.MongoClient(
    "mongodb+srv://12vsatish1_db_user:1sq0PWjsxUcFt6YP@cluster0.1ebab52.mongodb.net/acpia?retryWrites=true&w=majority",
    tls=True,
)

# Check the best run - INV-08C65323287B had 37 agents complete
db = client["investigation_INV-08C65323287B"]

# Show a few findings with REAL data (confidence > 0)
for coll_name in ["sms_intel", "call_intel", "contacts_intel", "app_intel", "device_profile", "browser"]:
    doc = db[coll_name].find_one()
    if doc:
        data = doc.get("data", {})
        title = doc.get("title", "N/A")
        conf = data.get("confidence", 0)
        print(f"\n=== {coll_name} ===")
        print(f"  title: {title}")
        print(f"  confidence: {conf}")
        if isinstance(data, dict):
            for k, v in data.items():
                if k == "confidence":
                    continue
                if isinstance(v, list):
                    print(f"  {k}: list[{len(v)}]")
                elif isinstance(v, dict):
                    print(f"  {k}: dict[{len(v)} keys]")
                else:
                    print(f"  {k}: {str(v)[:120]}")
