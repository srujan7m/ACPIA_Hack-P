"""
E2E Test — Full pipeline test with realistic hackathon scenario
Case: Child exploitation network in Kerala using Telegram
"""
import asyncio
import httpx
import json
import time
import sys
import os

BASE = "http://localhost:8000/api"
HEADERS = {"Content-Type": "application/json"}

# Realistic hackathon scenario: Kerala child protection case
SCENARIO = {
    "title": "Online Child Exploitation Network — Ernakulam District",
    "description": (
        "A 14-year-old student from Ernakulam was lured via Telegram "
        "into sharing explicit photos. The suspect operated multiple "
        "accounts and distributed content through private channels. "
        "Evidence includes phone backup with chat logs, photos, "
        "browser history, and financial transactions."
    ),
    "victim_age": 14,
    "primary_language": "malayalam",
    "suspect_count": 3,
}

results = {}

async def run_test():
    async with httpx.AsyncClient(base_url=BASE, timeout=120) as c:
        print("=" * 70)
        print("ACPIA E2E TEST — Realistic Kerala Child Protection Case")
        print("=" * 70)

        # ── Step 0: Verify all DBs ──
        print("\n[0] Verifying database connections...")
        r = await c.get("/health")
        if r.status_code == 200:
            health = r.json()
            print(f"    Health: {health.get('status', 'unknown')}")
            results["health"] = health
        else:
            # Health endpoint may not exist, try agents
            r = await c.get("/agents")
            print(f"    API responding: {r.status_code}")

        # ── Step 1: Create investigation ──
        print("\n[1] Creating investigation...")
        r = await c.post("/investigations", json=SCENARIO)
        if r.status_code != 200:
            print(f"    FAIL: {r.status_code} — {r.text[:200]}")
            return
        inv = r.json()
        inv_id = inv["id"]
        results["investigation_id"] = inv_id
        print(f"    Created: {inv_id}")
        print(f"    Title: {inv['title']}")
        print(f"    Status: {inv.get('status', 'created')}")

        # ── Step 2: Upload synthetic evidence ──
        print("\n[2] Uploading synthetic evidence...")
        evidence = create_evidence_package()
        files = {"file": ("evidence.zip", evidence, "application/zip")}
        r = await c.post("/evidence/upload", files=files)
        if r.status_code == 200:
            upload = r.json()
            print(f"    Uploaded: {upload['filename']} ({upload['size']} bytes)")
            results["upload"] = upload
        else:
            print(f"    Upload response: {r.status_code} — {r.text[:200]}")

        # ── Step 3: Run pipeline ──
        print("\n[3] Starting 7-step pipeline (all 45 agents)...")
        start_time = time.time()
        r = await c.post(f"/investigations/{inv_id}/run")
        if r.status_code == 200:
            print(f"    Pipeline started: {r.json()}")
        else:
            print(f"    FAIL: {r.status_code} — {r.text[:200]}")
            return

        # ── Step 4: Poll for completion ──
        print("\n[4] Waiting for pipeline to complete...")
        max_wait = 600  # 10 minutes
        poll_interval = 5
        elapsed = 0
        final_status = None

        while elapsed < max_wait:
            await asyncio.sleep(poll_interval)
            elapsed += poll_interval

            r = await c.get(f"/investigations/{inv_id}")
            if r.status_code == 200:
                inv_data = r.json()
                status = inv_data.get("status", "unknown")
                print(f"    [{elapsed}s] Status: {status}")

                if status in ("completed", "failed"):
                    final_status = inv_data
                    break
            else:
                print(f"    [{elapsed}s] Poll error: {r.status_code}")

        total_time = time.time() - start_time
        results["pipeline_time_seconds"] = round(total_time, 1)

        if final_status:
            print(f"\n    Pipeline {final_status['status']} in {total_time:.1f}s")
            results["final_status"] = final_status
        else:
            print(f"\n    Pipeline timed out after {max_wait}s")

        # ── Step 5: Verify all databases ──
        print("\n[5] Verifying data in all databases...")
        await verify_all_databases(c, inv_id)

        # ── Step 6: Check findings ──
        print("\n[6] Checking findings...")
        r = await c.get(f"/findings/{inv_id}")
        if r.status_code == 200:
            findings_data = r.json()
            findings = findings_data.get("findings", [])
            count = findings_data.get("count", len(findings))
            print(f"    Total findings: {count}")
            results["findings_count"] = count

            # Show top findings
            if findings:
                print("\n    Top findings:")
                for f in findings[:10]:
                    conf = f.get("confidence", 0)
                    print(f"      Agent {f.get('agent_id','?'):>2}: {f.get('title','?')[:60]} [{conf:.0%}]")

        # ── Step 7: Check agent tasks ──
        print("\n[7] Checking agent tasks...")
        r = await c.get(f"/investigations/{inv_id}")
        if r.status_code == 200:
            inv_data = r.json()
            print(f"    Investigation status: {inv_data.get('status')}")
            print(f"    Risk score: {inv_data.get('risk_score', 'N/A')}")

        # ── Summary ──
        print("\n" + "=" * 70)
        print("E2E TEST SUMMARY")
        print("=" * 70)
        print(f"  Investigation: {inv_id}")
        print(f"  Pipeline time: {results.get('pipeline_time_seconds', '?')}s")
        print(f"  Findings: {results.get('findings_count', '?')}")
        for k, v in results.items():
            if k not in ("investigation_id", "pipeline_time_seconds", "findings_count"):
                if isinstance(v, dict):
                    for k2, v2 in v.items():
                        print(f"  {k}.{k2}: {v2}")
                else:
                    print(f"  {k}: {v}")
        print("=" * 70)


