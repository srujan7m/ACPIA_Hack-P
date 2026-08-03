"""Re-run E2E: upload evidence to existing investigation, run pipeline, verify"""
import asyncio
import httpx
import json
import time

BASE = "http://localhost:8000/api"
INV = "INV-8415BE102D77"

def create_evidence():
    import io, zipfile
    buf = io.BytesIO()
    with zipfile.ZipFile(buf, 'w', zipfile.ZIP_DEFLATED) as zf:
        manifest = {
            "version": "1.0",
            "device_info": {"model": "Xiaomi Redmi Note 12", "os": "Android 14", "imei": "861234567890123", "phone_number": "+91-9876543210"},
            "evidence_files": [
                {"filename": "sms_backup.json", "type": "sms"},
                {"filename": "call_log.json", "type": "calls"},
                {"filename": "contacts.json", "type": "contacts"},
                {"filename": "browser_history.json", "type": "browser"},
                {"filename": "installed_apps.json", "type": "apps"},
                {"filename": "photos_exif.json", "type": "photos"},
                {"filename": "telegram_chats.json", "type": "messaging"},
                {"filename": "file_listing.json", "type": "filesystem"},
                {"filename": "location_history.json", "type": "location"},
                {"filename": "financial_transactions.json", "type": "financial"},
                {"filename": "email_export.json", "type": "email"},
                {"filename": "voice_notes.json", "type": "audio"},
                {"filename": "network_info.json", "type": "network"},
            ],
        }
        zf.writestr("manifest.json", json.dumps(manifest, indent=2))
        sms = {"sms_messages": [
            {"address": "+91-9447123456", "date": "2026-07-15T10:30:00", "body": "Hi! I saw your profile. Can we chat on Telegram?", "type": "received"},
            {"address": "+91-9447123456", "date": "2026-07-16T14:20:00", "body": "Are you on Telegram? Username: @arjun_k_raman", "type": "received"},
            {"address": "+91-9447123456", "date": "2026-07-25T20:15:00", "body": "Send me more photos. I'll pay you 500rs", "type": "received"},
            {"address": "+91-9447123456", "date": "2026-07-25T20:30:00", "body": "If you don't send, I'll share the ones you already sent", "type": "received"},
            {"address": "+91-9447345678", "date": "2026-07-28T13:45:00", "body": "This is Rajesh. You owe us 15 photos.", "type": "received"},
        ]}
        zf.writestr("sms_backup.json", json.dumps(sms))
        calls = {"calls": [
            {"number": "+91-9447123456", "date": "2026-07-15T10:40:00", "duration": 340, "type": "incoming"},
            {"number": "+91-9447123456", "date": "2026-07-25T19:50:00", "duration": 1200, "type": "incoming"},
            {"number": "+91-9447345678", "date": "2026-07-28T13:30:00", "duration": 600, "type": "incoming"},
        ]}
        zf.writestr("call_log.json", json.dumps(calls))
        contacts = {"contacts": [
            {"name": "Amma", "phone": "+91-9876000001", "relation": "family"},
            {"name": "Arjun Raman", "phone": "+91-9447123456", "relation": "unknown", "telegram": "@arjun_k_raman"},
            {"name": "Vivek Nair", "phone": "+91-9447890123", "relation": "unknown"},
            {"name": "Rajesh Kumar", "phone": "+91-9447345678", "relation": "unknown"},
        ]}
        zf.writestr("contacts.json", json.dumps(contacts))
        browser = {"browser_history": [
            {"url": "https://telegram.org", "title": "Download Telegram", "timestamp": "2026-07-16T14:40:00"},
            {"url": "https://www.google.com/search?q=how+to+delete+telegram+messages", "title": "Delete telegram messages", "timestamp": "2026-07-25T21:00:00"},
            {"url": "https://www.google.com/search?q=cyber+police+kerala+complaint", "title": "Cyber police kerala", "timestamp": "2026-07-30T08:30:00"},
        ]}
        zf.writestr("browser_history.json", json.dumps(browser))
        apps = {"installed_apps": [
            {"package": "org.telegram.messenger", "name": "Telegram", "install_date": "2026-07-16"},
            {"package": "com.whatsapp", "name": "WhatsApp"},
            {"package": "com.phonepe.app", "name": "PhonePe"},
        ]}
        zf.writestr("installed_apps.json", json.dumps(apps))
        photos = {"photos": [
            {"filename": "IMG_20260715_102500.jpg", "timestamp": "2026-07-15T10:25:00", "location": "Ernakulam", "gps": {"lat": 9.9312, "lon": 76.2673}},
            {"filename": "IMG_20260725_200500.jpg", "timestamp": "2026-07-25T20:05:00", "location": "Home"},
        ]}
        zf.writestr("photos_exif.json", json.dumps(photos))
        telegram = {"chats": [
            {"chat_name": "Arjun Raman", "chat_type": "private", "messages": [
                {"from": "Arjun Raman", "text": "Hey! Send me more photos", "timestamp": "2026-07-17T15:22:00"},
                {"from": "me", "text": "[photo shared]", "timestamp": "2026-07-17T15:40:00"},
                {"from": "Arjun Raman", "text": "I'll pay you 500rs for each photo", "timestamp": "2026-07-25T20:16:00"},
                {"from": "Arjun Raman", "text": "If you don't I'll share with everyone", "timestamp": "2026-07-25T20:30:00"},
            ]},
            {"chat_name": "Rajesh Kumar", "chat_type": "private", "messages": [
                {"from": "Rajesh Kumar", "text": "I manage payments. You owe 15 photos.", "timestamp": "2026-07-28T13:46:00"},
                {"from": "Rajesh Kumar", "text": "UPI payment sent: 2500rs", "timestamp": "2026-07-30T08:01:00"},
            ]},
        ]}
        zf.writestr("telegram_chats.json", json.dumps(telegram))
        fs = {"files": [
            {"path": "/DCIM/Camera/IMG_20260715_102500.jpg", "size": 3200000},
            {"path": "/Download/Telegram/secret_photo_001.jpg", "size": 2200000},
        ], "deleted_files": [
            {"path": "/DCIM/Camera/IMG_20260717_153500.jpg", "size": 3000000, "deleted": "2026-07-20", "recoverable": True},
        ]}
        zf.writestr("file_listing.json", json.dumps(fs))
        loc = {"locations": [
            {"timestamp": "2026-07-15T08:00:00", "lat": 9.9312, "lon": 76.2673, "place": "Home, Ernakulam"},
            {"timestamp": "2026-07-25T19:00:00", "lat": 9.9312, "lon": 76.2673, "place": "Home"},
        ]}
        zf.writestr("location_history.json", json.dumps(loc))
        fin = {"transactions": [
            {"date": "2026-07-25T20:45:00", "type": "credit", "amount": 500, "upi_id": "arjun@upi"},
            {"date": "2026-07-30T08:02:00", "type": "credit", "amount": 2500, "upi_id": "rajesh@upi"},
        ]}
        zf.writestr("financial_transactions.json", json.dumps(fin))
        email = {"emails": [
            {"from": "arjun.raman@gmail.com", "subject": "Hey!", "date": "2026-07-17T16:00:00", "body": "Send me more photos!"},
        ]}
        zf.writestr("email_export.json", json.dumps(email))
        voice = {"voice_notes": [
            {"filename": "VN_20260725_203000.opus", "duration": 45, "timestamp": "2026-07-25T20:30:00", "transcript": "Please don't share those photos"},
        ]}
        zf.writestr("voice_notes.json", json.dumps(voice))
        net = {"wifi_connections": [{"ssid": "Home_WiFi", "bssid": "AA:BB:CC:DD:EE:01"}]}
        zf.writestr("network_info.json", json.dumps(net))
    buf.seek(0)
    return buf.read()


