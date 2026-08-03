"""Full E2E test with evidence loading"""
import asyncio, httpx, json, time

BASE = "http://localhost:8000/api"

def create_evidence():
    import io, zipfile
    buf = io.BytesIO()
    with zipfile.ZipFile(buf, 'w', zipfile.ZIP_DEFLATED) as zf:
        zf.writestr("manifest.json", json.dumps({
            "version": "1.0",
            "device_info": {"model": "Xiaomi Redmi Note 12", "os": "Android 14", "phone_number": "+91-9876543210"},
        }))
        zf.writestr("sms_backup.json", json.dumps({"sms_messages": [
            {"address": "+91-9447123456", "date": "2026-07-15T10:30:00", "body": "Hi! Can we chat on Telegram?", "type": "received"},
            {"address": "+91-9447123456", "date": "2026-07-16T14:20:00", "body": "Telegram username: @arjun_k_raman", "type": "received"},
            {"address": "+91-9447123456", "date": "2026-07-25T20:15:00", "body": "Send me more photos. I'll pay 500rs each", "type": "received"},
            {"address": "+91-9447123456", "date": "2026-07-25T20:30:00", "body": "If you don't send, I'll share what I have", "type": "received"},
            {"address": "+91-9447345678", "date": "2026-07-28T13:45:00", "body": "This is Rajesh. You owe us 15 photos this month.", "type": "received"},
            {"address": "+91-9447345678", "date": "2026-07-30T08:00:00", "body": "UPI payment sent: 2500rs", "type": "received"},
        ]}))
        zf.writestr("call_log.json", json.dumps({"calls": [
            {"number": "+91-9447123456", "date": "2026-07-15T10:40:00", "duration": 340, "type": "incoming"},
            {"number": "+91-9447123456", "date": "2026-07-25T19:50:00", "duration": 1200, "type": "incoming"},
            {"number": "+91-9447345678", "date": "2026-07-28T13:30:00", "duration": 600, "type": "incoming"},
        ]}))
        zf.writestr("contacts.json", json.dumps({"contacts": [
            {"name": "Amma", "phone": "+91-9876000001", "relation": "family"},
            {"name": "Arjun Raman", "phone": "+91-9447123456", "telegram": "@arjun_k_raman"},
            {"name": "Vivek Nair", "phone": "+91-9447890123"},
            {"name": "Rajesh Kumar", "phone": "+91-9447345678"},
        ]}))
        zf.writestr("browser_history.json", json.dumps({"browser_history": [
            {"url": "https://telegram.org", "title": "Download Telegram", "timestamp": "2026-07-16T14:40:00"},
            {"url": "https://www.google.com/search?q=how+to+delete+telegram+messages", "title": "Delete messages", "timestamp": "2026-07-25T21:00:00"},
            {"url": "https://www.google.com/search?q=cyber+police+kerala+complaint", "title": "Cyber police", "timestamp": "2026-07-30T08:30:00"},
        ]}))
        zf.writestr("installed_apps.json", json.dumps({"installed_apps": [
            {"package": "org.telegram.messenger", "name": "Telegram"},
            {"package": "com.whatsapp", "name": "WhatsApp"},
            {"package": "com.phonepe.app", "name": "PhonePe"},
        ]}))
        zf.writestr("photos_exif.json", json.dumps({"photos": [
            {"filename": "IMG_20260715_102500.jpg", "timestamp": "2026-07-15T10:25:00", "location": "Ernakulam"},
            {"filename": "IMG_20260725_200500.jpg", "timestamp": "2026-07-25T20:05:00", "location": "Home"},
        ]}))
        zf.writestr("telegram_chats.json", json.dumps({"chats": [
            {"chat_name": "Arjun Raman", "chat_type": "private", "messages": [
                {"from": "Arjun Raman", "text": "Hey! Send me more photos", "timestamp": "2026-07-17T15:22:00"},
                {"from": "me", "text": "[photo shared]", "timestamp": "2026-07-17T15:40:00"},
                {"from": "Arjun Raman", "text": "I'll pay 500rs for each photo", "timestamp": "2026-07-25T20:16:00"},
                {"from": "Arjun Raman", "text": "If you don't I'll share with everyone", "timestamp": "2026-07-25T20:30:00"},
            ]},
            {"chat_name": "Rajesh Kumar", "chat_type": "private", "messages": [
                {"from": "Rajesh Kumar", "text": "You owe 15 photos. Arjun set the quota.", "timestamp": "2026-07-28T13:46:00"},
                {"from": "Rajesh Kumar", "text": "UPI payment sent: 2500rs", "timestamp": "2026-07-30T08:01:00"},
            ]},
        ]}))
        zf.writestr("file_listing.json", json.dumps({"files": [
            {"path": "/DCIM/Camera/IMG_20260715_102500.jpg", "size": 3200000},
            {"path": "/Download/Telegram/secret_photo_001.jpg", "size": 2200000},
        ], "deleted_files": [
            {"path": "/DCIM/Camera/IMG_20260717_153500.jpg", "size": 3000000, "recoverable": True},
        ]}))
        zf.writestr("location_history.json", json.dumps({"locations": [
            {"timestamp": "2026-07-15T08:00:00", "lat": 9.9312, "lon": 76.2673, "place": "Home, Ernakulam"},
        ]}))
        zf.writestr("financial_transactions.json", json.dumps({"transactions": [
            {"date": "2026-07-25T20:45:00", "type": "credit", "amount": 500, "upi_id": "arjun@upi"},
            {"date": "2026-07-30T08:02:00", "type": "credit", "amount": 2500, "upi_id": "rajesh@upi"},
        ]}))
        zf.writestr("email_export.json", json.dumps({"emails": [
            {"from": "arjun.raman@gmail.com", "subject": "Hey!", "date": "2026-07-17", "body": "Send me more photos!"},
        ]}))
        zf.writestr("voice_notes.json", json.dumps({"voice_notes": [
            {"filename": "VN_20260725_203000.opus", "duration": 45, "timestamp": "2026-07-25T20:30:00", "transcript": "Please don't share those photos"},
        ]}))
        zf.writestr("network_info.json", json.dumps({"wifi_connections": [{"ssid": "Home_WiFi"}]}))
    buf.seek(0)
    return buf.read()


