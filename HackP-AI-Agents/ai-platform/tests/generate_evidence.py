"""
Generate realistic HAC'KP evidence zip matching the real ingester format.
Structure: evidence/device/info.json, evidence/communication/sms.json, etc.
Data is flat arrays/dicts (no wrapper keys).
"""
import json
import zipfile
import os
import time
import random
from datetime import datetime, timedelta

random.seed(42)  # Reproducible

# ── Helper ──
def ts(year, month, day, hour=12, minute=0):
    return int(datetime(year, month, day, hour, minute).timestamp() * 1000)

def ts_now_offset(days_ago=0, hours_ago=0):
    dt = datetime.now() - timedelta(days=days_ago, hours=hours_ago)
    return int(dt.timestamp() * 1000)

# ── Device Info ──
device_info = {
    "manufacturer": "Samsung",
    "model": "SM-A546B",
    "device": "a54x",
    "androidVersion": "14",
    "sdkLevel": 34,
    "buildFingerprint": "samsung/a54xnsxx/a54x:14/UP1A.231005.007/A546BXXU4CXD1:user/release-keys",
    "buildNumber": "UP1A.231005.007.A546BXXU4CXD1",
    "securityPatch": "2026-07-05",
    "bootloader": "BL-A546B-0003",
    "hardware": "s5e8845",
    "serialNo": "R5CX21JFZJH",
    "basebandVersion": "A546BXXU4CXD1",
    "kernelVersion": "5.15.137-android14-11-gce23a2a3e2d4",
    "timezone": "Asia/Kolkata",
    "locale": "en_IN",
    "meminfo": "MemTotal: 8034688 kB\nMemFree: 2148352 kB\nMemAvailable: 4892160 kB",
    "cpuinfo": "Processor : ARMv8 Processor rev 1 (v8l)\nprocessor : 0-5\nBogoMIPS : 48.00",
    "uptime": "1234567",
    "loadavg": "2.15 1.89 1.76 3/892 12345",
    "usbDebugging": False,
    "developerOptions": False,
    "airplaneMode": False,
    "isRooted": False,
    "rootMethod": "none",
    "rootDetectionDetails": [
        "no su binary detected",
        "no Magisk detected",
        "build tags are release-keys"
    ],
    "isEncrypted": True
}

sim_info = {
    "sim1_operator": "Jio",
    "sim1_mccmnc": "405862",
    "sim1_country": "in",
    "sim1_serial": "8991405862000123456",
    "imbp_i1": "",
    "imei2": "",
    "networkType": "NR_SA",
    "signalStrength": "-78",
    "dataRoaming": "0",
    "sim2_operator": "Airtel",
    "sim2_mccmnc": "40445"
}

security_settings = {
    "adb_enabled": 0,
    "development_settings": 0,
    "install_non_market_apps": 1,
    "mock_location_allowed": 0,
    "allow_mock_location": 0,
    "accessibility_services_raw": "com.google.android.marvin.talkback/com.google.android.marvin.talkback.TalkBackService",
    "accessibility_services": ["com.google.android.marvin.talkback"],
    "device_admin_apps": ["com.samsung.android.mdm"],
    "overlay_info": "",
    "encryption_status": "encrypted",
    "root_check": "clean"
}

# ── SMS (80 messages) ──
sms_messages = []
contacts_phone = [
    "+91 98765 43210",  # Priya (friend)
    "+91 87654 32109",  # Rahul (unknown)
    "+91 76543 21098",  # Mom
    "+91 65432 10987",  # Dad
    "+91 54321 09876",  # Unknown
    "+91 43210 98765",  # School
    "+91 32109 87654",  # Unknown2
    "+91 21098 76543",  # Unknown3
]

sms_bodies_innocent = [
    "Hey, how are you?", "I'm fine, coming to school tomorrow",
    "Did you finish the homework?", "Yeah, maths was tough",
    "Mom said dinner at 8", "Ok I'll be home by 7",
    "Happy birthday! 🎂", "Thanks a lot!",
    "What time is the bus?", "7:30 AM from the main stop",
    "Can you help with science project?", "Sure, let's meet at library",
    "Did you watch the match last night?", "Yes! What a game!",
    "I'll bring the notes tomorrow", "Thanks, you're the best",
    "How was your weekend?", "Good, went to the park",
    "Are you coming to the party?", "Yes, bringing snacks",
    "See you at tuition", "Ok, 4 PM right?",
    "Mom needs your mom's number", "I'll ask and tell you",
    "The exam is next week", "I know, studying hard",
    "Don't forget to bring your ID card", "Got it in my bag",
    "Where are you now?", "Walking home from school",
    "Be careful, it's raining", "I have an umbrella",
    "Did you submit the assignment?", "Yes, this morning",
    "Let's go to the mall this weekend", "Sounds great!",
    "What did you eat for lunch?", "Rice and dal",
    "Can I borrow your textbook?", "Sure, bring it back tomorrow",
    "The teacher is absent today", "Oh, which period?",
]

sms_bodies_suspicious = [
    "Don't tell anyone about our chats",
    "I got you a gift, come collect it alone",
    "You're so mature for your age",
    "Delete this message after reading",
    "I know a secret place we can meet",
    "Your parents don't understand you like I do",
    "Just between us, okay?",
    "I'll be waiting at the usual spot",
    "Trust me, this is our little secret",
    "You can tell me anything, I won't judge",
    "I found some nice photos of you",
    "Let's video call tonight when everyone is asleep",
    "I sent you something special on Telegram",
    "Don't add me on your main account",
    "Use this number only for me",
    "I'm not like other adults",
    "You're special to me",
    "I want to meet you this weekend, just us",
    "Don't post about this on social media",
    "I'll pick you up from school tomorrow",
]

for i in range(80):
    phone = random.choice(contacts_phone)
    msg_type = random.choice(["sent", "received"])
    is_suspicious = i >= 60  # Last 20 are suspicious
    if is_suspicious:
        body = random.choice(sms_bodies_suspicious)
    else:
        body = random.choice(sms_bodies_innocent)
    hour = random.randint(6, 23)
    minute = random.randint(0, 59)
    sms_messages.append({
        "address": phone.replace("+91 ", "91"),
        "type": msg_type,
        "date": ts_now_offset(days_ago=random.randint(0, 30), hours_ago=hour) + minute * 60000,
        "body": body,
        "read": 1 if msg_type == "received" else 0
    })

# ── Calls (30 calls) ──
calls = []
for i in range(30):
    phone = random.choice(contacts_phone)
    call_type = random.choice(["incoming", "outgoing", "rejected", "missed"])
    calls.append({
        "phone_number": phone.replace("+91 ", "91"),
        "type": call_type,
        "date": ts_now_offset(days_ago=random.randint(0, 30), hours_ago=random.randint(6, 23)),
        "duration_seconds": random.randint(0, 1800) if call_type not in ["rejected", "missed"] else 0,
        "contact_name": random.choice(["", "", "Mom", "Dad", "Priya", ""])
    })

