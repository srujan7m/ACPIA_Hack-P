import pymongo
import json

client = pymongo.MongoClient(
    "mongodb+srv://12vsatish1_db_user:1sq0PWjsxUcFt6YP@cluster0.1ebab52.mongodb.net/acpia?retryWrites=true&w=majority",
    tls=True,
)

# List all databases
dbs = client.list_database_names()
print(f"All databases: {dbs}")

for db_name in dbs:
    if db_name.startswith("investigation_"):
        db = client[db_name]
        colls = db.list_collection_names()
        print(f"\n=== {db_name} === Collections: {colls}")
        for coll_name in colls:
            count = db[coll_name].count_documents({})
            print(f"  {coll_name}: {count} docs")
            if count > 0:
                sample = db[coll_name].find_one()
                # Show title, data keys, confidence
                title = sample.get("title", "N/A")
                data = sample.get("data", {})
                conf = sample.get("confidence", 0)
                if isinstance(data, dict):
                    print(f"    Sample: title={title}, confidence={conf}, data_keys={list(data.keys())[:15]}")
                else:
                    print(f"    Sample: title={title}, confidence={conf}, data_type={type(data).__name__}")
