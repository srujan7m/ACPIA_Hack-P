"""Quick DB verification for the completed investigation"""
import httpx, json

INV = "INV-8415BE102D77"

# PostgreSQL
r = httpx.get(f"http://localhost:8000/api/investigations/{INV}", timeout=10)
inv = r.json()
print("=== PostgreSQL (Supabase) ===")
print(f"  Title: {inv['title']}")
print(f"  Status: {inv.get('status')}")
print(f"  Risk: {inv.get('risk_score')}")
print(f"  Victim age: {inv.get('victim_age')}")
print(f"  Language: {inv.get('primary_language')}")
print(f"  Suspects: {inv.get('suspect_count')}")

# MongoDB findings
r = httpx.get(f"http://localhost:8000/api/findings/{INV}", timeout=30)
data = r.json()
findings = data.get("findings", [])
count = data.get("count", len(findings))
print(f"\n=== MongoDB Atlas ===")
print(f"  Total findings: {count}")
agents_with_findings = sorted(set(f.get("agent_id") for f in findings))
print(f"  Agents with findings ({len(agents_with_findings)}): {agents_with_findings}")

print(f"\n  Top 15 findings by confidence:")
for f in sorted(findings, key=lambda x: x.get("confidence", 0), reverse=True)[:15]:
    conf = f.get("confidence", 0)
    print(f"    Agent {f.get('agent_id','?'):>2}: {f.get('title','?')[:65]} [{conf:.0%}]")

# Neo4j
print(f"\n=== Neo4j (Docker) ===")
try:
    r = httpx.get(f"http://localhost:8000/api/graph/{INV}", timeout=10)
    if r.status_code == 200:
        graph = r.json()
        nodes = graph.get("nodes", [])
        edges = graph.get("edges", graph.get("relationships", []))
        print(f"  Nodes: {len(nodes)}")
        print(f"  Edges: {len(edges)}")
    else:
        print(f"  Endpoint: {r.status_code}")
except Exception as e:
    print(f"  Error: {e}")

# Pipeline tasks
print(f"\n=== Pipeline Tasks (PostgreSQL) ===")
try:
    r = httpx.get(f"http://localhost:8000/api/pipeline/{INV}/tasks", timeout=10)
    if r.status_code == 200:
        tasks = r.json().get("tasks", [])
        completed = sum(1 for t in tasks if t.get("state") == "completed")
        failed = sum(1 for t in tasks if t.get("state") == "failed")
        running = sum(1 for t in tasks if t.get("state") == "running")
        print(f"  Total tasks: {len(tasks)}")
        print(f"  Completed: {completed}")
        print(f"  Failed: {failed}")
        print(f"  Running: {running}")
        if failed > 0:
            for t in tasks:
                if t.get("state") == "failed":
                    print(f"    FAILED: Agent {t.get('agent_id')} - {t.get('error_message', '?')[:80]}")
    else:
        print(f"  Endpoint: {r.status_code}")
except Exception as e:
    print(f"  Error: {e}")

# MinIO files
print(f"\n=== MinIO (Docker) ===")
try:
    r = httpx.get(f"http://localhost:8000/api/evidence/{INV}/files", timeout=10)
    if r.status_code == 200:
        files = r.json().get("files", [])
        print(f"  Files: {len(files)}")
        for f in files[:5]:
            print(f"    - {f}")
    else:
        print(f"  Endpoint: {r.status_code}")
except Exception as e:
    print(f"  Error: {e}")

# All investigations
print(f"\n=== All Investigations ===")
r = httpx.get("http://localhost:8000/api/investigations", timeout=10)
all_inv = r.json().get("investigations", [])
for inv in all_inv:
    print(f"  {inv['id']}: {inv['title'][:50]} [{inv.get('status','?')}] risk={inv.get('risk_score','?')}")
