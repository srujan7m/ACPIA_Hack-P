"""Check investigation status and results."""
import json
import urllib.request
import time

INV_IDS = ["INV-42EDFA748256", "INV-4FF637883AA9"]

def check_status(inv_id):
    try:
        r = urllib.request.urlopen(f"http://localhost:8000/api/investigations/{inv_id}", timeout=5)
        data = json.loads(r.read().decode())
        status = data.get("status", "unknown")
        risk = data.get("risk_score", 0)
        print(f"  {inv_id}: status={status}, risk={risk}")
        return data
    except Exception as e:
        print(f"  {inv_id}: ERROR - {e}")
        return None

def check_findings(inv_id):
    try:
        r = urllib.request.urlopen(f"http://localhost:8000/api/findings/{inv_id}", timeout=10)
        data = json.loads(r.read().decode())
        findings = data if isinstance(data, list) else data.get("findings", [])
        print(f"  {inv_id}: {len(findings)} findings")
        for f in findings[:10]:
            agent = f.get("agent_name", f.get("agent_id", "?"))
            title = f.get("title", "?")[:60]
            conf = f.get("confidence", 0)
            print(f"    [{agent}] {title} (conf={conf})")
        return findings
    except Exception as e:
        print(f"  {inv_id}: ERROR - {e}")
        return []

def check_pipeline_progress(inv_id):
    try:
        r = urllib.request.urlopen(f"http://localhost:8000/api/pipeline/{inv_id}/progress", timeout=5)
        data = json.loads(r.read().decode())
        print(f"  {inv_id} progress: {json.dumps(data, indent=2)[:500]}")
    except Exception as e:
        print(f"  {inv_id} progress: ERROR - {e}")

if __name__ == "__main__":
    print("=== Checking Status ===")
    for inv_id in INV_IDS:
        check_status(inv_id)
    
    print("\n=== Checking Pipeline Progress ===")
    for inv_id in INV_IDS:
        check_pipeline_progress(inv_id)
    
    print("\n=== Checking Findings ===")
    for inv_id in INV_IDS:
        check_findings(inv_id)