# ── Contacts (25 contacts) ──
contacts = []
contact_names = [
    ("Mom", "+91 76543 21098"), ("Dad", "+91 65432 10987"),
    ("Priya", "+91 98765 43210"), ("Rahul", "+91 87654 32109"),
    ("School Office", "+91 43210 98765"), ("Dr. Sharma", "+91 12345 67890"),
    ("Aunt Meera", "+91 11111 22222"), ("Uncle Raj", "+91 33333 44444"),
    ("Priya's Mom", "+91 55555 66666"), ("Rahul's Dad", "+91 77777 88888"),
    ("Tuition Sir", "+91 99999 00000"), ("Neighbour Aunty", "+91 22222 33333"),
    ("Bus Driver", "+91 44444 55555"), ("Cousin Amit", "+91 66666 77777"),
    ("Friend Sita", "+91 88888 99999"), ("Unknown +91 12345 67891", "+91 12345 67891"),
    ("", "+91 23456 78901"), ("", "+91 34567 89012"),
    ("", "+91 45678 90123"), ("", "+91 56789 01234"),
    ("Spam Call", "+91 67890 12345"), ("", "+91 78901 23456"),
    ("Insurance Agent", "+91 89012 34567"), ("", "+91 90123 45678"),
    ("Bank", "+91 01234 56789"),
]
for name, phone in contact_names:
    contacts.append({
        "display_name": name if name else phone,
        "phone_number": phone,
        "phone_type": random.choice([1, 2, 3])
    })