async def run():
    async with httpx.AsyncClient(base_url=BASE, timeout=120) as c:
        # Create new investigation
        print("Creating investigation...")
        r = await c.post("/investigations", json={
            "title": "Online Child Exploitation Network - Ernakulam District",
            "description": "14-year-old lured via Telegram into sharing explicit photos. Suspect operated multiple accounts.",
            "victim_age": 14,
            "primary_language": "malayalam",
            "suspect_count": 3,
        })
        inv = r.json()
        inv_id = inv["id"]
        print(f"  Created: {inv_id}")

        # Upload evidence
        print("Uploading evidence...")
        evidence = create_evidence()
        files = {"file": ("evidence.zip", evidence, "application/zip")}
        r = await c.post(f"/evidence/upload?inv_id={inv_id}", files=files)
        print(f"  Uploaded: {r.json()}")

        # Run pipeline
        print("Starting pipeline...")
        start = time.time()
        r = await c.post(f"/investigations/{inv_id}/run")
        print(f"  {r.json()}")

        # Poll
        for i in range(120):
            await asyncio.sleep(5)
            r = await c.get(f"/investigations/{inv_id}")
            status = r.json().get("status", "?")
            elapsed = time.time() - start
            if i % 6 == 0:
                print(f"  [{elapsed:.0f}s] {status}")
            if status in ("completed", "failed"):
                break

        total = time.time() - start
        print(f"\nPipeline: {total:.1f}s | Status: {status}")

        # === VERIFICATION ===
        print("\n" + "="*60)
        print("DATABASE VERIFICATION")
        print("="*60)

        # PostgreSQL
        r = await c.get(f"/investigations/{inv_id}")
        inv = r.json()
        print(f"\n1. PostgreSQL: status={inv.get('status')}, risk={inv.get('risk_score')}, age={inv.get('victim_age')}, lang={inv.get('primary_language')}")

        # MongoDB
        r = await c.get(f"/findings/{inv_id}")
        data = r.json()
        findings = data.get("findings", [])
        agents = sorted(set(f.get("agent_id") for f in findings))
        print(f"2. MongoDB: {len(findings)} findings from {len(agents)} agents")
        print(f"   Agents: {agents}")

        # Neo4j
        r = await c.get(f"/graph/{inv_id}")
        if r.status_code == 200:
            graph = r.json()
            print(f"3. Neo4j: {graph.get('node_count', 0)} nodes, {graph.get('edge_count', 0)} edges")
        else:
            print(f"3. Neo4j: HTTP {r.status_code}")

        # MinIO
        r = await c.get(f"/evidence/{inv_id}/files")
        files = r.json().get("files", []) if r.status_code == 200 else []
        print(f"4. MinIO: {len(files)} files")

        # Tasks
        r = await c.get(f"/pipeline/{inv_id}/tasks")
        tasks = r.json().get("tasks", []) if r.status_code == 200 else []
        completed = sum(1 for t in tasks if t.get("state") == "completed")
        failed = sum(1 for t in tasks if t.get("state") == "failed")
        print(f"5. Tasks: {len(tasks)} total, {completed} completed, {failed} failed")

        # Findings detail
        print(f"\n--- TOP FINDINGS ---")
        for f in sorted(findings, key=lambda x: x.get("confidence", 0), reverse=True)[:15]:
            conf = f.get("confidence", 0)
            print(f"  Agent {f.get('agent_id','?'):>2}: {f.get('title','?')[:65]} [{conf:.0%}]")

        # All investigations
        print(f"\n--- ALL INVESTIGATIONS ---")
        r = await c.get("/investigations")
        for inv in r.json().get("investigations", []):
            print(f"  {inv['id']}: {inv['title'][:45]} [{inv.get('status')}] risk={inv.get('risk_score')}")

if __name__ == "__main__":
    asyncio.run(run())
