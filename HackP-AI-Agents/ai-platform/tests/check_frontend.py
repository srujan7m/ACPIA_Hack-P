import httpx
r = httpx.get("http://localhost:8000/", timeout=10)
print(f"Frontend: {r.status_code}, {len(r.text)} bytes")
r = httpx.get("http://localhost:8000/api/investigations", timeout=10)
data = r.json()
invs = data.get("investigations", [])
print(f"Investigations: {len(invs)}")
for inv in invs:
    print(f"  {inv['id']}: {inv['title'][:50]} [{inv['status']}] risk={inv.get('risk_score',0)}")