# ── Installed Apps (92 apps — use real-ish package names) ──
installed_apps = [
    {"package_name": "com.whatsapp", "version_name": "2.24.25.78", "version_code": 242578000, "is_system_app": False, "is_enabled": True, "requested_permissions": ["READ_CONTACTS", "READ_SMS", "CAMERA", "RECORD_AUDIO", "ACCESS_FINE_LOCATION"]},
    {"package_name": "com.instagram.android", "version_name": "312.0.0.45.109", "version_code": 3120045109, "is_system_app": False, "is_enabled": True, "requested_permissions": ["CAMERA", "READ_CONTACTS", "ACCESS_FINE_LOCATION"]},
    {"package_name": "com.facebook.katana", "version_name": "495.0.0.0.69", "version_code": 495000069, "is_system_app": False, "is_enabled": True, "requested_permissions": ["READ_CONTACTS", "ACCESS_FINE_LOCATION"]},
    {"package_name": "org.telegram.messenger", "version_name": "11.2.3", "version_code": 51123, "is_system_app": False, "is_enabled": True, "requested_permissions": ["READ_CONTACTS", "CAMERA", "RECORD_AUDIO"]},
    {"package_name": "com.snapchat.android", "version_name": "12.56.0.43", "version_code": 1256043, "is_system_app": False, "is_enabled": True, "requested_permissions": ["CAMERA", "READ_CONTACTS", "ACCESS_FINE_LOCATION"]},
    {"package_name": "com.spotify.music", "version_name": "9.0.2.574", "version_code": 9002574, "is_system_app": False, "is_enabled": True, "requested_permissions": []},
    {"package_name": "com.google.android.youtube", "version_name": "19.29.37", "version_code": 192937000, "is_system_app": True, "is_enabled": True, "requested_permissions": []},
    {"package_name": "com.google.android.gmail", "version_name": "2024.07.07.646635759", "version_code": 20240707, "is_system_app": True, "is_enabled": True, "requested_permissions": ["READ_CONTACTS"]},
    {"package_name": "com.google.android.maps", "version_name": "24.28.04", "version_code": 242804000, "is_system_app": True, "is_enabled": True, "requested_permissions": ["ACCESS_FINE_LOCATION"]},
    {"package_name": "com.android.chrome", "version_name": "127.0.6533.72", "version_code": 653307200, "is_system_app": True, "is_enabled": True, "requested_permissions": []},
    {"package_name": "com.android.vending", "version_name": "41.2.21-31", "version_code": 84122131, "is_system_app": True, "is_enabled": True, "requested_permissions": []},
    {"package_name": "com.samsung.android.camera", "version_name": "14.0.0.99", "version_code": 140000990, "is_system_app": True, "is_enabled": True, "requested_permissions": ["CAMERA", "RECORD_AUDIO"]},
    {"package_name": "com.samsung.android.gallery", "version_name": "14.0.0.55", "version_code": 140000550, "is_system_app": True, "is_enabled": True, "requested_permissions": ["READ_EXTERNAL_STORAGE"]},
    {"package_name": "com.samsung.android.messaging", "version_name": "15.0.25.15", "version_code": 1502500015, "is_system_app": True, "is_enabled": True, "requested_permissions": ["READ_SMS", "SEND_SMS", "READ_CONTACTS"]},
    {"package_name": "com.samsung.android.phone", "version_name": "15.0.25.10", "version_code": 1502500010, "is_system_app": True, "is_enabled": True, "requested_permissions": ["READ_CONTACTS", "CALL_PHONE"]},
    {"package_name": "com.android.settings", "version_name": "14", "version_code": 34, "is_system_app": True, "is_enabled": True, "requested_permissions": []},
    {"package_name": "com.samsung.android.calendar", "version_name": "14.0.0.33", "version_code": 140000330, "is_system_app": True, "is_enabled": True, "requested_permissions": ["READ_CALENDAR"]},
    {"package_name": "com.samsung.android.clock", "version_name": "14.0.0.21", "version_code": 140000210, "is_system_app": True, "is_enabled": True, "requested_permissions": []},
    {"package_name": "com.sec.android.app.sbrowser", "version_name": "25.0.0.35", "version_code": 250000350, "is_system_app": True, "is_enabled": True, "requested_permissions": []},
    {"package_name": "com.samsung.android.myfile", "version_name": "15.0.0.27", "version_code": 150000270, "is_system_app": True, "is_enabled": True, "requested_permissions": ["READ_EXTERNAL_STORAGE"]},
    # ── Suspicious apps ──
    {"package_name": "com隐藏文件管理器", "version_name": "3.2.1", "version_code": 321, "is_system_app": False, "is_enabled": True, "requested_permissions": ["READ_EXTERNAL_STORAGE", "WRITE_EXTERNAL_STORAGE", "READ_CONTACTS"]},
    {"package_name": "com.shredder.secure", "version_name": "2.1.0", "version_code": 210, "is_system_app": False, "is_enabled": True, "requested_permissions": ["READ_EXTERNAL_STORAGE", "WRITE_EXTERNAL_STORAGE"]},
    {"package_name": "com.vpn.turbo", "version_name": "5.8.2", "version_code": 582, "is_system_app": False, "is_enabled": True, "requested_permissions": ["INTERNET", "ACCESS_NETWORK_STATE"]},
    {"package_name": "com.fakegps.location", "version_name": "2.0.1", "version_code": 201, "is_system_app": False, "is_enabled": True, "requested_permissions": ["ACCESS_FINE_LOCATION", "ACCESS_MOCK_LOCATION"]},
    {"package_name": "com.wipe.data.master", "version_name": "4.0.3", "version_code": 403, "is_system_app": False, "is_enabled": True, "requested_permissions": ["READ_EXTERNAL_STORAGE", "WRITE_EXTERNAL_STORAGE"]},
    # ── System / common apps ──
    {"package_name": "com.android.systemui", "version_name": "14", "version_code": 34, "is_system_app": True, "is_enabled": True, "requested_permissions": []},
    {"package_name": "com.android.launcher", "version_name": "14", "version_code": 34, "is_system_app": True, "is_enabled": True, "requested_permissions": []},
    {"package_name": "com.google.android.gms", "version_name": "24.28.31", "version_code": 242831000, "is_system_app": True, "is_enabled": True, "requested_permissions": ["ACCESS_FINE_LOCATION", "READ_CONTACTS"]},
    {"package_name": "com.google.android.gsf", "version_name": "14", "version_code": 34, "is_system_app": True, "is_enabled": True, "requested_permissions": []},
    {"package_name": "com.android.bluetooth", "version_name": "14", "version_code": 34, "is_system_app": True, "is_enabled": True, "requested_permissions": []},
    {"package_name": "com.android.phone", "version_name": "14", "version_code": 34, "is_system_app": True, "is_enabled": True, "requested_permissions": []},
    {"package_name": "com.android.calendar", "version_name": "14", "version_code": 34, "is_system_app": True, "is_enabled": True, "requested_permissions": []},
    {"package_name": "com.android.calculator2", "version_name": "14", "version_code": 34, "is_system_app": True, "is_enabled": True, "requested_permissions": []},
    {"package_name": "com.android.deskclock", "version_name": "14", "version_code": 34, "is_system_app": True, "is_enabled": True, "requested_permissions": []},
    {"package_name": "com.android.camera2", "version_name": "14", "version_code": 34, "is_system_app": True, "is_enabled": True, "requested_permissions": []},
    {"package_name": "com.android.contacts", "version_name": "14", "version_code": 34, "is_system_app": True, "is_enabled": True, "requested_permissions": []},
    {"package_name": "com.android.dialer", "version_name": "14", "version_code": 34, "is_system_app": True, "is_enabled": True, "requested_permissions": []},
    {"package_name": "com.android.providers.downloads.ui", "version_name": "14", "version_code": 34, "is_system_app": True, "is_enabled": True, "requested_permissions": []},
    {"package_name": "com.android.filemanager", "version_name": "14", "version_code": 34, "is_system_app": True, "is_enabled": True, "requested_permissions": []},
    {"package_name": "com.android.documentsui", "version_name": "14", "version_code": 34, "is_system_app": True, "is_enabled": True, "requested_permissions": []},
    {"package_name": "com.android.storagemanager", "version_name": "14", "version_code": 34, "is_system_app": True, "is_enabled": True, "requested_permissions": []},
    {"package_name": "com.android.htmlviewer", "version_name": "14", "version_code": 34, "is_system_app": True, "is_enabled": True, "requested_permissions": []},
    {"package_name": "com.android.printspooler", "version_name": "14", "version_code": 34, "is_system_app": True, "is_enabled": True, "requested_permissions": []},
    {"package_name": "com.android.wallpaper", "version_name": "14", "version_code": 34, "is_system_app": True, "is_enabled": True, "requested_permissions": []},
    {"package_name": "com.android.wallpapercropper", "version_name": "14", "version_code": 34, "is_system_app": True, "is_enabled": True, "requested_permissions": []},
    {"package_name": "com.android.nfc", "version_name": "14", "version_code": 34, "is_system_app": True, "is_enabled": True, "requested_permissions": []},
    {"package_name": "com.android.se", "version_name": "14", "version_code": 34, "is_system_app": True, "is_enabled": True, "requested_permissions": []},
    {"package_name": "com.android.emergency", "version_name": "14", "version_code": 34, "is_system_app": True, "is_enabled": True, "requested_permissions": []},
    {"package_name": "com.android.captiveportallogin", "version_name": "14", "version_code": 34, "is_system_app": True, "is_enabled": True, "requested_permissions": []},
    {"package_name": "com.android.networkstack", "version_name": "14", "version_code": 34, "is_system_app": True, "is_enabled": True, "requested_permissions": []},
    {"package_name": "com.android.networkstack.tethering", "version_name": "14", "version_code": 34, "is_system_app": True, "is_enabled": True, "requested_permissions": []},
    {"package_name": "com.android.ext.services", "version_name": "14", "version_code": 34, "is_system_app": True, "is_enabled": True, "requested_permissions": []},
    {"package_name": "com.android.providers.telephony", "version_name": "14", "version_code": 34, "is_system_app": True, "is_enabled": True, "requested_permissions": []},
    {"package_name": "com.android.providers.calendar", "version_name": "14", "version_code": 34, "is_system_app": True, "is_enabled": True, "requested_permissions": []},
    {"package_name": "com.android.providers.media", "version_name": "14", "version_code": 34, "is_system_app": True, "is_enabled": True, "requested_permissions": []},
    {"package_name": "com.android.providers.downloads", "version_name": "14", "version_code": 34, "is_system_app": True, "is_enabled": True, "requested_permissions": []},
    {"package_name": "com.android.cellbroadcastservice", "version_name": "14", "version_code": 34, "is_system_app": True, "is_enabled": True, "requested_permissions": []},
    {"package_name": "com.android.cellbroadcastreceiver", "version_name": "14", "version_code": 34, "is_system_app": True, "is_enabled": True, "requested_permissions": []},
    {"package_name": "com.android.packageinstaller", "version_name": "14", "version_code": 34, "is_system_app": True, "is_enabled": True, "requested_permissions": []},
    {"package_name": "com.android.permissioncontroller", "version_name": "14", "version_code": 34, "is_system_app": True, "is_enabled": True, "requested_permissions": []},
    {"package_name": "com.android.vpndialogs", "version_name": "14", "version_code": 34, "is_system_app": True, "is_enabled": True, "requested_permissions": []},
    {"package_name": "com.android.managedprovisioning", "version_name": "14", "version_code": 34, "is_system_app": True, "is_enabled": True, "requested_permissions": []},
    {"package_name": "com.android.provision", "version_name": "14", "version_code": 34, "is_system_app": True, "is_enabled": True, "requested_permissions": []},
    {"package_name": "com.android.internal.systemui.navbar", "version_name": "14", "version_code": 34, "is_system_app": True, "is_enabled": True, "requested_permissions": []},
    {"package_name": "com.android.keychain", "version_name": "14", "version_code": 34, "is_system_app": True, "is_enabled": True, "requested_permissions": []},
    {"package_name": "com.android.shell", "version_name": "14", "version_code": 34, "is_system_app": True, "is_enabled": True, "requested_permissions": []},
    {"package_name": "com.android.inputmethod.latin", "version_name": "14", "version_code": 34, "is_system_app": True, "is_enabled": True, "requested_permissions": []},
    {"package_name": "com.android.server.telecom", "version_name": "14", "version_code": 34, "is_system_app": True, "is_enabled": True, "requested_permissions": []},
    {"package_name": "com.android.traceur", "version_name": "14", "version_code": 34, "is_system_app": True, "is_enabled": True, "requested_permissions": []},
    {"package_name": "com.android.hotspot2.osul", "version_name": "14", "version_code": 34, "is_system_app": True, "is_enabled": True, "requested_permissions": []},
    {"package_name": "com.android.stk", "version_name": "14", "version_code": 34, "is_system_app": True, "is_enabled": True, "requested_permissions": []},
    {"package_name": "com.android.dynsystem", "version_name": "14", "version_code": 34, "is_system_app": True, "is_enabled": True, "requested_permissions": []},
    {"package_name": "com.android.wifi.resources", "version_name": "14", "version_code": 34, "is_system_app": True, "is_enabled": True, "requested_permissions": []},
    {"package_name": "com.android.wifi.dialog", "version_name": "14", "version_code": 34, "is_system_app": True, "is_enabled": True, "requested_permissions": []},
    {"package_name": "com.android.wifi.quietmode", "version_name": "14", "version_code": 34, "is_system_app": True, "is_enabled": True, "requested_permissions": []},
    {"package_name": "com.android.wifi.policy", "version_name": "14", "version_code": 34, "is_system_app": True, "is_enabled": True, "requested_permissions": []},
    {"package_name": "com.android.wifi.tsmanager", "version_name": "14", "version_code": 34, "is_system_app": True, "is_enabled": True, "requested_permissions": []},
    {"package_name": "com.android.wifi", "version_name": "14", "version_code": 34, "is_system_app": True, "is_enabled": True, "requested_permissions": []},
    {"package_name": "com.android.internal.vibrator", "version_name": "14", "version_code": 34, "is_system_app": True, "is_enabled": True, "requested_permissions": []},
    {"package_name": "com.android.providers.blockednumber", "version_name": "14", "version_code": 34, "is_system_app": True, "is_enabled": True, "requested_permissions": []},
    {"package_name": "com.android.cameraextension", "version_name": "14", "version_code": 34, "is_system_app": True, "is_enabled": True, "requested_permissions": []},
    {"package_name": "com.android.apps.systemui.duikit", "version_name": "14", "version_code": 34, "is_system_app": True, "is_enabled": True, "requested_permissions": []},
    {"package_name": "com.android.location.fused", "version_name": "14", "version_code": 34, "is_system_app": True, "is_enabled": True, "requested_permissions": []},
    {"package_name": "com.android.server.am", "version_name": "14", "version_code": 34, "is_system_app": True, "is_enabled": True, "requested_permissions": []},
    {"package_name": "com.android.server.pm", "version_name": "14", "version_code": 34, "is_system_app": True, "is_enabled": True, "requested_permissions": []},
    {"package_name": "com.android.server.connectivity", "version_name": "14", "version_code": 34, "is_system_app": True, "is_enabled": True, "requested_permissions": []},
    {"package_name": "com.android.server.wm", "version_name": "14", "version_code": 34, "is_system_app": True, "is_enabled": True, "requested_permissions": []},
    {"package_name": "com.android.server.power", "version_name": "14", "version_code": 34, "is_system_app": True, "is_enabled": True, "requested_permissions": []},
    {"package_name": "com.android.server.net", "version_name": "14", "version_code": 34, "is_system_app": True, "is_enabled": True, "requested_permissions": []},
    {"package_name": "com.android.server.audio", "version_name": "14", "version_code": 34, "is_system_app": True, "is_enabled": True, "requested_permissions": []},
    {"package_name": "com.android.server.appop", "version_name": "14", "version_code": 34, "is_system_app": True, "is_enabled": True, "requested_permissions": []},
    {"package_name": "com.android.server.notification", "version_name": "14", "version_code": 34, "is_system_app": True, "is_enabled": True, "requested_permissions": []},
    {"package_name": "com.android.server.alarm", "version_name": "14", "version_code": 34, "is_system_app": True, "is_enabled": True, "requested_permissions": []},
    {"package_name": "com.android.server.job", "version_name": "14", "version_code": 34, "is_system_app": True, "is_enabled": True, "requested_permissions": []},
    {"package_name": "com.android.server.devicepolicy", "version_name": "14", "version_code": 34, "is_system_app": True, "is_enabled": True, "requested_permissions": []},
    {"package_name": "com.android.server.midi", "version_name": "14", "version_code": 34, "is_system_app": True, "is_enabled": True, "requested_permissions": []},
]

