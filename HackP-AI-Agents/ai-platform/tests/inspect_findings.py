import pymongo

client = pymongo.MongoClient(
    "mongodb+srv://12vsatish1_db_user:1sq0PWjsxUcFt6YP@cluster0.1ebab52.mongodb.net/acpia"
)
db = client["acpia"]
findings = list(db.findings.find({"investigation_id": "INV-953B6283CCF1"}))
print(f"Total findings: {len(findings)}")
for f in findings:
    data = f.get("data", {})
    title = data.get("title", "N/A")
    conf = data.get("confidence", 0)
    keys = list(data.keys()) if isinstance(data, dict) else []
    agent_id = f.get("agent_id", "?")
    print(f"  Agent {agent_id}: {title} (conf={conf}) keys={keys}")

# Now check tasks collection
tasks = list(db.tasks.find({"investigation_id": "INV-953B6283CCF1"}))
print(f"\nTotal tasks: {len(tasks)}")
completed = [t for t in tasks if t.get("status") == "completed"]
failed = [t for t in tasks if t.get("status") == "failed"]
running = [t for t in tasks if t.get("status") == "running"]
print(f"  Completed: {len(completed)}, Failed: {len(failed)}, Running: {len(running)}")

# Show failed tasks with error
for t in failed[:10]:
    error = t.get("error", "N/A")
    agent_id = t.get("agent_id", "?")
    print(f"  FAILED Agent {agent_id}: {error[:100]}")
