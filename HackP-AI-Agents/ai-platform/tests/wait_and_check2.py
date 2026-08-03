"""Wait and check pipeline results."""
import time
import json
import urllib.request

print("Waiting 30s for pipeline to run...")
time.sleep(30)

INV_ID = "INV-4FF637883AA9"

# Check status
r = urllib.request.urlopen(f"http://localhost:8000/api/investigations/{INV_ID}", timeout=5)
status = json.loads(r.read().decode())
print("Status:", status.get("status"), "risk:", status.get("risk_score"))

# Check progress
r = urllib.request.urlopen(f"http://localhost:8000/api/pipeline/{INV_ID}/progress", timeout=5)
progress = json.loads(r.read().decode())
print("Progress:", json.dumps(progress))

# Check findings
r = urllib.request.urlopen(f"http://localhost:8000/api/findings/{INV_ID}", timeout=10)
findings_data = json.loads(r.read().decode())
findings = findings_data if isinstance(findings_data, list) else findings_data.get("findings", [])
print(f"Findings: {len(findings)}")
for f in findings[:20]:
    agent = f.get("agent_name", f.get("agent_id", "?"))
    title = f.get("title", "?")[:80]
    conf = f.get("confidence", 0)
    print(f"  [{agent}] {title} (conf={conf})")
