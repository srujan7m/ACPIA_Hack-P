import httpx, json, time

inv_id = "INV-49565D20A86B"
headers = {"Authorization": "Bearer test-admin-token-2026"}

for i in range(12):
    time.sleep(10)
    r = httpx.get(f"http://localhost:8000/api/investigations/{inv_id}", headers=headers, timeout=10)
    d = r.json()
    print(f"[{(i+1)*10}s] Status: {d['status']}, Risk: {d['risk_score']}")
    if d["status"] in ("completed", "failed"):
        break

# Get findings
r = httpx.get(f"http://localhost:8000/api/findings/{inv_id}?limit=50", headers=headers, timeout=15)
findings = r.json().get("findings", [])
print(f"\nTotal findings: {len(findings)}")
for f in findings:
    agent = f.get("agent_name", "?")
    title = f.get("title", "?")
    conf = f.get("confidence", 0)
    print(f"  {agent}: {title} (conf={conf})")