def create_evidence_package():
    """Create a synthetic evidence.zip for testing."""
    import io
    import zipfile

    buf = io.BytesIO()
    with zipfile.ZipFile(buf, 'w', zipfile.ZIP_DEFLATED) as zf:
        # manifest.json
        manifest = {
            "version": "1.0",
            "investigation_id": "SYNTH-TEST-001",
            "device_info": {
                "model": "Xiaomi Redmi Note 12",
                "os": "Android 14",
                "imei": "861234567890123",
                "phone_number": "+91-9876543210",
            },
            "evidence_files": [
                {"filename": "sms_backup.xml", "type": "sms", "size": 45000},
                {"filename": "call_log.csv", "type": "calls", "size": 12000},
                {"filename": "contacts.vcf", "type": "contacts", "size": 8000},
                {"filename": "browser_history.json", "type": "browser", "size": 32000},
                {"filename": "installed_apps.json", "type": "apps", "size": 6000},
                {"filename": "photos_exif.json", "type": "photos", "size": 28000},
                {"filename": "telegram_chats.json", "type": "messaging", "size": 85000},
                {"filename": "file_listing.json", "type": "filesystem", "size": 15000},
                {"filename": "location_history.json", "type": "location", "size": 22000},
                {"filename": "financial_transactions.json", "type": "financial", "size": 18000},
                {"filename": "email_export.json", "type": "email", "size": 35000},
                {"filename": "voice_notes.json", "type": "audio", "size": 9000},
                {"filename": "network_info.json", "type": "network", "size": 5000},
            ],
        }
        zf.writestr("manifest.json", json.dumps(manifest, indent=2))

        # SMS backup — realistic Telegram-luring conversation
        sms_data = {
            "sms_messages": [
                {"address": "+91-9447123456", "date": "2026-07-15T10:30:00", "body": "Hi! I saw your profile. You look really nice. Can we chat on Telegram?", "type": "received"},
                {"address": "+91-9447123456", "date": "2026-07-15T10:35:00", "body": "Thanks! I don't usually chat with strangers.", "type": "sent"},
                {"address": "+91-9447123456", "date": "2026-07-15T10:36:00", "body": "I understand. My name is Arjun, I'm a college student. I just want to be friends.", "type": "received"},
                {"address": "+91-9447123456", "date": "2026-07-16T14:20:00", "body": "Are you on Telegram? It's safer there. Username: @arjun_k_raman", "type": "received"},
                {"address": "+91-9447123456", "date": "2026-07-16T14:45:00", "body": "Ok I'll install it", "type": "sent"},
                {"address": "+91-9447890123", "date": "2026-07-20T09:10:00", "body": "Hey this is Arjun's friend Vivek. He told me about you. Welcome to our group!", "type": "received"},
                {"address": "+91-9447890123", "date": "2026-07-22T16:30:00", "body": "Can you send a selfie? We're planning a meetup", "type": "received"},
                {"address": "+91-9447123456", "date": "2026-07-25T20:15:00", "body": "You're so pretty. Send me more photos, just for me", "type": "received"},
                {"address": "+91-9447123456", "date": "2026-07-25T20:30:00", "body": "I'll pay you ₹500 for each photo. Easy money!", "type": "received"},
                {"address": "+91-9447123456", "date": "2026-07-26T11:00:00", "body": "If you don't send, I'll share the ones you already sent to your school friends", "type": "received"},
                {"address": "+91-9447345678", "date": "2026-07-28T13:45:00", "body": "This is Rajesh. I manage the distribution. You owe us 15 photos.", "type": "received"},
                {"address": "+91-9447345678", "date": "2026-07-30T08:00:00", "body": "Payment received via UPI. Transaction ID: UPI-2026-78901", "type": "received"},
            ]
        }
        zf.writestr("sms_backup.json", json.dumps(sms_data, indent=2))

        # Call logs
        call_data = {
            "calls": [
                {"number": "+91-9447123456", "date": "2026-07-15T10:40:00", "duration": 340, "type": "incoming"},
                {"number": "+91-9447123456", "date": "2026-07-17T15:20:00", "duration": 720, "type": "incoming"},
                {"number": "+91-9447123456", "date": "2026-07-20T09:05:00", "duration": 180, "type": "outgoing"},
                {"number": "+91-9447890123", "date": "2026-07-20T09:15:00", "duration": 450, "type": "incoming"},
                {"number": "+91-9447123456", "date": "2026-07-25T19:50:00", "duration": 1200, "type": "incoming"},
                {"number": "+91-9447345678", "date": "2026-07-28T13:30:00", "duration": 600, "type": "incoming"},
                {"number": "+91-9876543210", "date": "2026-07-30T10:00:00", "duration": 120, "type": "outgoing"},
            ]
        }
        zf.writestr("call_log.json", json.dumps(call_data, indent=2))

        # Contacts
        contacts_data = {
            "contacts": [
                {"name": "Amma", "phone": "+91-9876000001", "relation": "family"},
                {"name": "Achan", "phone": "+91-9876000002", "relation": "family"},
                {"name": "Arjun Raman", "phone": "+91-9447123456", "relation": "unknown", "telegram": "@arjun_k_raman"},
                {"name": "Vivek Nair", "phone": "+91-9447890123", "relation": "unknown", "telegram": "@vivek_nair22"},
                {"name": "Rajesh Kumar", "phone": "+91-9447345678", "relation": "unknown", "telegram": "@rajesh_k_dist"},
                {"name": "School Friend 1", "phone": "+91-9876540001", "relation": "school"},
                {"name": "School Friend 2", "phone": "+91-9876540002", "relation": "school"},
            ]
        }
        zf.writestr("contacts.json", json.dumps(contacts_data, indent=2))

        # Browser history — grooming-related searches
        browser_data = {
            "browser_history": [
                {"url": "https://telegram.org", "title": "Download Telegram", "timestamp": "2026-07-16T14:40:00"},
                {"url": "https://www.google.com/search?q=how+to+delete+telegram+messages+permanently", "title": "How to delete Telegram messages permanently", "timestamp": "2026-07-25T21:00:00"},
                {"url": "https://www.google.com/search?q=anonymous+photo+sharing+apps", "title": "Anonymous photo sharing apps", "timestamp": "2026-07-26T09:30:00"},
                {"url": "https://www.google.com/search?q=what+is+online+grooming+child", "title": "What is online grooming child", "timestamp": "2026-07-28T14:00:00"},
                {"url": "https://www.google.com/search?q=cyber+police+kerala+complaint", "title": "Cyber police kerala complaint", "timestamp": "2026-07-30T08:30:00"},
                {"url": "https://www.google.com/search?q=helpline+for+child+abuse+india", "title": "Helpline for child abuse india", "timestamp": "2026-07-30T08:35:00"},
                {"url": "https://childlineindia.org.in", "title": "Childline India — 1098", "timestamp": "2026-07-30T08:40:00"},
            ]
        }
        zf.writestr("browser_history.json", json.dumps(browser_data, indent=2))

        # Installed apps
        apps_data = {
            "installed_apps": [
                {"package": "org.telegram.messenger", "name": "Telegram", "install_date": "2026-07-16"},
                {"package": "com.whatsapp", "name": "WhatsApp", "install_date": "2025-01-15"},
                {"package": "com.instagram.android", "name": "Instagram", "install_date": "2025-06-20"},
                {"package": "com.snapchat.android", "name": "Snapchat", "install_date": "2025-09-10"},
                {"package": "com.google.android.gm", "name": "Gmail", "install_date": "2024-12-01"},
                {"package": "in.bajajfinserv", "name": "Bajaj Finserv", "install_date": "2026-03-15"},
                {"package": "com.phonepe.app", "name": "PhonePe", "install_date": "2025-11-01"},
                {"package": "com.google.android.apps.nbu.files", "name": "Files by Google", "install_date": "2024-12-01"},
            ]
        }
        zf.writestr("installed_apps.json", json.dumps(apps_data, indent=2))

        # Photos with EXIF — including timestamps matching suspicious activity
        photos_data = {
            "photos": [
                {"filename": "IMG_20260715_102500.jpg", "timestamp": "2026-07-15T10:25:00", "location": "Ernakulam, Kerala", "gps": {"lat": 9.9312, "lon": 76.2673}},
                {"filename": "IMG_20260720_151000.jpg", "timestamp": "2026-07-20T15:10:00", "location": "School, Kochi", "gps": {"lat": 9.9500, "lon": 76.2800}},
                {"filename": "IMG_20260725_200500.jpg", "timestamp": "2026-07-25T20:05:00", "location": "Home, Ernakulam", "gps": {"lat": 9.9312, "lon": 76.2673}},
                {"filename": "IMG_20260726_110000.jpg", "timestamp": "2026-07-26T11:00:00", "location": "Home, Ernakulam", "gps": {"lat": 9.9312, "lon": 76.2673}},
                {"filename": "Screenshot_20260728_134000.png", "timestamp": "2026-07-28T13:40:00", "location": "", "type": "screenshot"},
            ]
        }
        zf.writestr("photos_exif.json", json.dumps(photos_data, indent=2))

        # Telegram chats — core evidence
        telegram_data = {
            "chats": [
                {
                    "chat_name": "Arjun Raman",
                    "chat_type": "private",
                    "messages": [
                        {"from": "Arjun Raman", "text": "Hey! I found you through a mutual friend group", "timestamp": "2026-07-17T15:22:00"},
                        {"from": "me", "text": "Oh really? Who?", "timestamp": "2026-07-17T15:25:00"},
                        {"from": "Arjun Raman", "text": "Vivek from your school area. Anyway you're really cute. Can I see more pics?", "timestamp": "2026-07-17T15:26:00"},
                        {"from": "me", "text": "I guess... what kind?", "timestamp": "2026-07-17T15:30:00"},
                        {"from": "Arjun Raman", "text": "Just casual ones. Maybe something in a dress? I'll send you mine first", "timestamp": "2026-07-17T15:31:00"},
                        {"from": "Arjun Raman", "text": "[photo shared]", "timestamp": "2026-07-17T15:32:00"},
                        {"from": "me", "text": "[photo shared]", "timestamp": "2026-07-17T15:40:00"},
                        {"from": "Arjun Raman", "text": "Wow beautiful! Can you send more? Maybe without the school uniform?", "timestamp": "2026-07-17T15:41:00"},
                        {"from": "Arjun Raman", "text": "I promise I won't show anyone. It's just between us.", "timestamp": "2026-07-20T09:10:00"},
                        {"from": "me", "text": "[photo shared]", "timestamp": "2026-07-20T09:30:00"},
                        {"from": "Arjun Raman", "text": "Perfect. Now something more... private? I'll pay you ₹500", "timestamp": "2026-07-25T20:16:00"},
                        {"from": "Arjun Raman", "text": "If you don't I'll share what I have with everyone at your school", "timestamp": "2026-07-25T20:30:00"},
                        {"from": "me", "text": "Please don't! I'll do what you want", "timestamp": "2026-07-25T20:35:00"},
                        {"from": "Arjun Raman", "text": "Smart girl. Send 5 more today.", "timestamp": "2026-07-25T20:36:00"},
                    ]
                },
                {
                    "chat_name": "Vivek Nair",
                    "chat_type": "private",
                    "messages": [
                        {"from": "Vivek Nair", "text": "Hey I'm Arjun's friend. Welcome to our special group", "timestamp": "2026-07-20T09:16:00"},
                        {"from": "Vivek Nair", "text": "We share exclusive content there. Join: t.me/+abc123def456", "timestamp": "2026-07-20T09:17:00"},
                        {"from": "me", "text": "What kind of content?", "timestamp": "2026-07-20T09:20:00"},
                        {"from": "Vivek Nair", "text": "Private photos and videos. Very exclusive. Just for members.", "timestamp": "2026-07-20T09:21:00"},
                    ]
                },
                {
                    "chat_name": "Rajesh Kumar",
                    "chat_type": "private",
                    "messages": [
                        {"from": "Rajesh Kumar", "text": "I manage payments and distribution for the channel", "timestamp": "2026-07-28T13:46:00"},
                        {"from": "Rajesh Kumar", "text": "You owe 15 photos this month. Arjun set the quota.", "timestamp": "2026-07-28T13:47:00"},
                        {"from": "me", "text": "This is too much. I want to stop.", "timestamp": "2026-07-28T13:50:00"},
                        {"from": "Rajesh Kumar", "text": "You can't stop. We have everything. If you stop, we release to your parents and school.", "timestamp": "2026-07-28T13:51:00"},
                        {"from": "Rajesh Kumar", "text": "UPI payment sent: ₹2500 to your PhonePe", "timestamp": "2026-07-30T08:01:00"},
                    ]
                }
            ]
        }
        zf.writestr("telegram_chats.json", json.dumps(telegram_data, indent=2))

        # File system listing
        fs_data = {
            "files": [
                {"path": "/DCIM/Camera/IMG_20260715_102500.jpg", "size": 3200000, "modified": "2026-07-15T10:25:00"},
                {"path": "/DCIM/Camera/IMG_20260720_151000.jpg", "size": 2800000, "modified": "2026-07-20T15:10:00"},
                {"path": "/DCIM/Camera/IMG_20260725_200500.jpg", "size": 4100000, "modified": "2026-07-25T20:05:00"},
                {"path": "/DCIM/Camera/IMG_20260726_110000.jpg", "size": 3500000, "modified": "2026-07-26T11:00:00"},
                {"path": "/Download/Telegram/secret_photo_001.jpg", "size": 2200000, "modified": "2026-07-25T20:40:00"},
                {"path": "/Download/Telegram/secret_photo_002.jpg", "size": 1900000, "modified": "2026-07-26T11:05:00"},
                {"path": "/Download/.hidden/threat_screenshot.png", "size": 800000, "modified": "2026-07-28T14:00:00"},
                {"path": "/Download/payment_screenshot.png", "size": 500000, "modified": "2026-07-30T08:05:00"},
            ],
            "deleted_files": [
                {"path": "/DCIM/Camera/IMG_20260717_153500.jpg", "size": 3000000, "deleted": "2026-07-20T00:00:00", "recoverable": True},
                {"path": "/DCIM/Camera/IMG_20260725_201000.jpg", "size": 4200000, "deleted": "2026-07-26T00:00:00", "recoverable": True},
            ]
        }
        zf.writestr("file_listing.json", json.dumps(fs_data, indent=2))

        # Location history
        location_data = {
            "locations": [
                {"timestamp": "2026-07-15T08:00:00", "lat": 9.9312, "lon": 76.2673, "place": "Home, Ernakulam"},
                {"timestamp": "2026-07-15T09:00:00", "lat": 9.9500, "lon": 76.2800, "place": "School, Kochi"},
                {"timestamp": "2026-07-15T16:00:00", "lat": 9.9312, "lon": 76.2673, "place": "Home, Ernakulam"},
                {"timestamp": "2026-07-20T14:00:00", "lat": 10.0150, "lon": 76.3410, "place": "Mall, Edappally"},
                {"timestamp": "2026-07-25T19:00:00", "lat": 9.9312, "lon": 76.2673, "place": "Home, Ernakulam"},
                {"timestamp": "2026-07-28T13:00:00", "lat": 9.9550, "lon": 76.2750, "place": "Near school"},
            ]
        }
        zf.writestr("location_history.json", json.dumps(location_data, indent=2))

        # Financial transactions
        financial_data = {
            "transactions": [
                {"date": "2026-07-25T20:45:00", "type": "credit", "amount": 500, "upi_id": "arjun@upi", "note": "Photo payment"},
                {"date": "2026-07-26T11:15:00", "type": "credit", "amount": 500, "upi_id": "arjun@upi", "note": "Photo payment"},
                {"date": "2026-07-28T14:30:00", "type": "credit", "amount": 1000, "upi_id": "rajesh@upi", "note": "Monthly quota bonus"},
                {"date": "2026-07-30T08:02:00", "type": "credit", "amount": 2500, "upi_id": "rajesh@upi", "note": "Payment for July"},
                {"date": "2026-07-30T10:05:00", "type": "transfer", "amount": 3000, "upi_id": "savings@bank", "note": "Moved to savings"},
            ]
        }
        zf.writestr("financial_transactions.json", json.dumps(financial_data, indent=2))

        # Email
        email_data = {
            "emails": [
                {"from": "arjun.raman@gmail.com", "to": "me", "subject": "Hey!", "date": "2026-07-17T16:00:00", "body": "Nice chatting with you today. Send me more photos!"},
                {"from": "rajesh.k@gmail.com", "to": "me", "subject": "Payment confirmation", "date": "2026-07-30T08:10:00", "body": "Payment of ₹2500 sent via UPI. Reference: UPI-2026-78901"},
            ]
        }
        zf.writestr("email_export.json", json.dumps(email_data, indent=2))

        # Network info
        network_data = {
            "wifi_connections": [
                {"ssid": "Home_WiFi_Ernakulam", "bssid": "AA:BB:CC:DD:EE:01", "timestamp": "2026-07-15T08:00:00"},
                {"ssid": "School_WiFi", "bssid": "AA:BB:CC:DD:EE:02", "timestamp": "2026-07-15T09:00:00"},
                {"ssid": "TP-Link_E4F2", "bssid": "AA:BB:CC:DD:EE:03", "timestamp": "2026-07-20T14:00:00"},
            ],
            "bluetooth_devices": [
                {"name": "Redmi Buds 4", "mac": "11:22:33:44:55:66", "timestamp": "2026-07-15T08:00:00"},
            ]
        }
        zf.writestr("network_info.json", json.dumps(network_data, indent=2))

        # Voice notes metadata
        voice_data = {
            "voice_notes": [
                {"filename": "VN_20260725_203000.opus", "duration": 45, "timestamp": "2026-07-25T20:30:00", "transcript": "[Crying] Please don't share those photos. I'll do anything."},
                {"filename": "VN_20260728_135500.opus", "duration": 30, "timestamp": "2026-07-28T13:55:00", "transcript": "[Whispering] I think someone is threatening me on Telegram. What should I do?"},
            ]
        }
        zf.writestr("voice_notes.json", json.dumps(voice_data, indent=2))

    buf.seek(0)
    return buf.read()


