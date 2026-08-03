import pymongo

client = pymongo.MongoClient(
    "mongodb+srv://12vsatish1_db_user:1sq0PWjsxUcFt6YP@cluster0.1ebab52.mongodb.net/acpia"
)

# List all databases
print("Databases:", client.list_database_names())

# Check acpia database
db = client["acpia"]
print("Collections in acpia:", db.list_collection_names())

# Check if data exists in other databases
for db_name in client.list_database_names():
    db = client[db_name]
    collections = db.list_collection_names()
    if collections:
        print(f"\n{db_name}: {collections}")
        for col in collections:
            count = db[col].count_documents({})
            print(f"  {col}: {count} documents")