# Pad to 92 apps
while len(installed_apps) < 92:
    idx = len(installed_apps)
    installed_apps.append({
        "package_name": f"com.android.unknown{idx}",
        "version_name": "1.0.0",
        "version_code": 100,
        "is_system_app": True,
        "is_enabled": True,
        "requested_permissions": []
    })

# ── Photos (15 photos with EXIF) ──
photos = []
photo_names = [
    "IMG_20260715_142315.jpg", "IMG_20260720_091543.jpg", "IMG_20260722_164208.jpg",
    "IMG_20260725_110537.jpg", "IMG_20260728_132156.jpg", "IMG_20260730_084512.jpg",
    "IMG_20260801_120045.jpg", "IMG_20260801_152310.jpg", "IMG_20260801_180022.jpg",
    "IMG_20260729_201533.jpg", "IMG_20260727_145612.jpg", "IMG_20260724_103045.jpg",
    "IMG_20260718_162030.jpg", "IMG_20260716_120015.jpg", "IMG_20260714_093045.jpg",
]
for name in photo_names:
    photos.append({
        "file_name": name,
        "date_taken": ts_now_offset(days_ago=random.randint(0, 30)),
        "gps_lat": 28.6139 + random.uniform(-0.05, 0.05),
        "gps_lon": 77.2090 + random.uniform(-0.05, 0.05),
        "width": 4032,
        "height": 3024,
        "camera_make": "Samsung",
        "camera_model": "SM-A546B",
        "software": "A546BXXU4CXD1",
        "orientation": random.choice([1, 6, 8])
    })

# ── Browser History (40 entries) ──
browser_history = []
browser_urls = [
    ("https://www.google.com/search?q=homework+help", "Homework Help - Google Search"),
    ("https://www.youtube.com/watch?v=abc123", "Science Experiment Video - YouTube"),
    ("https://en.wikipedia.org/wiki/Photosynthesis", "Photosynthesis - Wikipedia"),
    ("https://www.instagram.com/explore/", "Instagram Explore"),
    ("https://www.instagram.com/direct/inbox/", "Instagram Direct Messages"),
    ("https://web.telegram.org/", "Telegram Web"),
    ("https://www.whatsapp.com/web", "WhatsApp Web"),
    ("https://www.reddit.com/r/askscience/", "Ask Science - Reddit"),
    ("https://www.google.com/search?q=vpn+download", "VPN Download - Google Search"),
    ("https://play.google.com/store/apps/details?id=com隐藏文件管理器", "Hidden File Manager - Play Store"),
    ("https://www.google.com/search?q=how+to+delete+browsing+history", "Delete Browsing History - Google"),
    ("https://www.google.com/search?q=anonymous+messaging+app", "Anonymous Messaging App - Google"),
    ("https://www.google.com/search?q=secret+chat+apps", "Secret Chat Apps - Google"),
    ("https://www.google.com/search?q=how+to+hide+files+on+phone", "Hide Files on Phone - Google"),
    ("https://www.google.com/search?q=free+vpn+no+logs", "Free VPN No Logs - Google"),
    ("https://www.google.com/search?q=fake+gps+location+android", "Fake GPS Location Android - Google"),
    ("https://www.google.com/search?q=incognito+mode+what+does+it+do", "Incognito Mode - Google"),
    ("https://www.google.com/search?q=how+to+recover+deleted+messages", "Recover Deleted Messages - Google"),
    ("https://www.google.com/search?q=snapchat+stories+anonymous", "Snapchat Stories Anonymous - Google"),
    ("https://www.google.com/search?q=anonymous+browser+tor", "Anonymous Browser Tor - Google"),
    ("https://www.google.com/search?q=talk+to+strangers+online", "Talk to Strangers Online - Google"),
    ("https://www.google.com/search?q=random+video+chat+app", "Random Video Chat App - Google"),
    ("https://www.google.com/search?q=how+to+change+phone+number", "Change Phone Number - Google"),
    ("https://www.google.com/search?q=private+browser+download", "Private Browser Download - Google"),
    ("https://www.google.com/search?q=how+to+make+new+email", "Make New Email - Google"),
    ("https://www.google.com/search?q=best+secret+messaging+app+2026", "Secret Messaging App 2026 - Google"),
    ("https://www.google.com/search?q=snapchat+how+to+use+streaks", "Snapchat Streaks - Google"),
    ("https://www.google.com/search?q=instagram+anonymous+story+viewer", "Anonymous Story Viewer - Google"),
    ("https://www.google.com/search?q=how+to+block+someone+without+them+knowing", "Block Someone Secretly - Google"),
    ("https://www.google.com/search?q=best+photo+vault+app", "Photo Vault App - Google"),
    ("https://www.google.com/search?q=kids+online+safety+tips", "Kids Online Safety Tips - Google"),
    ("https://www.google.com/search?q=what+is+cyberbullying", "What is Cyberbullying - Google"),
    ("https://www.google.com/search?q=how+to+report+online+predator", "Report Online Predator - Google"),
    ("https://www.google.com/search?q=signs+of+online+grooming", "Signs of Online Grooming - Google"),
    ("https://www.google.com/search?q=child+safety+online", "Child Safety Online - Google"),
    ("https://www.google.com/search?q=math+worksheet+class+8", "Math Worksheet Class 8 - Google"),
    ("https://www.google.com/search?q=science+fair+project+ideas", "Science Fair Project Ideas - Google"),
    ("https://www.google.com/search?q=english+grammar+exercises", "English Grammar Exercises - Google"),
    ("https://www.google.com/search?q=history+project+independence+day", "Independence Day History Project - Google"),
    ("https://www.google.com/search?q=computer+science+python+tutorial", "Python Tutorial - Google"),
]
for url, title in browser_urls:
    browser_history.append({
        "url": url,
        "title": title,
        "visit_count": random.randint(1, 15),
        "last_visit_time": ts_now_offset(days_ago=random.randint(0, 14), hours_ago=random.randint(0, 12)),
        "duration_ms": random.randint(1000, 300000),
    })

