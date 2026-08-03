import pymongo

client = pymongo.MongoClient(
    "mongodb+srv://12vsatish1_db_user:1sq0PWjsxUcFt6YP@cluster0.1ebab52.mongodb.net/acpia"
)
db = client["acpia"]

# List all collections
print("Collections:", db.list_collection_names())

# Check findings
findings = list(db.findings.find().sort("created_at", -1).limit(5))
print(f"\nRecent findings: {len(findings)}")
for f in findings:
    inv = f.get("investigation_id", "?")
    agent_id = f.get("agent_id", "?")
    data = f.get("data", {})
    title = data.get("title", "N/A")
    conf = data.get("confidence", 0)
    print(f"  inv={inv} agent={agent_id}: {title} (conf={conf})")

# Check tasks
tasks = list(db.tasks.find().sort("created_at", -1).limit(10))
print(f"\nRecent tasks: {len(tasks)}")
for t in tasks:
    inv = t.get("investigation_id", "?")
    agent_id = t.get("agent_id", "?")
    status = t.get("status", "?")
    error = t.get("error", "")
    print(f"  inv={inv} agent={agent_id}: status={status} error={error[:80]}")