async def run():
    async with httpx.AsyncClient(base_url=BASE, timeout=120) as c:
        # Upload evidence to existing investigation
        print(f"Uploading evidence to {INV}...")
        evidence = create_evidence()
        files = {"file": ("evidence.zip", evidence, "application/zip")}
        r = await c.post(f"/evidence/upload?inv_id={INV}", files=files)
        print(f"  Upload: {r.status_code} — {r.json()}")

        # Run pipeline
        print(f"\nRunning pipeline...")
        start = time.time()
        r = await c.post(f"/investigations/{INV}/run")
        print(f"  Started: {r.json()}")

        # Poll
        print("\nPolling...")
        for i in range(120):
            await asyncio.sleep(5)
            r = await c.get(f"/investigations/{INV}")
            status = r.json().get("status", "?")
            elapsed = time.time() - start
            print(f"  [{elapsed:.0f}s] Status: {status}")
            if status in ("completed", "failed"):
                break

        total = time.time() - start
        print(f"\nPipeline took {total:.1f}s")

        # Verify
        print("\n=== DATABASE VERIFICATION ===")

        # PostgreSQL
        r = await c.get(f"/investigations/{INV}")
        inv = r.json()
        print(f"\nPostgreSQL: status={inv.get('status')}, risk={inv.get('risk_score')}")

        # MongoDB
        r = await c.get(f"/findings/{INV}")
        data = r.json()
        findings = data.get("findings", [])
        print(f"MongoDB: {len(findings)} findings")
        agents = sorted(set(f.get("agent_id") for f in findings))
        print(f"  Agents: {agents}")

        # Neo4j
        r = await c.get(f"/graph/{INV}")
        if r.status_code == 200:
            graph = r.json()
            print(f"Neo4j: {graph.get('node_count', 0)} nodes, {graph.get('edge_count', 0)} edges")
        else:
            print(f"Neo4j: status {r.status_code}")

        # MinIO
        r = await c.get(f"/evidence/{INV}/files")
        if r.status_code == 200:
            files = r.json().get("files", [])
            print(f"MinIO: {len(files)} files")
        else:
            print(f"MinIO: status {r.status_code}")

        # Tasks
        r = await c.get(f"/pipeline/{INV}/tasks")
        if r.status_code == 200:
            tasks = r.json().get("tasks", [])
            completed = sum(1 for t in tasks if t.get("state") == "completed")
            failed = sum(1 for t in tasks if t.get("state") == "failed")
            print(f"Tasks: {len(tasks)} total, {completed} completed, {failed} failed")

        # Top findings
        print(f"\nTop findings:")
        for f in sorted(findings, key=lambda x: x.get("confidence", 0), reverse=True)[:10]:
            conf = f.get("confidence", 0)
            print(f"  Agent {f.get('agent_id','?'):>2}: {f.get('title','?')[:60]} [{conf:.0%}]")

if __name__ == "__main__":
    asyncio.run(run())