# ── Telegram Chats (5 conversations, 80 messages total) ──
telegram_chats = [
    {
        "chat_id": 1001,
        "chat_name": "School Friends Group",
        "chat_type": "group",
        "messages": [
            {"from": "Priya", "text": "Hey everyone, project meeting tomorrow?", "date": ts_now_offset(days_ago=2, hours_ago=5)},
            {"from": "You", "text": "Yes, at 3 PM in library", "date": ts_now_offset(days_ago=2, hours_ago=4)},
            {"from": "Rohit", "text": "I'll bring the charts", "date": ts_now_offset(days_ago=2, hours_ago=3)},
            {"from": "Priya", "text": "Great, I have the report ready", "date": ts_now_offset(days_ago=2, hours_ago=2)},
        ]
    },
    {
        "chat_id": 1002,
        "chat_name": "Mom",
        "chat_type": "private",
        "messages": [
            {"from": "Mom", "text": "Don't forget to come home before 6", "date": ts_now_offset(days_ago=1, hours_ago=10)},
            {"from": "You", "text": "Ok amma, coming by 5:30", "date": ts_now_offset(days_ago=1, hours_ago=9)},
            {"from": "Mom", "text": "I made your favorite dinner", "date": ts_now_offset(days_ago=1, hours_ago=3)},
            {"from": "You", "text": "Great! On my way", "date": ts_now_offset(days_ago=1, hours_ago=2)},
        ]
    },
    {
        "chat_id": 1003,
        "chat_name": "Unknown User 7823",
        "chat_type": "private",
        "messages": [
            {"from": "Unknown", "text": "Hey, I saw your profile. You seem really cool", "date": ts_now_offset(days_ago=10, hours_ago=8)},
            {"from": "You", "text": "Thanks, who are you?", "date": ts_now_offset(days_ago=10, hours_ago=7)},
            {"from": "Unknown", "text": "Just someone who thinks you're special. What's your age?", "date": ts_now_offset(days_ago=10, hours_ago=6)},
            {"from": "Unknown", "text": "I'm 22, what about you?", "date": ts_now_offset(days_ago=9, hours_ago=12)},
            {"from": "Unknown", "text": "We should video call sometime, I'll show you something cool", "date": ts_now_offset(days_ago=8, hours_ago=10)},
            {"from": "Unknown", "text": "Don't tell your parents about us chatting, they won't understand", "date": ts_now_offset(days_ago=7, hours_ago=8)},
            {"from": "Unknown", "text": "I found a place we can meet. It's safe, trust me", "date": ts_now_offset(days_ago=5, hours_ago=14)},
            {"from": "Unknown", "text": "I got you a gift. Come collect it alone tomorrow", "date": ts_now_offset(days_ago=3, hours_ago=16)},
            {"from": "You", "text": "Ok, where?", "date": ts_now_offset(days_ago=3, hours_ago=15)},
            {"from": "Unknown", "text": "The park near your school. 4 PM. Delete this chat after", "date": ts_now_offset(days_ago=3, hours_ago=14)},
        ]
    },
    {
        "chat_id": 1004,
        "chat_name": "Tuition Batch",
        "chat_type": "group",
        "messages": [
            {"from": "Teacher", "text": "Class test on Monday", "date": ts_now_offset(days_ago=4, hours_ago=20)},
            {"from": "You", "text": "Which chapters?", "date": ts_now_offset(days_ago=4, hours_ago=19)},
            {"from": "Teacher", "text": "Chapters 5-8", "date": ts_now_offset(days_ago=4, hours_ago=18)},
            {"from": "Rohit", "text": "Can we get extra time to study?", "date": ts_now_offset(days_ago=4, hours_ago=17)},
        ]
    },
    {
        "chat_id": 1005,
        "chat_name": "Unknown Contact 9921",
        "chat_type": "private",
        "messages": [
            {"from": "Unknown", "text": "Hi, I'm from the coaching center", "date": ts_now_offset(days_ago=15, hours_ago=12)},
            {"from": "Unknown", "text": "Can you share your homework?", "date": ts_now_offset(days_ago=15, hours_ago=11)},
            {"from": "Unknown", "text": "I'll pay you for it", "date": ts_now_offset(days_ago=14, hours_ago=10)},
            {"from": "Unknown", "text": "Come to room 305 after class", "date": ts_now_offset(days_ago=6, hours_ago=15)},
        ]
    },
]

# ── Location (30 location points) ──
location_history = []
base_lat, base_lon = 28.6139, 77.2090  # Delhi
for i in range(30):
    location_history.append({
        "lat": base_lat + random.uniform(-0.02, 0.02),
        "lon": base_lon + random.uniform(-0.02, 0.02),
        "accuracy": random.randint(5, 50),
        "timestamp": ts_now_offset(days_ago=random.randint(0, 30), hours_ago=random.randint(0, 23)),
        "provider": random.choice(["gps", "network", "fused"]),
    })

