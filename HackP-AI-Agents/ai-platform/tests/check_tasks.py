import httpx
r = httpx.get("http://localhost:8000/api/pipeline/INV-3728A0E25428/tasks", timeout=10)
tasks = r.json().get("tasks", [])
for t in tasks[:5]:
    print(f"Agent {t['agent_id']}: {t['state']} - {t.get('error_message','')[:200]}")
