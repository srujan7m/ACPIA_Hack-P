import pymongo
import json

client = pymongo.MongoClient(
    "mongodb+srv://12vsatish1_db_user:1sq0PWjsxUcFt6YP@cluster0.1ebab52.mongodb.net/acpia?retryWrites=true&w=majority",
    tls=True,
)
db = client["acpia"]

# List all collections
colls = db.list_collection_names()
print(f"Collections: {colls}")

for coll_name in colls:
    count = db[coll_name].count_documents({})
    print(f"\n=== {coll_name} ({count} docs) ===")
    if count == 0:
        continue
    sample = db[coll_name].find_one()
    if sample:
        # Print with nice formatting
        print(json.dumps(sample, indent=2, default=str)[:3000])