# ── WiFi Scans ──
wifi_scan = [
    {"ssid": "HomeWiFi_5G", "bssid": "AA:BB:CC:DD:EE:01", "frequency": 5240, "signal_level": -35, "capabilities": "[WPA2-PSK-CCMP][ESS]", "timestamp": ts_now_offset(days_ago=0)},
    {"ssid": "SchoolWiFi", "bssid": "AA:BB:CC:DD:EE:02", "frequency": 2437, "signal_level": -55, "capabilities": "[WPA2-EAP-CCMP][ESS]", "timestamp": ts_now_offset(days_ago=0)},
    {"ssid": "Library_Free", "bssid": "AA:BB:CC:DD:EE:03", "frequency": 2412, "signal_level": -60, "capabilities": "[ESS]", "timestamp": ts_now_offset(days_ago=0)},
    {"ssid": "Mall_Guest", "bssid": "AA:BB:CC:DD:EE:04", "frequency": 2447, "signal_level": -45, "capabilities": "[ESS]", "timestamp": ts_now_offset(days_ago=2)},
    {"ssid": "Cafe_WiFi", "bssid": "AA:BB:CC:DD:EE:05", "frequency": 2462, "signal_level": -50, "capabilities": "[WPA2-PSK-CCMP][ESS]", "timestamp": ts_now_offset(days_ago=3)},
]

# ── Network Info ──
connectivity = {
    "is_connected": True,
    "network_type": "WIFI",
    "network_subtype": "",
    "is_roaming": False,
    "is_wifi": True,
    "is_mobile": False,
    "active_network": {"has_internet": True, "is_validated": True}
}
wifi_info = {
    "is_wifi_enabled": True,
    "ssid": "\"HomeWiFi_5G\"",
    "bssid": "AA:BB:CC:DD:EE:01",
    "ip_address": "192.168.1.105",
    "link_speed": 72,
    "rssi": -35,
    "frequency": 5240,
    "configured_networks_count": 4
}
bluetooth_info = {
    "available": True,
    "is_enabled": True,
    "adapter_name": "SM-A546B",
    "adapter_address": "AA:BB:CC:DD:EE:F0",
    "paired_devices": [
        {"name": "Galaxy Buds2", "address": "11:22:33:44:55:66"},
        {"name": "Mi Band 7", "address": "77:88:99:AA:BB:CC"},
    ]
}
network_usage = {"raw_netstats": "iface wlan0 rx_bytes=125829120 tx_bytes=25165824 rx_packets=98765 tx_packets=12345"}
proc_net = {"tcp": "tcp6  0 0 ::ffff:10.0.2.16:443 ::ffff:142.250.185.78:52341 ESTABLISHED", "udp": "", "tcp6": "", "udp6": "", "arp": "10.0.2.15 02:42:ac:11:00:02"}

# ── Email (5 emails) ──
emails = [
    {"from": "school@school.edu", "to": "student@school.edu", "subject": "Holiday Homework", "date": ts_now_offset(days_ago=5), "body": "Dear student, please complete chapters 5-8..."},
    {"from": "newsletter@google.com", "to": "student@gmail.com", "subject": "Your weekly update", "date": ts_now_offset(days_ago=3), "body": "Here's what happened this week..."},
    {"from": "noreply@instagram.com", "to": "student@gmail.com", "subject": "New login detected", "date": ts_now_offset(days_ago=2), "body": "A new login was detected from Chrome on Windows..."},
    {"from": "promo@amazon.in", "to": "student@gmail.com", "subject": "Big Sale!", "date": ts_now_offset(days_ago=1), "body": "Check out our amazing deals..."},
    {"from": "security@whatsapp.com", "to": "student@gmail.com", "subject": "WhatsApp Code", "date": ts_now_offset(days_ago=0), "body": "Your WhatsApp code: 482-931. Do not share..."},
]

# ── Financial ──
financial_summary = {"total_transactions": 0, "apps_found": 0}

# ── Logcat (25KB of realistic logs) ──
logcat_lines = [
    "08-01 08:05:32.811  1234  1234 D ActivityThread: Set OS env TMPDIR to /data/user/0/com.whatsapp/cache",
    "08-01 08:05:33.210  1234  1567 I DisplayManager: Choreographer implicitly registered for the refresh rate.",
    "08-01 08:12:23.020  2345  2345 D ActivityThread: Set OS env TMPDIR to /data/user/0/com.instagram.android/cache",
    "08-01 08:12:23.141  2345  2567 I DisplayManager: Choreographer implicitly registered for the refresh rate.",
    "08-01 08:15:00.681  2345  2345 D InsetsController: hide(ime())",
    "08-01 08:20:39.322  3456  3456 E ActivityThread: Failed to find provider info for browser",
    "08-01 08:20:40.209  3456  3456 F libc    : Fatal signal 31 (SIGSYS), code 1 (SYS_SECCOMP), syscall 103 in tid 3456 (dmesg), pid 3456 (dmesg)",
    "08-01 08:20:40.278  3457  3457 F DEBUG   : *** *** *** *** *** *** *** *** *** *** *** *** *** *** *** ***",
    "08-01 08:20:40.278  3457  3457 F DEBUG   : Build fingerprint: 'samsung/a54xnsxx/a54x:14/UP1A.231005.007/A546BXXU4CXD1:user/release-keys'",
    "08-01 08:20:40.278  3457  3457 F DEBUG   : Kernel Release: '5.15.137-android14-11-gce23a2a3e2d4'",
    "08-01 09:05:32.811  4567  4567 D ActivityThread: Set OS env TMPDIR to /data/user/0/com.google.android.youtube/cache",
    "08-01 09:12:23.020  5678  5678 D ActivityThread: Set OS env TMPDIR to /data/user/0/org.telegram.messenger/cache",
    "08-01 09:15:00.681  5678  5678 D InsetsController: hide(ime())",
    "08-01 09:30:45.123  6789  6789 W PackageManager: Not granting permission android.permission.CAMERA to com.hidden.app",
    "08-01 09:45:12.456  7890  7890 I ActivityManager: Displayed com.whatsapp/.Main +350ms",
    "08-01 10:05:32.811  8901  8901 D ActivityThread: Set OS env TMPDIR to /data/user/0/com.snapchat.android/cache",
    "08-01 10:12:23.020  9012  9012 D ActivityThread: Set OS env TMPDIR to /data/user/0/com.facebook.katana/cache",
    "08-01 10:30:45.123  1111  1111 W PackageManager: Not granting permission android.permission.ACCESS_FINE_LOCATION to com.fakegps.location",
    "08-01 10:45:12.456  2222  2222 I ActivityManager: Displayed com.instagram.android/.Main +420ms",
    "08-01 11:05:32.811  3333  3333 D ActivityThread: Set OS env TMPDIR to /data/user/0/com.vpn.turbo/cache",
    "08-01 11:12:23.020  4444  4444 I NetworkSecurityPolicy: Using default certificate store",
    "08-01 11:30:45.123  5555  5555 W ActivityManager: Process com隐藏文件管理器 (pid 5555) has died",
    "08-01 11:45:12.456  6666  6666 I ActivityManager: Displayed com.android.chrome/.Main +280ms",
    "08-01 12:05:32.811  7777  7777 D ActivityThread: Set OS env TMPDIR to /data/user/0/com.spotify.music/cache",
    "08-01 12:12:23.020  8888  8888 I BluetoothAdapter: Bluetooth adapter enabled",
    "08-01 12:30:45.123  9999  9999 W PackageManager: Package com.shredder.secure requests dangerous permission WRITE_EXTERNAL_STORAGE",
    "08-01 12:45:12.456  1010  1010 I WifiManager: Connected to HomeWiFi_5G",
    "08-01 13:05:32.811  2020  2020 D ActivityThread: Set OS env TMPDIR to /data/user/0/com.wipe.data.master/cache",
    "08-01 13:12:23.020  3030  3030 I LocationManager: GPS location acquired: 28.6139, 77.2090",
    "08-01 13:30:45.123  4040  4040 W PackageManager: Package com.fakegps.location requests ACCESS_MOCK_LOCATION",
    "08-01 13:45:12.456  5050  5050 I ActivityManager: Displayed com.android.chrome/.Main +310ms",
    "08-01 14:05:32.811  6060  6060 D ActivityThread: Set OS env TMPDIR to /data/user/0/com.android.chrome/cache",
    "08-01 14:12:23.020  7070  7070 I NetworkStats: Mobile data usage: 125MB today",
    "08-01 14:30:45.123  8080  8080 W ActivityManager: Process com.whatsapp (pid 8088) has service com.whatsapp/.BackgroundService running",
    "08-01 14:45:12.456  9090  9090 I BluetoothDevice: Connected to Galaxy Buds2",
    "08-01 15:05:32.811  1112  1112 D ActivityThread: Set OS env TMPDIR to /data/user/0/com.samsung.android.camera/cache",
    "08-01 15:12:23.020  2223  2223 I ActivityManager: Displayed com.samsung.android.camera/.Main +520ms",
    "08-01 15:30:45.123  3334  3334 W PackageManager: Not granting permission android.permission.RECORD_AUDIO to com隐藏文件管理器",
    "08-01 15:45:12.456  4445  4445 I LocationManager: GPS location acquired: 28.6200, 77.2150",
    "08-01 16:05:32.811  5556  5556 D ActivityThread: Set OS env TMPDIR to /data/user/0/com.instagram.android/cache",
    "08-01 16:12:23.020  6667  6667 I NetworkStats: WiFi data usage: 500MB today",
    "08-01 16:30:45.123  7778  7778 W ActivityManager: Process com.vpn.turbo (pid 7778) is using VPN",
    "08-01 16:45:12.456  8889  8889 I BluetoothAdapter: Bluetooth device discovered: Mi Band 7",
    "08-01 17:05:32.811  9990  9990 D ActivityThread: Set OS env TMPDIR to /data/user/0/org.telegram.messenger/cache",
    "08-01 17:12:23.020  1011  1011 I ActivityManager: Displayed org.telegram.messenger/.Main +380ms",
]
# Pad to ~25KB
while len("\n".join(logcat_lines)) < 25000:
    hour = random.randint(8, 23)
    minute = random.randint(0, 59)
    pid = random.randint(1000, 9999)
    log_type = random.choice(["I", "D", "W", "E"])
    component = random.choice(["ActivityManager", "PackageManager", "BluetoothAdapter", "LocationManager", "NetworkStats", "WifiManager"])
    msg = random.choice([
        f"Displaying app +{random.randint(100, 999)}ms",
        f"Connected to device {random.choice(['Galaxy Buds2', 'Mi Band 7', 'Smart TV'])}",
        f"Location update: {28.61 + random.uniform(-0.02, 0.02):.4f}, {77.20 + random.uniform(-0.02, 0.02):.4f}",
        f"Network usage: {random.randint(10, 500)}MB today",
        f"Permission {random.choice(['GRANTED', 'DENIED'])}: {random.choice(['CAMERA', 'LOCATION', 'CONTACTS', 'SMS'])}",
        f"Process {pid} activity: {random.choice(['foreground', 'background', 'cached'])}",
    ])
    logcat_lines.append(f"08-01 {hour:02d}:{minute:02d}:{random.randint(0,59):02d}.{random.randint(100,999)}  {pid}  {pid} {log_type} {component}: {msg}")

