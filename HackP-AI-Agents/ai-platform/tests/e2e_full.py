"""Full E2E: create investigation, upload evidence, run pipeline, check results."""
import json
import time
import urllib.request
import uuid

BASE = "http://localhost:8000"

def api(method, path, data=None):
    url = BASE + path
    body = json.dumps(data).encode() if data else None
    req = urllib.request.Request(url, data=body, method=method)
    if body:
        req.add_header("Content-Type", "application/json")
    r = urllib.request.urlopen(req, timeout=30)
    return json.loads(r.read().decode())

def upload(inv_id, zip_path):
    with open(zip_path, "rb") as f:
        zip_data = f.read()
    boundary = uuid.uuid4().hex
    header = f"--{boundary}\r\nContent-Disposition: form-data; name=\"file\"; filename=\"evidence.zip\"\r\nContent-Type: application/zip\r\n\r\n"
    footer = f"\r\n--{boundary}--\r\n"
    body = header.encode() + zip_data + footer.encode()
    req = urllib.request.Request(
        f"{BASE}/api/evidence/upload?investigation_id={inv_id}",
        data=body,
        headers={"Content-Type": f"multipart/form-data; boundary={boundary}"},
        method="POST",
    )
    r = urllib.request.urlopen(req, timeout=60)
    return json.loads(r.read().decode())

# Step 1: Create investigation
print("=== Step 1: Create Investigation ===")
inv = api("POST", "/api/investigations", {
    "title": "E2E Test - Large Evidence Dataset",
    "description": "Testing 38 agents with realistic evidence: 80 SMS, 30 calls, 92 apps, 40 browser entries, 5 telegram chats",
})
inv_id = inv["id"]
print(f"Investigation: {inv_id}")

# Step 2: Upload evidence
print("\n=== Step 2: Upload Evidence ===")
upload_result = upload(inv_id, r"E:\HackP\evidence.zip")
print(f"Upload: {upload_result}")

# Step 3: Run pipeline
print("\n=== Step 3: Run Pipeline ===")
run_result = api("POST", f"/api/investigations/{inv_id}/run")
print(f"Pipeline: {run_result}")

# Step 4: Wait and monitor
print("\n=== Step 4: Monitoring Pipeline ===")
for i in range(24):  # Wait up to 2 minutes
    time.sleep(5)
    try:
        status = api("GET", f"/api/investigations/{inv_id}")
        state = status.get("status", "?")
        risk = status.get("risk_score", 0)
        
        tasks_resp = api("GET", f"/api/pipeline/{inv_id}/tasks")
        tasks = tasks_resp.get("tasks", []) if isinstance(tasks_resp, dict) else tasks_resp
        running = sum(1 for t in tasks if t.get("state") == "running")
        completed = sum(1 for t in tasks if t.get("state") == "completed")
        failed = sum(1 for t in tasks if t.get("state") == "failed")
        
        print(f"  [{i*5}s] status={state} risk={risk} tasks: {completed} done, {running} running, {failed} failed")
        
        if state in ("completed", "failed"):
            break
    except Exception as e:
        print(f"  [{i*5}s] Error: {e}")

# Step 5: Get findings
print("\n=== Step 5: Findings ===")
try:
    findings_resp = api("GET", f"/api/findings/{inv_id}")
    findings = findings_resp if isinstance(findings_resp, list) else findings_resp.get("findings", [])
    print(f"Total findings: {len(findings)}")
    for f in findings[:25]:
        agent = f.get("agent_name", f.get("agent_id", "?"))
        title = f.get("title", "?")[:70]
        conf = f.get("confidence", 0)
        ftype = f.get("finding_type", "?")
        print(f"  [{agent}] {ftype}: {title} (conf={conf})")
except Exception as e:
    print(f"Error getting findings: {e}")

# Step 6: Show failed tasks
print("\n=== Step 6: Failed Tasks ===")
try:
    tasks_resp = api("GET", f"/api/pipeline/{inv_id}/tasks")
    tasks = tasks_resp.get("tasks", []) if isinstance(tasks_resp, dict) else tasks_resp
    for t in tasks:
        if t.get("state") == "failed":
            print(f"  Agent {t.get('agent_id')} ({t.get('agent_name')}): {t.get('error_message', '?')[:100]}")
except Exception as e:
    print(f"Error: {e}")
