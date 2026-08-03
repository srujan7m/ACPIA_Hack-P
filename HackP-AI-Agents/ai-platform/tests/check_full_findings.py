"""Get full finding data from API for each agent."""
import json
import urllib.request

inv_id = "INV-F1C3FF2846B6"

r = urllib.request.urlopen("http://localhost:8000/api/findings/{}".format(inv_id), timeout=10)
data = json.loads(r.read().decode())
findings = data if isinstance(data, list) else data.get("findings", [])

print("Total findings:", len(findings))
print()

# Get full details for each finding via individual endpoint
for f in findings:
    fid = f.get("finding_id", "")
    agent_name = f.get("agent_name", "?")
    agent_id = f.get("agent_id", "?")
    title = f.get("title", "?")
    conf = f.get("confidence", 0)
    ftype = f.get("finding_type", "?")
    
    print("=" * 60)
    print("Agent {} [{}] - {}".format(agent_id, agent_name, ftype))
    print("  Title:", title)
    print("  Confidence:", conf)
    print("  Finding ID:", fid)
    
    # Get full finding
    try:
        url = "http://localhost:8000/api/findings/{}/{}".format(inv_id, fid)
        r2 = urllib.request.urlopen(url, timeout=5)
        full = json.loads(r2.read().decode())
        data_field = full.get("data", {})
        if isinstance(data_field, dict) and data_field:
            print("  Data keys:", list(data_field.keys())[:15])
            preview = json.dumps(data_field, default=str)[:600]
            print("  Data:", preview)
        elif isinstance(data_field, dict):
            print("  Data: EMPTY {}")
        else:
            print("  Data type:", type(data_field).__name__)
        
        # Show other fields
        src = full.get("source_paths", [])
        if src:
            print("  Source paths:", src)
        cr = full.get("cross_references", [])
        if cr:
            print("  Cross refs:", cr[:3])
        lim = full.get("limitations", "")
        if lim:
            print("  Limitations:", lim[:200])
    except Exception as e:
        print("  Error getting full finding:", e)
    
    print()