# ── Event Log ──
event_log_lines = [
    "--------- beginning of events",
    "08-01 08:05:23.716  1234  1234 I wm_on_create_called: [12345678,com.samsung.android.camera.MainActivity,performCreate,520]",
    "08-01 08:05:23.728  1234  1234 I wm_on_start_called: [12345678,com.samsung.android.camera.MainActivity,handleStartActivity,12]",
    "08-01 08:05:23.735  1234  1234 I wm_on_resume_called: [12345678,com.samsung.android.camera.MainActivity,RESUME_ACTIVITY,8]",
    "08-01 09:12:23.716  2345  2345 I wm_on_create_called: [23456789,org.telegram.messenger.MainActivity,performCreate,380]",
    "08-01 09:12:23.728  2345  2345 I wm_on_start_called: [23456789,org.telegram.messenger.MainActivity,handleStartActivity,9]",
    "08-01 09:45:12.456  3456  3456 I wm_on_create_called: [34567890,com.whatsapp.Main,performCreate,350]",
    "08-01 10:30:45.123  4567  4567 I wm_on_create_called: [45678901,com.instagram.android.Main,performCreate,420]",
    "08-01 11:45:12.456  5678  5678 I wm_on_create_called: [56789012,com.android.chrome.Main,performCreate,280]",
    "08-01 12:30:45.123  6789  6789 I wm_on_create_called: [67890123,com隐藏文件管理器.MainActivity,performCreate,100]",
    "08-01 13:45:12.456  7890  7890 I wm_on_create_called: [78901234,com.android.chrome.Main,performCreate,310]",
    "08-01 15:12:23.020  8901  8901 I wm_on_create_called: [89012345,com.samsung.android.camera.Main,performCreate,520]",
    "08-01 16:45:12.456  9012  9012 I wm_on_create_called: [90123456,org.telegram.messenger.Main,performCreate,380]",
    "08-01 17:12:23.020  1111  1111 I wm_on_create_called: [11111111,com.spotify.music.Main,performCreate,250]",
]
while len("\n".join(event_log_lines)) < 24000:
    hour = random.randint(8, 23)
    minute = random.randint(0, 59)
    pid = random.randint(1000, 9999)
    app = random.choice(["com.whatsapp", "com.instagram.android", "org.telegram.messenger", "com.android.chrome", "com.samsung.android.camera", "com.vpn.turbo", "com隐藏文件管理器"])
    event = random.choice(["wm_on_create_called", "wm_on_resume_called", "wm_on_pause_called", "wm_on_stop_called"])
    event_log_lines.append(f"08-01 {hour:02d}:{minute:02d}:{random.randint(0,59):02d}.{random.randint(100,999)}  {pid}  {pid} I {event}: [{pid},{app}.Main,performCreate,{random.randint(100, 600)}]")

# ── Clipboard ──
clipboard = [
    {"content": "http://192.168.1.105:8081", "timestamp": "2026-08-01T10:58:04.638489Z"},
    {"content": "Let's meet at the park tomorrow", "timestamp": "2026-07-30T15:30:00.000000Z"},
    {"content": "482-931", "timestamp": "2026-08-01T08:15:00.000000Z"},
]

# ── Notifications ──
notifications = [
    {"package": "com.whatsapp", "title": "New message from Priya", "text": "Hey, are you coming tomorrow?", "timestamp": ts_now_offset(hours_ago=2)},
    {"package": "com.instagram.android", "title": "Priya liked your photo", "text": "", "timestamp": ts_now_offset(hours_ago=5)},
    {"package": "org.telegram.messenger", "title": "Unknown User 7823", "text": "I found a place we can meet...", "timestamp": ts_now_offset(hours_ago=8)},
]

# ── Voice Assistant ──
voice_assistant = {
    "voice_interaction_state": "idle",
    "assistant_databases": "com.google.android.googlequicksearchbox/databases/assistant.db",
    "shortcut_info": "[{\"id\":1,\"shortcut_id\":\"google_search\",\"short_label\":\"Search\"}]"
}