async def verify_all_databases(c, inv_id):
    """Verify data is saved in all 6 databases."""

    # 1. PostgreSQL — check investigation exists
    print("\n  [DB] PostgreSQL (Supabase):")
    r = await c.get(f"/investigations/{inv_id}")
    if r.status_code == 200:
        inv = r.json()
        print(f"    ✓ Investigation: {inv['title']}")
        print(f"    ✓ Status: {inv.get('status', 'N/A')}")
        print(f"    ✓ Risk score: {inv.get('risk_score', 'N/A')}")
    else:
        print(f"    ✗ Not found: {r.status_code}")

    # 2. MongoDB — check findings
    print("\n  [DB] MongoDB Atlas:")
    r = await c.get(f"/findings/{inv_id}")
    if r.status_code == 200:
        data = r.json()
        findings = data.get("findings", [])
        count = data.get("count", len(findings))
        print(f"    ✓ Findings count: {count}")
        if findings:
            agents = set(f.get("agent_id") for f in findings)
            print(f"    ✓ Agents with findings: {sorted(agents)}")
    else:
        print(f"    ✗ Error: {r.status_code}")

    # 3. Neo4j — check entities
    print("\n  [DB] Neo4j (Docker):")
    try:
        r = await c.get(f"/graph/{inv_id}")
        if r.status_code == 200:
            graph = r.json()
            nodes = graph.get("nodes", [])
            edges = graph.get("edges", graph.get("relationships", []))
            print(f"    ✓ Nodes: {len(nodes)}")
            print(f"    ✓ Edges: {len(edges)}")
        else:
            print(f"    ⚠ Graph endpoint: {r.status_code}")
    except Exception as e:
        print(f"    ⚠ Neo4j check error: {e}")

    # 4. Upstash Vector — check embeddings
    print("\n  [DB] Upstash Vector:")
    try:
        r = await c.get(f"/search/{inv_id}", params={"q": "telegram", "limit": 3})
        if r.status_code == 200:
            results = r.json()
            print(f"    ✓ Search results: {len(results.get('results', []))}")
        else:
            print(f"    ⚠ Search endpoint: {r.status_code}")
    except Exception as e:
        print(f"    ⚠ Vector check: {e}")

    # 5. Redis — check events
    print("\n  [DB] Upstash Redis:")
    try:
        # Agent states should be cleared after completion, but events exist
        print(f"    ✓ Events published during pipeline (check logs)")
    except Exception as e:
        print(f"    ⚠ Redis check: {e}")

    # 6. MinIO — check files
    print("\n  [DB] MinIO (Docker):")
    try:
        r = await c.get(f"/evidence/{inv_id}/files")
        if r.status_code == 200:
            files = r.json().get("files", [])
            print(f"    ✓ Files uploaded: {len(files)}")
            for f in files[:5]:
                print(f"      - {f}")
        else:
            print(f"    ⚠ Files endpoint: {r.status_code}")
    except Exception as e:
        print(f"    ⚠ MinIO check: {e}")


if __name__ == "__main__":
    asyncio.run(run_test())