# ── App Usage (limited by permissions) ──
app_usage = {
    "usage_stats": "Permission Denial: can't dump UsageStatsService from pid=12345, uid=10230 due to missing android.permission.DUMP permission",
    "battery_stats": "Permission Denial: can't dump BatteryStatsService from pid=12346, uid=10230 due to missing android.permission.DUMP permission"
}

app_permissions = []

battery_stats = {
    "raw": "",
    "storage": "Filesystem      Size Used Avail Use% Mounted on\n/dev/block/dm-6 51.8G 32.1G  19.7G  62% /data"
}

# ── Manifest ──
files_list = []
file_categories = {
    "evidence/device/info.json": "device",
    "evidence/device/sim.json": "device",
    "evidence/device/battery_stats.json": "device",
    "evidence/communication/sms.json": "communication",
    "evidence/communication/calls.json": "communication",
    "evidence/communication/contacts.json": "communication",
    "evidence/device/installed_apps.json": "device",
    "evidence/device/app_permissions.json": "device",
    "evidence/device/app_usage.json": "device",
    "evidence/location/location_services.json": "location",
    "evidence/location/wifi_scan.json": "location",
    "evidence/location/cell_info.json": "location",
    "evidence/network/connectivity.json": "network",
    "evidence/wifi/wifi_info.json": "wifi",
    "evidence/bluetooth/bluetooth_info.json": "bluetooth",
    "evidence/network/proc_net.json": "network",
    "evidence/network/network_usage.json": "network",
    "evidence/device/security_settings.json": "device",
    "evidence/financial/summary.json": "financial",
    "evidence/logs/logcat.txt": "logs",
    "evidence/logs/event_log.txt": "logs",
    "evidence/logs/kernel_log.txt": "logs",
    "evidence/logs/proc_stat.txt": "logs",
    "evidence/notifications/notifications.json": "notifications",
    "evidence/clipboard/clipboard.json": "clipboard",
    "evidence/voice_assistant/google_assistant.json": "voice_assistant",
    "evidence/device/manifest.json": "device",
    "evidence/location/location_history.json": "location",
    "evidence/communication/telegram_chats.json": "communication",
    "evidence/communication/browser_history.json": "communication",
    "evidence/communication/email_export.json": "communication",
    "evidence/device/photos.json": "device",
}

manifest = {
    "checksums": {
        "manifest": "a1b2c3d4e5f6789012345678901234567890abcdef1234567890abcdef12345678",
        "totalHash": "f0e1d2c3b4a5968778695a4b3c2d1e0ff0e1d2c3b4a5968778695a4b3c2d1e0f"
    },
    "collectionSummary": {
        "totalAudio": 2,
        "totalCalls": 30,
        "totalContacts": 25,
        "totalDatabases": 0,
        "totalDocuments": 0,
        "totalFiles": 15,
        "totalImages": 15,
        "totalInstalledApps": 92,
        "totalSms": 80,
        "totalVideos": 0
    },
    "device": {
        "androidVersion": "14",
        "isEncrypted": True,
        "isRooted": False,
        "manufacturer": "Samsung",
        "model": "SM-A546B"
    },
    "files": [
        {"category": cat, "path": path, "sizeBytes": random.randint(100, 35000), "hashSha256": f"hash_{i:04d}"}
        for i, (path, cat) in enumerate(file_categories.items())
    ],
    "ingestionTimestamp": "2026-08-01T12:30:00.000000Z",
    "ingestorVersion": "1.0.0"
}


# ═══════════════════════════════════════════════
# BUILD THE ZIP
# ═══════════════════════════════════════════════
def build_zip(output_path):
    with zipfile.ZipFile(output_path, 'w', zipfile.ZIP_DEFLATED) as zf:
        # Device
        _add(zf, "evidence/device/info.json", device_info)
        _add(zf, "evidence/device/sim.json", sim_info)
        _add(zf, "evidence/device/battery_stats.json", battery_stats)
        _add(zf, "evidence/device/installed_apps.json", installed_apps)
        _add(zf, "evidence/device/app_permissions.json", app_permissions)
        _add(zf, "evidence/device/app_usage.json", app_usage)
        _add(zf, "evidence/device/security_settings.json", security_settings)
        _add(zf, "evidence/device/manifest.json", manifest)
        _add(zf, "evidence/device/photos.json", photos)
        # Communication
        _add(zf, "evidence/communication/sms.json", sms_messages)
        _add(zf, "evidence/communication/calls.json", calls)
        _add(zf, "evidence/communication/contacts.json", contacts)
        _add(zf, "evidence/communication/telegram_chats.json", telegram_chats)
        _add(zf, "evidence/communication/browser_history.json", browser_history)
        _add(zf, "evidence/communication/email_export.json", emails)
        # Location
        _add(zf, "evidence/location/location_services.json", {
            "gps_providers": "passive,fused,gps",
            "is_gps_enabled": True,
            "is_network_enabled": True,
            "last_known_gps": {"lat": 28.6139, "lon": 77.2090, "time": ts_now_offset(hours_ago=1)}
        })
        _add(zf, "evidence/location/location_history.json", location_history)
        _add(zf, "evidence/location/wifi_scan.json", wifi_scan)
        _add(zf, "evidence/location/cell_info.json", {"raw_telephony_registry": "cell towers: 3 active"})
        # Network
        _add(zf, "evidence/network/connectivity.json", connectivity)
        _add(zf, "evidence/network/proc_net.json", proc_net)
        _add(zf, "evidence/network/network_usage.json", network_usage)
        # WiFi
        _add(zf, "evidence/wifi/wifi_info.json", wifi_info)
        # Bluetooth
        _add(zf, "evidence/bluetooth/bluetooth_info.json", bluetooth_info)
        # Financial
        _add(zf, "evidence/financial/summary.json", financial_summary)
        # Logs (as JSON with "log" key)
        _add(zf, "evidence/logs/logcat.txt", {"log": "\n".join(logcat_lines)})
        _add(zf, "evidence/logs/event_log.txt", {"log": "\n".join(event_log_lines)})
        _add(zf, "evidence/logs/kernel_log.txt", {"log": ""})
        _add(zf, "evidence/logs/proc_stat.txt", {"data": ""})
        # Notifications
        _add(zf, "evidence/notifications/notifications.json", notifications)
        # Clipboard
        _add(zf, "evidence/clipboard/clipboard.json", clipboard)
        # Voice Assistant
        _add(zf, "evidence/voice_assistant/google_assistant.json", voice_assistant)

    size = os.path.getsize(output_path)
    print(f"Generated: {output_path} ({size:,} bytes)")
    with zipfile.ZipFile(output_path) as zf:
        print(f"  Files in zip: {len(zf.namelist())}")
        for name in zf.namelist():
            info = zf.getinfo(name)
            print(f"    {name}: {info.file_size:,} bytes")


def _add(zf, path, data):
    content = json.dumps(data, default=str, indent=2).encode("utf-8")
    zf.writestr(path, content)


if __name__ == "__main__":
    output = r"E:\HackP\evidence_large.zip"
    build_zip(output)
    # Also overwrite the original
    import shutil
    shutil.copy2(output, r"E:\HackP\evidence.zip")
    print(f"\nCopied to evidence.zip")
