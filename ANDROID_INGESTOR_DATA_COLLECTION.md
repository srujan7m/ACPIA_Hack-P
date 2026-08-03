# Android Ingestor — Complete Data Collection Manifest

> **Purpose:** This document is the complete specification for the Android Ingestor team. Build the ingestor to extract ALL data listed here. The output (evidence.zip + manifest.json) is consumed by the AI Agent Platform (45 agents) for analysis.
>
> **Two Rules:**
> 1. **Collect everything listed** — if a file/database exists on the device, extract it
> 2. **Never modify originals** — calculate SHA-256 before any processing, write copies only

---

## Team Checklist — Track Your Progress

```text
BUILD PHASE:
□ ADB connection and device detection
□ Root detection and fallback logic
□ File system pull (adb pull /sdcard/)
□ Database extraction (/data/data/ with root or content providers)
□ Property extraction (build.prop, settings, dumpsys)
□ EXIF extraction (ExifTool integration)
□ Hash calculation (SHA-256 for every file)
□ Manifest generation (manifest.json)
□ Output packaging (zip creation)

DATA CATEGORIES:
□ Device identity (build.prop)
□ Telephony & SIM
□ Call logs
□ Contacts
□ SMS / MMS
□ Installed applications
□ App permissions
□ App usage statistics
□ Browser data (Chrome, Samsung Internet, Firefox)
□ WiFi history
□ Bluetooth history
□ Location data
□ Accounts
□ Calendar events
□ Email data (Gmail, Outlook)
□ Financial/Payment apps (Google Pay, PhonePe, Paytm)
□ VPN & Network config
□ Voice assistant data
□ Notes & Memos
□ DCIM (Camera photos/videos)
□ Downloads
□ Documents
□ WhatsApp (databases + media)
□ Telegram (databases + media)
□ Signal (databases + media)
□ Other messaging apps
□ All application databases
□ Notifications log
□ Clipboard history
□ System logs (logcat, dmesg)
□ Kernel /proc data
□ Package manager data
□ Content provider queries
□ Root-specific collections

QUALITY CHECK:
□ Every file has SHA-256 hash
□ manifest.json is valid JSON
□ All databases are parseable (not corrupted)
□ Timestamps are preserved (not modified during extraction)
□ Evidence package can be unzipped and read by AI platform
```

---

## Table of Contents

1. [Overview](#overview)
2. [Collection Requirements by Agent](#collection-requirements-by-agent)
3. [Device Identity & System](#1-device-identity--system)
4. [Telephony & SIM](#2-telephony--sim)
5. [Call Logs](#3-call-logs)
6. [Contacts](#4-contacts)
7. [SMS / MMS](#5-sms--mms)
8. [Installed Applications](#6-installed-applications)
9. [App Permissions](#7-app-permissions)
10. [App Usage Statistics](#8-app-usage-statistics)
11. [Browser Data](#9-browser-data)
12. [WiFi History](#10-wifi-history)
13. [Bluetooth History](#11-bluetooth-history)
14. [Location Data](#12-location-data)
15. [Accounts](#13-accounts)
16. [Calendar Events](#14-calendar-events)
17. [Email Data](#15-email-data)
18. [Financial / Payment App Data](#16-financial--payment-app-data)
19. [VPN & Network Config Data](#17-vpn--network-config-data)
20. [Voice Assistant Data](#18-voice-assistant-data)
21. [Notes & Memos](#19-notes--memos)
22. [Files & Media — DCIM](#20-files--media--dcim)
23. [Files & Media — Downloads](#21-files--media--downloads)
24. [Files & Media — Documents](#22-files--media--documents)
25. [Files & Media — WhatsApp](#23-files--media--whatsapp)
26. [Files & Media — Telegram](#24-files--media--telegram)
27. [Files & Media — Signal](#25-files--media--signal)
28. [Files & Media — Other Messaging Apps](#26-files--media--other-messaging-apps)
29. [Files & Media — Application Databases](#27-files--media--application-databases)
30. [Notifications Log](#28-notifications-log)
31. [Clipboard History](#29-clipboard-history)
32. [System Logs](#30-system-logs)
33. [Kernel /proc Data](#31-kernel-proc-data)
34. [Package Manager Data](#32-package-manager-data)
35. [Content Provider Databases](#33-content-provider-databases)
36. [Root-Specific Collections](#34-root-specific-collections)
37. [ADB Backup Exclusions](#35-adb-backup-exclusions)
38. [Output Format](#36-output-format)
39. [File Checksums](#37-file-checksums)

---

## Overview

This document defines every data artifact the Android ingestor must extract from a target device. Each item maps to one or more agents in the **45-agent architecture**.

The ingestor produces:

```text
evidence/
├── manifest.json          # Device metadata + file inventory
├── device/
│   ├── info.json
│   ├── sim.json
│   ├── accounts.json
│   ├── installed_apps.json
│   ├── app_permissions.json
│   ├── app_usage.json
│   └── battery_stats.json
├── communication/
│   ├── calls.json
│   ├── contacts.json
│   ├── sms.json
│   └── mms.json
├── email/
│   ├── gmail.json
│   ├── outlook.json
│   └── default_email.json
├── financial/
│   ├── google_pay.json
│   ├── phonepe.json
│   ├── paytm.json
│   └── bhim.json
├── browser/
│   ├── chrome_history.json
│   ├── samsung_internet_history.json
│   ├── firefox_history.json
│   └── bookmarks.json
├── location/
│   ├── gps.json
│   ├── wifi_locations.json
│   └── cell_towers.json
├── wifi/
│   ├── saved_networks.json
│   └── scan_results.json
├── bluetooth/
│   └── paired_devices.json
├── accounts/
│   └── accounts.json
├── calendar/
│   └── events.json
├── voice_assistant/
│   └── google_assistant.json
├── network/
│   ├── vpn_configs.json
│   ├── network_usage.json
│   └── proc_net.json
├── files/
│   ├── dcim/
│   ├── downloads/
│   ├── documents/
│   └── app_media/
├── databases/
│   └── *.db (extracted app databases)
├── logs/
│   ├── logcat.txt
│   ├── kernel_log.txt
│   └── event_log.txt
├── notifications/
│   └── notifications.json
├── clipboard/
│   └── clipboard.json
└── checksums.json          # SHA-256 for every collected file
```

---

## Collection Requirements by Agent

| Agent | Data Required from Ingestor |
|-------|----------------------------|
| **7 Device Profile** | Device info, SIM, storage, Android version, security config |
| **8 Application Intel** | Installed apps, permissions, app usage stats |
| **9 File System Intel** | Complete file tree, file sizes, hidden files, duplicates |
| **10 Metadata Forensics** | All files with original timestamps, EXIF, MIME types |
| **11 Hash Integrity** | All files for SHA-256/SHA-512 calculation |
| **12 SMS/MMS** | SMS/MMS databases, sender/receiver, timestamps, URLs |
| **13 Call Intel** | Call log database, direction, duration, timestamps |
| **14 Contacts** | Contact database, phone numbers, emails, accounts |
| **15 Messaging Apps** | WhatsApp/Telegram/Signal databases and media folders |
| **16 Conversation Analysis** | Full conversation threads with participants and timestamps |
| **17 Language** | Raw text from all sources for language detection |
| **18 Email Intel** | Gmail, Outlook, email databases and attachments |
| **19 Image Forensics** | All images from DCIM, WhatsApp, Telegram, screenshots |
| **20 OCR** | All images containing text (screenshots, documents) |
| **21 Video Intel** | All video files from all sources |
| **22 Audio Transcription** | All audio files (voice notes, recordings) |
| **23 Speaker Analysis** | All audio files for diarization |
| **24 Synthetic Media** | All images, audio, video for detection |
| **25 Browser Activity** | Browser history, downloads, bookmarks |
| **26 Search Intent** | Browser search queries with timestamps |
| **27 Location Intel** | GPS coordinates, WiFi location, cell tower data |
| **28 Activity Patterns** | App usage, call/message timestamps, screen time |
| **29 Entity Extraction** | All text sources (messages, contacts, notes, browser) |
| **30 Entity Resolution** | Contacts, accounts, usernames across all sources |
| **31 Relationship Graph** | Contact interactions, call/message patterns |
| **32 Cross Correlation** | All timestamped events across all data types |
| **33 Timeline** | All timestamped events from every data source |
| **34 Anomaly Detection** | App usage patterns, communication patterns |
| **35 Risk Prioritization** | All findings from other agents |
| **36 Intelligence Fusion** | All agent outputs |
| **37 Report** | All findings with evidence references |
| **38 Security Analysis** | App permissions, security settings, root status |
| **39 Network Forensics** | Network logs, WiFi events, VPN configs, /proc/net |
| **40 App Behavior Intel** | App usage stats, network logs, permission changes |
| **41 Financial Intel** | Payment app databases (Google Pay, PhonePe, Paytm) |
| **42 Deleted Data Recovery** | SQLite WAL/journal files, thumbnail caches |
| **43 APK Analysis** | Sideloaded APK files, package manifests |
| **44 Voice Assistant** | Google Assistant databases, voice activity logs |
| **45 External Data Request** | Case context, entity IDs, evidence gaps |

---

## 1. Device Identity & System

**Files to collect:**

```text
/system/build.prop
/system/build.description
/system/build.display.id
/proc/version
/proc/cpuinfo
/proc/meminfo
/proc/stat
/proc/uptime
/proc/loadavg
/sys/class/power_supply/battery/
```

**Data points:**

| Field | Source | Example |
|-------|--------|---------|
| Manufacturer | `build.prop` → `ro.product.manufacturer` | Samsung |
| Model | `build.prop` → `ro.product.model` | SM-G991B |
| Device name | `build.prop` → `ro.product.device` | o1s |
| Android version | `build.prop` → `ro.build.version.release` | 14 |
| SDK level | `build.prop` → `ro.build.version.sdk` | 34 |
| Build fingerprint | `build.prop` → `ro.build.fingerprint` | samsung/o1s... |
| Build number | `build.prop` → `ro.build.display.id` | UP1A.231005.007 |
| Security patch | `build.prop` → `ro.build.version.security_patch` | 2026-07-05 |
| Baseband version | `build.prop` → `ro.build.baseband` | ... |
| Kernel version | `/proc/version` | ... |
| Serial number | `build.prop` → `ro.serialno` | ... |
| Bootloader | `build.prop` → `ro.bootloader` | ... |
| Hardware | `build.prop` → `ro.hardware` | ... |
| Total RAM | `/proc/meminfo` | ... |
| Total storage | `/proc/` or `statvfs` | ... |
| Root status | Check `su` binary, Magisk | rooted/unrooted |
| Encryption status | `/data/` mount options | encrypted/decrypted |
| Timezone | `persist.sys.timezone` | Asia/Kolkata |
| Locale | `persist.sys.locale` | en-IN |
| Auto-update | `settings` | enabled/disabled |
| Developer options | `settings` → `development_settings_enabled` | enabled/disabled |
| USB debugging | `settings` → `adb_enabled` | enabled/disabled |
| Unknown sources | `settings` → `install_non_market_apps` | enabled/disabled |
| Screen lock type | `locksettings` | PIN/password/pattern/none |

**Used by:** Agent 7 (Device Profile)

---

## 2. Telephony & SIM

**Files to collect:**

```text
/proc/version
/system/build.prop (radio fields)
/data/system/users/0/registered_services/
```

**Data points:**

| Field | Source |
|-------|--------|
| SIM 1 — Operator name | `build.prop` → `gsm.sim.operator.alpha` |
| SIM 1 — MCC | `build.prop` → `gsm.sim.operator.numeric` (first 3) |
| SIM 1 — MNC | `build.prop` → `gsm.sim.operator.numeric` (last 2-3) |
| SIM 1 — Phone number | `build.prop` → `gsm.sim.operator.numeric` |
| SIM 1 — SIM serial (ICCID) | `build.prop` → `gsm.sim.serialno` |
| SIM 1 — IMSI | System properties (if accessible) |
| SIM 1 — Country | `gsm.sim.operator.iso-country` |
| SIM 2 — Same fields | Dual SIM devices |
| IMEI 1 | `gsm.imei1` |
| IMEI 2 | `gsm.imei2` |
| Phone number (MSISDN) | `gsm.sim.operator.numeric` |
| Network type | `gsm.network.type` |
| Signal strength | `gsm.signal_strength` |
| Data roaming | `gsm.data.roaming` |
| Airplane mode | Settings → `airplane_mode_on` |

**Used by:** Agent 7 (Device Profile), Agent 14 (Contacts)

---

## 3. Call Logs

**Files to collect:**

```text
/data/data/com.android.providers.contacts/databases/contacts2.db
/data/data/com.android.providers.contacts/databases/contacts2.db-wal
/data/data/com.android.providers.contacts/databases/contacts2.db-shm
```

**Tables to extract:**

```sql
-- Call log table
SELECT
    _id,
    number,              -- phone number
    type,                -- 1=incoming, 2=outgoing, 3=missed
    date,                -- timestamp (epoch ms)
    duration,            -- seconds
    new,                 -- 0=viewed, 1=unanswered
    cached_name,         -- contact name if matched
    cached_lookup,       -- lookup key
    features,            -- 1=video call
    via_number,          -- forwarded from
    presentation,        -- 1=allowed, 2=blocked, 3=restricted
    account_id,          -- account identifier
    account_type         -- phone, sip, etc.
FROM calls
ORDER BY date DESC;
```

**Output schema:**

```json
{
  "call_id": "CL-001",
  "phone_number": "+91XXXXXXXXXX",
  "type": "incoming",
  "date": "2026-07-29T14:30:00+05:30",
  "duration_seconds": 245,
  "contact_name": "Rahul",
  "contact_id": "CT-042",
  "is_video_call": false,
  "was_answered": true,
  "via_number": null,
  "presentation": "allowed",
  "account_type": "phone"
}
```

**Used by:** Agent 13 (Call Intel), Agent 14 (Contacts), Agent 28 (Activity Patterns), Agent 33 (Timeline)

---

## 4. Contacts

**Files to collect:**

```text
/data/data/com.android.providers.contacts/databases/contacts2.db
/data/data/com.android.providers.contacts/databases/contacts2.db-wal
/data/data/com.android.providers.contacts/databases/contacts2.db-shm
```

**Tables to extract:**

```sql
-- Contacts
SELECT
    _id,
    display_name,
    display_name_alt,
    sort_key,
    starred,
    times_contacted,
    last_time_contacted,
    send_to_voicemail,
    custom_ringtone,
    photo_file_id,
    account_name,
    account_type,
    source_id,
    version,
    dirty,
    deleted
FROM contacts
WHERE deleted = 0;

-- Contact phones
SELECT
    data._id,
    data.contact_id,
    data.data1 AS phone_number,
    data.data2 AS phone_type,       -- 1=home, 2=mobile, 3=work, etc.
    data.data3 AS phone_label,
    data.data4 AS normalized_number
FROM data
WHERE mimetype_id = (SELECT _id FROM mimetypes WHERE mimetype='vnd.android.cursor.item/phone_v2');

-- Contact emails
SELECT
    data._id,
    data.contact_id,
    data.data1 AS email,
    data.data2 AS email_type,
    data.data3 AS email_label
FROM data
WHERE mimetype_id = (SELECT _id FROM mimetypes WHERE mimetype='vnd.android.cursor.item/email_v2');

-- Contact addresses
SELECT
    data._id,
    data.contact_id,
    data.data1 AS address,
    data.data2 AS address_type,
    data.data3 AS address_label,
    data.data4 AS city,
    data.data5 AS region,
    data.data6 AS postcode,
    data.data7 AS country
FROM data
WHERE mimetype_id = (SELECT _id FROM mimetypes WHERE mimetype='vnd.android.cursor.item/postal-address_v2');

-- Contact IM accounts
SELECT
    data._id,
    data.contact_id,
    data.data1 AS im_account,
    data.data2 AS im_protocol,
    data.data3 AS im_protocol_label
FROM data
WHERE mimetype_id = (SELECT _id FROM mimetypes WHERE mimetype='vnd.android.cursor.item/im');

-- Contact organizations
SELECT
    data._id,
    data.contact_id,
    data.data1 AS company,
    data.data2 AS title,
    data.data3 AS department
FROM data
WHERE mimetype_id = (SELECT _id FROM mimetypes WHERE mimetype='vnd.android.cursor.item/organization');
```

**Output schema:**

```json
{
  "contact_id": "CT-042",
  "display_name": "Rahul Kumar",
  "phones": [
    {"number": "+91XXXXXXXXXX", "type": "mobile", "normalized": "91XXXXXXXXXX"}
  ],
  "emails": [
    {"address": "rahul@gmail.com", "type": "home"}
  ],
  "addresses": [
    {"address": "123 MG Road, Kochi", "city": "Kochi", "state": "Kerala", "country": "IN"}
  ],
  "im_accounts": [
    {"account": "rahul123", "protocol": "telegram"}
  ],
  "organization": {"company": "TechCorp", "title": "Engineer"},
  "starred": false,
  "times_contacted": 47,
  "last_time_contacted": "2026-07-29T10:00:00+05:30",
  "account_name": "Google",
  "account_type": "com.google"
}
```

**Used by:** Agent 14 (Contacts), Agent 12 (SMS), Agent 13 (Calls), Agent 30 (Entity Resolution), Agent 31 (Relationship Graph)

---

## 5. SMS / MMS

**Files to collect:**

```text
/data/data/com.android.providers.telephony/databases/mmssms.db
/data/data/com.android.providers.telephony/databases/mmssms.db-wal
/data/data/com.android.providers.telephony/databases/mmssms.db-shm
```

**Tables to extract:**

```sql
-- SMS messages
SELECT
    _id,
    address,            -- phone number
    person,             -- contact ID
    date,               -- timestamp (epoch ms)
    date_sent,          -- sent timestamp
    read,               -- 0=unread, 1=read
    seen,               -- 0=unseen, 1=seen
    type,               -- 1=received, 2=sent, 3=draft, 4=outbox, 5=failed
    body,               -- message text
    service_center,     -- SMSC
    subject,            -- subject line
    error_code,         -- delivery error
    locked,             -- 0=unlocked, 1=locked
    sub_id,             -- SIM subscription ID
    phone_id,           -- phone account ID
    sim_id,             -- SIM slot
    hidden,             -- hidden message flag
    group_id,           -- message group
    reverse_direction,  -- direction flag
    date_delivered,     -- delivery timestamp
    seen_count,         -- RCS seen count
    declined_count      -- RCS declined count
FROM sms
ORDER BY date DESC;

-- MMS messages
SELECT
    _id,
    date,               -- timestamp
    date_sent,          -- sent timestamp
    msg_box,            -- 1=received, 2=sent, 3=draft
    read,               -- 0=unread, 1=read
    seen,               -- seen flag
    m_id,               -- message ID from header
    m_type,             -- 132=send-req, 130=notification, 128=retrieve-conf
    mms_text,           -- text content
    address,            -- phone number
    sub,                -- subject
    retr_st,            -- retrieve status
    retr_txt,           -- retrieve text
    d_tm,               -- delivery time
    m_size,             -- message size
    exp,                -- expiration
    resp_status,        -- response status
    resp_txt,           -- response text
    ct_cls,             -- content class
    ct_t,               -- content type
    rr,                 -- read report
    rri,                -- read report included
    recipient_ids,      -- delivery info
    m_locked,           -- locked flag
    callback_num,       -- callback number
    delivery_time,      -- delivery time
    hidden              -- hidden flag
FROM mms
ORDER BY date DESC;

-- MMS parts (attachments)
SELECT
    _id,
    mid,                -- parent MMS ID
    seq,                -- sequence number
    ct,                 -- content type (image/jpeg, video/mp4, etc.)
    name,               -- filename
    chset,              -- charset
    text,               -- text content
    _data,              -- file path
    image_size,         -- image dimensions
    image_width,        -- width
    image_height,       -- height
    sd,                 -- saved data flag
    cl,                 -- content location
    ctt_s,              -- content transfer size
    ctt_t               -- content transfer type
FROM part;
```

**Output schema:**

```json
{
  "sms_id": "SM-001",
  "address": "+91XXXXXXXXXX",
  "contact_id": "CT-042",
  "type": "received",
  "date": "2026-07-29T14:30:00+05:30",
  "date_sent": "2026-07-29T14:29:45+05:30",
  "body": "Hey, meet me at 7 near the mall",
  "read": true,
  "service_center": "+91XXXXXXXXXX",
  "has_url": true,
  "urls": ["https://maps.example.com/..."]
}
```

**Used by:** Agent 12 (SMS/MMS), Agent 16 (Conversation Analysis), Agent 26 (Search Intent), Agent 32 (Cross Correlation)

---

## 6. Installed Applications

**Command to execute:**

```bash
# List all packages
pm list packages -f

# System packages
pm list packages -s

# Third-party packages
pm list packages -3

# Package details for each
dumpsys package <package_name>

# Package paths
pm path <package_name>

# Pull APK binaries (for Agent 43 - App Analysis)
adb shell pm list packages -3 | while read line; do
  pkg=$(echo $line | cut -d: -f2)
  path=$(adb shell pm path $pkg | head -1 | cut -d: -f2)
  mkdir -p apk_dump/$pkg
  adb pull $path apk_dump/$pkg/base.apk 2>/dev/null
done

# Also pull split APKs
adb shell pm list packages -3 | while read line; do
  pkg=$(echo $line | cut -d: -f2)
  adb shell pm path $pkg | grep "split_" | while read spath; do
    split=$(echo $spath | cut -d: -f2)
    adb pull $split apk_dump/$pkg/ 2>/dev/null
  done
done
```

**Data points per app:**

| Field | Source |
|-------|--------|
| Package name | `pm list packages` |
| APK path | `pm path` |
| Version name | `dumpsys package` → `versionName` |
| Version code | `dumpsys package` → `versionCode` |
| First install time | `dumpsys package` → `firstInstallTime` |
| Last update time | `dumpsys package` → `lastUpdateTime` |
| Target SDK | `dumpsys package` → `targetSdk` |
| Min SDK | `dumpsys package` → `minSdk` |
| Data directory | `dumpsys package` → `dataDir` |
| Is system app | `pm list packages -s` vs `-3` |
| Is enabled | `dumpsys package` → `enabled` |
| Is debuggable | `dumpsys package` → `flags` |
| Has backup | `dumpsys package` → `flags` |
| Shared user ID | `dumpsys package` → `sharedUserId` |
| Requested permissions | `dumpsys package` → `requested permissions` |
| Granted permissions | `dumpsys package` → `granted permissions` |
| Process name | `dumpsys package` → `processName` |
| Main activity | `dumpsys package` → `mainActivity` |
| Categories | `dumpsys package` → `categories` |

**Output schema:**

```json
{
  "package_name": "com.whatsapp",
  "app_name": "WhatsApp",
  "version_name": "2.24.14.76",
  "version_code": 2241476000,
  "apk_path": "/data/app/com.whatsapp-base.apk",
  "first_install_time": "2025-01-15T10:30:00+05:30",
  "last_update_time": "2026-07-20T08:00:00+05:30",
  "target_sdk": 34,
  "data_dir": "/data/data/com.whatsapp",
  "is_system_app": false,
  "is_enabled": true,
  "is_debuggable": false,
  "has_backup": true,
  "categories": ["messaging", "social"],
  "requested_permissions": [
    "android.permission.READ_CONTACTS",
    "android.permission.CAMERA",
    "android.permission.RECORD_AUDIO",
    "android.permission.READ_SMS",
    "android.permission.ACCESS_FINE_LOCATION"
  ]
}
```

**Used by:** Agent 8 (Application Intel), Agent 9 (File System Intel), Agent 29 (Entity Extraction)

---

## 7. App Permissions

**Command to execute:**

```bash
dumpsys package <package_name> | grep -A 1 "requested permissions"
dumpsys package <package_name> | grep -A 1 "install permissions"
dumpsys package <package_name> | grep -A 1 "runtime permissions"
```

**Permission categories to flag:**

```text
HIGH RISK (flag immediately):
├── android.permission.READ_SMS
├── android.permission.SEND_SMS
├── android.permission.READ_CONTACTS
├── android.permission.CAMERA
├── android.permission.RECORD_AUDIO
├── android.permission.ACCESS_FINE_LOCATION
├── android.permission.ACCESS_COARSE_LOCATION
├── android.permission.READ_CALL_LOG
├── android.permission.READ_PHONE_STATE
├── android.permission.PROCESS_OUTGOING_CALLS
├── android.permission.WRITE_CONTACTS
├── android.permission.READ_CALENDAR
├── android.permission.WRITE_CALENDAR
├── android.permission.READ_EXTERNAL_STORAGE
├── android.permission.WRITE_EXTERNAL_STORAGE
├── android.permission.MANAGE_EXTERNAL_STORAGE
├── android.permission.ACCESS_BACKGROUND_LOCATION
├── android.permission.SYSTEM_ALERT_WINDOW
├── android.permission.BIND_ACCESSIBILITY_SERVICE
├── android.permission.READ_MEDIA_IMAGES
├── android.permission.READ_MEDIA_VIDEO
├── android.permission.READ_MEDIA_AUDIO
└── android.permission.USE_BIOMETRIC

MEDIUM RISK:
├── android.permission.INTERNET
├── android.permission.ACCESS_NETWORK_STATE
├── android.permission.ACCESS_WIFI_STATE
├── android.permission.CHANGE_WIFI_STATE
├── android.permission.BLUETOOTH
├── android.permission.BLUETOOTH_ADMIN
├── android.permission.NFC
├── android.permission.VIBRATE
├── android.permission.WAKE_LOCK
├── android.permission.RECEIVE_BOOT_COMPLETED
├── android.permission.FOREGROUND_SERVICE
└── android.permission.POST_NOTIFICATIONS

SUSPICIOUS PERMISSIONS:
├── android.permission.BIND_DEVICE_ADMIN
├── android.permission.READ_PRIVILEGED_PHONE_STATE
├── android.permission.WRITE_SECURE_SETTINGS
├── android.permission.MOUNT_UNMOUNT_FILESYSTEMS
├── android.permission.INSTALL_PACKAGES
├── android.permission.DELETE_PACKAGES
├── android.permission.READ_LOGS
└── android.permission.DUMP
```

**Used by:** Agent 8 (Application Intel), Agent 34 (Anomaly Detection), Agent 35 (Risk)

---

## 8. App Usage Statistics

**Command to execute:**

```bash
# Usage stats
dumpsys usagestats

# Activity stats
dumpsys activity activities

# Process stats
dumpsys procstats

# Usage events
dumpsys usagestats --package <package_name>

# Battery stats
dumpsys batterystats
```

**Data points:**

| Field | Source |
|-------|--------|
| App name | usagestats |
| Total time foreground | usagestats → `totalTimeForeground` |
| Total time background | usagestats → `totalTimeBackground` |
| Last time used | usagestats → `lastTimeUsed` |
| Last time foreground | usagestats → `lastTimeForegroundServiceUsed` |
| First time used | usagestats → `firstTimeStamp` |
| Launch count | usagestats → `appLaunchCount` |
| Daily usage breakdown | usagestats → `dailyUsageMap` |
| Events (open/close) | usagestats → `events` |

**Output schema:**

```json
{
  "package_name": "com.whatsapp",
  "total_foreground_ms": 86400000,
  "total_background_ms": 43200000,
  "last_time_used": "2026-07-29T14:30:00+05:30",
  "launch_count": 342,
  "daily_usage": [
    {"date": "2026-07-29", "foreground_ms": 1800000, "background_ms": 600000},
    {"date": "2026-07-28", "foreground_ms": 2400000, "background_ms": 900000}
  ]
}
```

**Used by:** Agent 28 (Activity Patterns), Agent 34 (Anomaly Detection)

---

## 9. Browser Data

### Chrome

**Files to collect:**

```text
/data/data/com.android.chrome/app_chrome/Default/History
/data/data/com.android.chrome/app_chrome/Default/History-journal
/data/data/com.android.chrome/app_chrome/Default/Bookmarks
/data/data/com.android.chrome/app_chrome/Default/Bookmarks.bak
/data/data/com.android.chrome/app_chrome/Default/Login Data
/data/data/com.android.chrome/app_chrome/Default/Cookies
/data/data/com.android.chrome/app_chrome/Default/Web Data
/data/data/com.android.chrome/app_chrome/Default/Top Sites
/data/data/com.android.chrome/app_chrome/Default/Favicons
/data/data/com.android.chrome/app_chrome/Default/Current Session
/data/data/com.android.chrome/app_chrome/Default/Current Tabs
/data/data/com.android.chrome/app_chrome/Default/Preferences
```

**Tables to extract from History:**

```sql
-- Browsing history
SELECT
    urls.id,
    urls.url,
    urls.title,
    urls.visit_count,
    urls.typed_count,
    urls.last_visit_time,     -- Chrome epoch (microseconds since 1601-01-01)
    urls.hidden,
    visits.id,
    visits.from_visit,
    visits.visit_time,
    visits.duration,
    visits.transition_type    -- 1=link, 2=typed, 3=auto, 8=reload, etc.
FROM urls
JOIN visits ON urls.id = visits.url_id
ORDER BY visits.visit_time DESC;

-- Downloads
SELECT
    downloads.id,
    downloads.url,
    downloads.full_path,
    downloads.start_time,
    downloads.end_time,
    downloads.total_bytes,
    downloads.received_bytes,
    downloads.state,
    downloads.danger_type
FROM downloads
ORDER BY downloads.start_time DESC;

-- Search terms
SELECT
    keyword_id,
    term,
    url_id,
    last_access_time,
    number_of_starts
FROM keyword_search_terms
ORDER BY last_access_time DESC;
```

**Used by:** Agent 25 (Browser), Agent 26 (Search Intent)

### Samsung Internet

```text
/data/data/com.sec.android.app.sbrowser/databases/
├── History
├── Bookmarks
├── Cookies
├── Login Data
└── Web Data
```

### Firefox

```text
/data/data/org.mozilla.firefox/files/mozilla/*.default/places.sqlite
/data/data/org.mozilla.firefox/files/mozilla/*.default/bookmarks.html
/data/data/org.mozilla.firefox/files/mozilla/*.default/logins.json
/data/data/org.mozilla.firefox/files/mozilla/*.default/cookies.sqlite
/data/data/org.mozilla.firefox/files/mozilla/*.default/webappsstore.sqlite
```

### Other Browsers

```text
/data/data/com.opera.browser/databases/
/data/data/com.UCMobile.intl/databases/
/data/data/com.brave.browser/app_brave/Default/
/data/data/com.microsoft.emmx/databases/
```

**Used by:** Agent 25 (Browser Activity)

---

## 10. WiFi History

**Files to collect:**

```text
/data/misc/wifi/WifiConfigStore.xml
/data/misc/wifi/WifiConfigStore.xml.bak
/data/misc/wifi/SoftAp.conf
/data/misc/wifi/wpa_supplicant.conf
/data/misc/wifi/WifiP2pService.java
/data/system/wifi/NetworkHistory.xml
/data/system/wifi/WifiService.log
```

**Data points:**

| Field | Source |
|-------|--------|
| SSID | WifiConfigStore.xml → `SSID` |
| BSSID | WifiConfigStore.xml → `BSSID` |
| Security type | WifiConfigStore.xml → `Security` |
| Password | WifiConfigStore.xml (encrypted) |
| Frequency | WifiConfigStore.xml → `Frequency` |
| Network ID | WifiConfigStore.xml → `ConfigKey` |
| Status | WifiConfigStore.xml → `Status` |
| Last connected | WifiConfigStore.xml → `LastConnectTime` |
| IP address | WifiConfigStore.xml → `StaticIpConfiguration` |
| Hidden SSID | WifiConfigStore.xml → `HiddenSSID` |
| Auto-join | WifiConfigStore.xml → `AutoJoinEnabled` |
| Saved time | WifiConfigStore.xml → `CreationTime` |

**Scan results (if available):**

```bash
dumpsys wifi | grep -A 20 "Wifi scan"
```

**Used by:** Agent 27 (Location Intel), Agent 32 (Cross Correlation)

---

## 11. Bluetooth History

**Files to collect:**

```text
/data/misc/bluedroid/bt_config.conf
/data/misc/bluedroid/bt_config.conf.prev
/data/misc/bluedroid/bt_config.conf.backup
/data/system/users/0/bluetooth/
```

**Data points:**

| Field | Source |
|-------|--------|
| Device name | bt_config.conf → `[Adapter]` → `Name` |
| MAC address | bt_config.conf → `[Adapter]` → `Address` |
| Paired devices | bt_config.conf → `[Device*]` sections |
| Device name (paired) | bt_config.conf → `[Device*]` → `Name` |
| Device address (paired) | bt_config.conf → `[Device*]` → `Address` |
| Device class | bt_config.conf → `[Device*]` → `DevClass` |
| Service UUIDs | bt_config.conf → `[Device*]` → `Uuids` |
| Trusted state | bt_config.conf → `[Device*]` → `Trusted` |
| Bond state | bt_config.conf → `[Device*]` → `BondState` |
| Last connected | bt_config.conf → `[Device*]` → `LastSeenTime` |

**Used by:** Agent 27 (Location Intel), Agent 28 (Activity Patterns)

---

## 12. Location Data

### GPS/GNSS

**Files to collect:**

```text
/data/data/com.google.android.gms/databases/gservices.db
/data/data/com.google.android.gms/databases/location.db
/data/misc/location/gps/
/data/misc/location/gps/nmea/
```

**From apps (EXIF GPS):**

```bash
# Extract GPS from all images
exiftool -gps:all -json /path/to/images/

# From databases
sqlite3 com.whatsapp.db "SELECT * FROM location_history;"
```

### Cell Tower Data

**Files to collect:**

```text
/data/data/com.android.phone/databases/telephony.db
/data/system/telephony.db
```

**Data points:**

```sql
-- Cell tower history (if logged)
SELECT
    timestamp,
    mcc,
    mnc,
    lac,
    cid,
    signal_strength,
    network_type
FROM cell_tower_history
ORDER BY timestamp DESC;
```

### WiFi Location

```text
/data/data/com.google.android.gms/databases/gms_nearby.db
```

**Output schema:**

```json
{
  "location_id": "LOC-001",
  "latitude": 9.9312,
  "longitude": 76.2673,
  "altitude": 10.5,
  "accuracy": 15.0,
  "timestamp": "2026-07-29T14:30:00+05:30",
  "source": "gps",
  "speed": 0.0,
  "bearing": 0.0
}
```

**Used by:** Agent 27 (Location Intel), Agent 31 (Relationship Graph), Agent 32 (Cross Correlation)

---

## 13. Accounts

**Files to collect:**

```text
/data/system/users/0/accounts_de.db
/data/system/users/0/accounts_ce.db
/data/system/users/0/accounts_ce.db-wal
/data/system/users/0/accounts_ce.db-shm
```

**Tables to extract:**

```sql
-- Accounts
SELECT
    _id,
    name,              -- account name (email, username)
    type,              -- account type (com.google, com.whatsapp, etc.)
    password,          -- encrypted password (usually not accessible)
    autosync,          -- auto-sync enabled
    last_authenticator, -- authenticator package
    exponent_ms        -- last auth time
FROM accounts;
```

**Account types to flag:**

```text
├── com.google              (Google/Gmail)
├── com.google.android.gm   (Gmail)
├── com.whatsapp            (WhatsApp)
├── org.telegram.messenger  (Telegram)
├── com.facebook            (Facebook)
├── com.instagram.android   (Instagram)
├── com.twitter.android     (Twitter/X)
├── com.snapchat.android    (Snapchat)
├── com.tencent.mm          (WeChat)
├── com.discord             (Discord)
├── com.spotify.music       (Spotify)
├── com.paypal.android.p2p  (PayPal)
├── com.amazon.mShop.android.shopping (Amazon)
├── org.mozilla.firefox     (Firefox)
├── com.android.email       (Email)
├── exchange                (Exchange)
├── com.apple.account       (Apple)
└── custom_account_types    (unknown)
```

**Output schema:**

```json
{
  "account_id": "AC-001",
  "account_name": "rahul@gmail.com",
  "account_type": "com.google",
  "package_name": "com.google.android.gm",
  "last_auth_time": "2026-07-29T10:00:00+05:30",
  "autosync": true
}
```

**Used by:** Agent 14 (Contacts), Agent 30 (Entity Resolution), Agent 31 (Relationship Graph)

---

## 14. Calendar Events

**Files to collect:**

```text
/data/data/com.android.providers.calendar/databases/calendar.db
/data/data/com.android.providers.calendar/databases/calendar.db-wal
```

**Tables to extract:**

```sql
-- Calendar events
SELECT
    events._id,
    events.calendar_id,
    events.title,
    events.description,
    events.eventLocation,
    events.dtstart,           -- start time
    events.dtend,             -- end time
    events.duration,
    events.eventTimezone,
    events.allDay,
    events.rrule,             -- recurrence rule
    events.rdate,
    events.orig_id,
    events.status,            -- 0=tentative, 1=confirmed, 2=canceled
    events.calendar_displayName,
    events.hasAlarm,
    events.hasAttendeeData,
    events.organizer,
    events.deleted,
    events.uid2445            -- UID
FROM events
WHERE events.deleted = 0
ORDER BY events.dtstart DESC;

-- Event attendees
SELECT
    attendees._id,
    attendees.event_id,
    attendees.attendeeName,
    attendees.attendeeEmail,
    attendees.attendeeIdentity,
    attendees.attendeeStatus,  -- 0=none, 1=accepted, 2=declined, 3=tentative, 4=inactive
    attendees.attendeeRelationship -- 0=none, 1=organizer, 2=attendee, 3=performer, 4=speaker
FROM attendees;
```

**Used by:** Agent 28 (Activity Patterns), Agent 27 (Location Intel), Agent 32 (Cross Correlation)

---

## 15. Email Data

**Files to collect:**

```text
# Gmail
/data/data/com.google.android.gm/databases/
├── mail.mdb                        # Main Gmail database
├── mail_index.db                   # Search index
├── conversations.db                # Conversation threads
├── attachments.db                  # Attachment metadata
└── accounts.db                     # Account configuration

# Outlook
/data/data/com.microsoft.office.outlook/databases/
├── Outlook.db
└── Attachments/

# Default Email App
/data/data/com.android.email/databases/
├── EmailProvider.db
├── EmailProvider.db-wal
└── EmailProvider.db-shm
```

**Gmail tables to extract:**

```sql
-- Conversations
SELECT
    _id,
    subject,
    snippet,
    date,
    sender_info,
    to_ids,
    label_ids,
    num_messages,
    has_attachments
FROM conversations
ORDER BY date DESC;

-- Messages (with header fields for Agent 18)
SELECT
    _id,
    conversation_id,
    subject,
    body,
    date,
    sender,
    to_list,
    cc_list,
    bcc_list,
    headers,          -- Raw RFC 822 headers
    message_id,       -- For threading
    in_reply_to,      -- For threading
    references,       -- For threading
    raw_headers,      -- Full header blob
    attachments
FROM messages
ORDER BY date DESC;

-- Extract email headers for Agent 18 (Email Intel)
SELECT
    m._id AS message_id,
    m.conversation_id,
    m.subject,
    m.sender,
    m.date,
    m.headers,
    m.message_id AS rfc_message_id,
    m.in_reply_to,
    m.references,
    -- Extract authentication headers
    CASE WHEN m.headers LIKE '%spf=pass%' THEN 'pass'
         WHEN m.headers LIKE '%spf=fail%' THEN 'fail'
         ELSE 'unknown' END AS spf_result,
    CASE WHEN m.headers LIKE '%dkim=pass%' THEN 'pass'
         WHEN m.headers LIKE '%dkim=fail%' THEN 'fail'
         ELSE 'unknown' END AS dkim_result,
    CASE WHEN m.headers LIKE '%dmarc=pass%' THEN 'pass'
         WHEN m.headers LIKE '%dmarc=fail%' THEN 'fail'
         ELSE 'unknown' END AS dmarc_result,
    -- Extract Received headers
    SUBSTR(m.headers,
        INSTR(m.headers, 'Received:'),
        INSTR(SUBSTR(m.headers, INSTR(m.headers, 'Received:')), CHAR(10))
    ) AS first_received_header
FROM messages m
WHERE m.headers IS NOT NULL
ORDER BY m.date DESC;

-- Copy Gmail attachment files
-- Execute via ADB pull
-- /data/data/com.google.android.gm/databases/attachments.db → attachment metadata
-- /data/data/com.google.android.gm/databases/mail.mdb → full email body with inline attachments
```

**Output schema:**

```json
{
  "email_id": "EM-001",
  "account": "rahul@gmail.com",
  "conversation_id": "CV-042",
  "subject": "Meeting tomorrow",
  "sender": "friend@gmail.com",
  "recipients": ["rahul@gmail.com"],
  "body": "Hey, let's meet at...",
  "date": "2026-07-29T14:30:00+05:30",
  "has_attachments": true,
  "attachment_paths": ["evidence/files/app_media/gmail/attachment1.pdf"],
  "labels": ["INBOX", "IMPORTANT"],
  "headers": {
    "message_id": "<abc@gmail.com>",
    "return_path": "friend@gmail.com",
    "received_spf": "pass",
    "authentication_results": "spf=pass"
  }
}
```

**Used by:** Agent 18 (Email Intel), Agent 29 (Entity Extraction), Agent 32 (Cross Correlation)

---

## 16. Financial / Payment App Data

**Files to collect:**

```text
# Google Pay
/data/data/com.google.android.apps.nbu.paisa.user/databases/
├── gpay.db
├── transactions.db
└── contacts.db

# PhonePe
/data/data/com.phonepe.app/databases/
├── phonepe.db
├── transactions.db
└── merchant.db

# Paytm
/data/data/in.one97.paytm/databases/
├── paytm.db
├── transaction_history.db
└── wallet.db

# BHIM (NPCI)
/data/data/com.npci.upi.apps/bhim/databases/
├── bhim.db
└── transactions.db

# Samsung Pay
/data/data/com.samsung.android.spay/databases/
└── spay.db

# Walmart/Flipkart (PhonePe parent)
/data/data/com.flipkart.android/databases/
└── transactions.db
```

**Google Pay transaction extraction:**

```sql
-- Transactions
SELECT
    _id,
    transaction_type,        -- PAY, RECEIVE, REFUND
    amount,                  -- in paise
    currency,
    payer_vpa,              -- UPI ID
    payee_vpa,
    payer_name,
    payee_name,
    status,                 -- SUCCESS, FAILURE, PENDING
    timestamp,
    reference_id,           -- UPI reference number
    transaction_note,
    instrument_type         -- UPI, CARD, NETBANKING
FROM transactions
ORDER BY timestamp DESC;
```

**Output schema:**

```json
{
  "transaction_id": "TX-001",
  "app": "Google Pay",
  "type": "PAY",
  "amount_paise": 50000,
  "amount_formatted": "₹500.00",
  "currency": "INR",
  "sender_vpa": "rahul@okaxis",
  "sender_name": "Rahul Kumar",
  "recipient_vpa": "merchant@paytm",
  "recipient_name": "ABC Store",
  "status": "SUCCESS",
  "upi_ref": "123456789012",
  "timestamp": "2026-07-29T14:30:00+05:30",
  "note": "Payment for groceries"
}
```

**Used by:** Agent 41 (Financial Forensics), Agent 32 (Cross Correlation), Agent 31 (Relationship Graph)

### Banking Apps

```text
# SBI Yono
/data/data/com.sbi.yono/databases/
├── yono.db
└── transactions.db

# HDFC Bank
/data/data/com.hdfcbank.netbanking/databases/
├── hdfc.db
└── transactions.db

# ICICI Bank (iMobile)
/data/data/com.icicibank.imobile/databases/
├── icici.db
└── transactions.db

# Kotak Bank
/com.kotak.mahindra.bank/databases/
└── kotak.db

# Axis Bank
/data/data/com.axis.mobile/databases/
└── axis.db

# Crypto wallets (if present)
/data/data/com.wazirx/databases/
└── wazirx.db

/data/data/com.coindcx/databases/
└── coindcx.db
```

**Used by:** Agent 41 (Financial Forensics)

---

## 17. VPN & Network Config Data

**Files to collect:**

```text
# VPN app databases
/data/data/com.expressvpn.android/databases/
├── vpn.db
└── connections.db

/data/data/com.nordvpn.android/databases/
├── nordvpn.db
└── servers.db

/data/data/com.protonvpn.android/databases/
├── protonvpn.db
└── connections.db

/data/data/de.blinkt.openvpn/databases/
└── openvpn.db

# System VPN config
/data/misc/vpn/
├── vpn_config.xml
└── vpn_log.txt

# Proxy settings
# (from dumpsys or settings)
```

**Network usage stats:**

```bash
# Network usage per app
dumpsys netstats detail

# Connectivity state
dumpsys connectivity

# Active network
dumpsys netpolicy

# DNS query cache (for Agent 39 - Network Forensics)
# Note: Requires root or network stats permission
cat /proc/net/if_inet6 > dns_ipv6.txt
dumpsys connectivity | grep -A 10 "DNS" > dns_config.txt

# Network event logging
dumpsys network_management > network_events.txt

# Socket statistics
cat /proc/net/tcp > tcp_sockets.txt
cat /proc/net/udp > udp_sockets.txt
```

**Data points:**

```text
├── VPN app name and package
├── VPN connection history
├── VPN server locations connected
├── Connection timestamps
├── Data transferred via VPN
├── Split tunneling config
├── Kill switch status
├── DNS configuration
├── Proxy settings
└── Network usage per app
```

**Used by:** Agent 39 (Network Forensics), Agent 34 (Anomaly Detection)

---

## 17B. Security Settings & Accessibility (Agent 38)

**Commands to execute:**

```bash
# Accessibility services (detect keyloggers, screen readers)
dumpsys accessibility

# Mock location settings (detect GPS spoofing)
settings get secure mock_location
settings get secure allow_mock_location

# Device admin apps (detect anti-forensic tools)
dumpsys device_policy

# Screen overlay apps (detect overlay attacks)
dumpsys overlay

# USB debugging status
settings get global adb_enabled

# Developer options
settings get global development_settings_enabled

# Encryption status
dumpsys encryption

# Installed accessibility services
settings get secure enabled_accessibility_services

# Secure settings (comprehensive security dump)
settings list secure | grep -E "accessibility|mock|overlay|admin|debug|encryption"
```

**Security indicators to flag:**

```text
HIGH RISK (flag immediately):
├── Mock location enabled (allow_mock_location = 1)
├── Unknown accessibility services enabled
├── USB debugging enabled on non-development device
├── Device admin apps from unknown sources
├── Screen overlay from non-system apps
├── Encryption disabled
├── Developer options enabled (if user is non-technical)
└── Unknown VPN or proxy configurations

MEDIUM RISK:
├── Multiple accessibility services enabled
├── Non-system keyboard installed
├── Unknown device admin apps
└── Bluetooth debugging enabled
```

**Data points:**

```text
├── Enabled accessibility services (package names)
├── Accessibility service types (screen reader, keylogger, etc.)
├── Mock location status
├── Device admin app list
├── Screen overlay app list
├── USB debugging status
├── Developer options state
├── Encryption status
├── Unknown keyboard/input methods
├── Unknown VPN configurations
└── Security event log (settings changes)
```

**Output schema:**

```json
{
  "accessibility_services": [
    {
      "package": "com.example.keylogger",
      "type": "accessibility_service",
      "capabilities": ["read_screen_content", "perform_gestures"],
      "installed_date": "2026-07-01",
      "is_system_app": false,
      "risk_level": "HIGH"
    }
  ],
  "mock_location_enabled": true,
  "usb_debugging_enabled": true,
  "developer_options_enabled": true,
  "device_admin_apps": ["com.example.anti_forensic"],
  "screen_overlay_apps": ["com.example.overlay"],
  "encryption_enabled": false,
  "unknown_keyboards": ["com.example.keylogger"],
  "security_events": [
    {
      "event": "accessibility_service_enabled",
      "package": "com.example.keylogger",
      "timestamp": "2026-07-28T10:00:00+05:30"
    }
  ]
}
```

**Used by:** Agent 38 (Security Analysis), Agent 34 (Anomaly Detection)

---

## 18. Voice Assistant Data

**Commands to execute:**

```bash
# Voice interaction service state
dumpsys voiceinteraction

# Assistant service details
dumpsys shortcut

# Voice commands history
dumpsys jobscheduler | grep -i voice
```

**Files to collect:**

```text
# Google Assistant
/data/data/com.google.android.googlequicksearchbox/databases/
├── assistant.db
├── voice.db
├── search_history.db
└── hotword.db

# Alexa
/data/data/com.amazon.dee.app/databases/
└── alexa.db

# Google Home
/data/data/com.google.android.apps.chromecast.app/databases/
└── home.db
```

**Data points:**

```text
├── Voice command text (transcribed)
├── Command timestamp
├── Assistant response
├── Trigger word used
├── App launched by command
├── Smart home device controlled
├── Search query executed
├── Contact called/messaged
└── Location requested
```

**Used by:** Agent 44 (Voice Assistant Intel), Agent 28 (Activity Patterns)

---

## 19. Notes & Memos

**Files to collect (varies by app):**

```text
# Google Keep
/data/data/com.google.android.keep/databases/keep.db

# Samsung Notes
/data/data/com.samsung.android.app.notes/databases/

# OneNote
/data/data/com.microsoft.office.onenote/databases/

# ColorNote
/data/data/com.socialnmobile.dictapps.notepad.colornote/databases/

# Any other notes app
/data/data/<package>/databases/
```

**Tables to extract:**

```sql
-- Generic notes schema
SELECT
    _id,
    title,
    content,
    created_date,
    modified_date,
    deleted,            -- 0=active, 1=trash, 2=permanent
    folder,
    color,
    pinned,
    has_checklist,
    reminder_date
FROM notes
WHERE deleted = 0
ORDER BY modified_date DESC;
```

**Used by:** Agent 29 (Entity Extraction), Agent 16 (Conversation Analysis)

---

## 20. Files & Media — DCIM

**Directories to scan:**

```text
/sdcard/DCIM/
├── Camera/
├── Screenshots/
├── Screen recordings/
├── WhatsApp/
├── Telegram/
└── Other apps/

# Google Photos trash (for Agent 42 - Deleted Data Recovery)
/sdcard/DCIM/.trashed*/
/sdcard/DCIM/.thumbnails/
/sdcard/Pictures/.trashed*/
/sdcard/Android/data/com.google.android.apps.photos/databases/

# WhatsApp deleted media
/sdcard/Android/data/com.whatsapp/databases/
/sdcard/Android/data/com.whatsapp/files/
```

**For each image:**

```bash
exiftool -json -a -u -g1 <file>
```

**Metadata to extract:**

```text
├── File name
├── File size
├── File hash (MD5, SHA-256)
├── MIME type
├── File permissions
├── Created timestamp
├── Modified timestamp
├── Accessed timestamp
├── EXIF timestamp (DateTimeOriginal)
├── EXIF camera make
├── EXIF camera model
├── EXIF software
├── EXIF image width
├── EXIF image height
├── EXIF orientation
├── EXIF GPS latitude
├── EXIF GPS longitude
├── EXIF GPS altitude
├── EXIF GPS timestamp
├── EXIF exposure time
├── EXIF F-number
├── EXIF ISO
├── EXIF focal length
├── EXIF white balance
├── EXIF flash
├── EXIF color space
├── EXIF thumbnail
├── IPTC keywords
├── XMP description
├── XMP creator
├── ICC profile
└── Digital signatures
```

**Used by:** Agent 19 (Image Forensics), Agent 20 (OCR), Agent 24 (Synthetic Media), Agent 27 (Location Intel)

---

## 21. Files & Media — Downloads

**Directories to scan:**

```text
/sdcard/Download/
/sdcard/Downloads/
/sdcard/DOWNLOAD/
```

**For each file:**

```text
├── File name
├── File size
├── File hash (MD5, SHA-256)
├── MIME type
├── Created timestamp
├── Modified timestamp
├── Source URL (if browser download)
├── File extension
└── Content preview (first 1KB for text files)
```

**File types to flag:**

```text
HIGH PRIORITY:
├── *.pdf — Documents
├── *.doc, *.docx — Word documents
├── *.xls, *.xlsx — Spreadsheets
├── *.ppt, *.pptx — Presentations
├── *.zip, *.rar, *.7z — Archives
├── *.apk — Android packages
├── *.exe, *.msi — Executables
├── *.db, *.sqlite — Databases
├── *.key, *.pem — Cryptographic keys

MEDIA:
├── *.jpg, *.jpeg, *.png, *.gif, *.webp — Images
├── *.mp4, *.mkv, *.avi, *.mov — Videos
├── *.mp3, *.wav, *.ogg, *.flac — Audio
└── *.gif, *.apng — Animated images

TEXT:
├── *.txt, *.log — Plain text
├── *.csv — Data
├── *.json, *.xml — Structured data
├── *.html — Web pages
└── *.md — Markdown
```

**Used by:** Agent 9 (File System Intel), Agent 10 (Metadata Forensics), Agent 11 (Hash Integrity)

---

## 22. Files & Media — Documents

**Directories to scan:**

```text
/sdcard/Documents/
/sdcard/Document/
/sdcard/DOC/
/sdcard/Word/
/sdcard/Excel/
/sdcard/PDF/
```

**Processing:**

```bash
# Extract text from PDFs
pdftotext <file> -

# Extract metadata
exiftool -json <file>

# Hash all files
sha256sum <file>
```

**Used by:** Agent 9 (File System Intel), Agent 20 (OCR)

---

## 23. Files & Media — WhatsApp

**Directories to collect:**

```text
# Android 11+ (scoped storage)
/sdcard/Android/media/com.whatsapp/WhatsApp/
├── Databases/
│   ├── msgstore.db          # Message database
│   ├── msgstore.db-wal
│   ├── msgstore.db-shm
│   ├── wa.db                # Contact database
│   ├── wa.db-wal
│   ├── wa.db-shm
│   ├── calllog.db           # Call log
│   ├── contacts.db          # Contacts cache
│   └── stickers.db          # Stickers
├── Media/
│   ├── WhatsApp Images/
│   │   ├── Sent/
│   │   └── Private/
│   ├── WhatsApp Video/
│   │   ├── Sent/
│   │   └── Private/
│   ├── WhatsApp Audio/
│   │   └── Sent/
│   ├── WhatsApp Voice Notes/
│   │   └── Sent/
│   ├── WhatsApp Documents/
│   │   └── Sent/
│   ├── WhatsApp Stickers/
│   ├── WhatsApp Animated Gifs/
│   ├── WhatsApp Profile Photos/
│   └── WhatsApp Links/
├── Backups/
│   ├── msgstore.db.crypt15
│   └── wa.db.crypt15
├── Shared/
└── Thumbnails/

# Older Android versions (pre-11)
/data/data/com.whatsapp/databases/
├── msgstore.db
├── msgstore.db-wal
├── wa.db
└── ...

/data/data/com.whatsapp/media/
├── WhatsApp Images/
├── WhatsApp Video/
├── WhatsApp Audio/
├── WhatsApp Voice Notes/
└── WhatsApp Documents/
```

**WhatsApp msgstore.db tables:**

```sql
-- Messages
SELECT
    _id,
    key_remote_jid,         -- chat JID (phone@s.whatsapp.net or group@g.us)
    key_from_me,            -- 0=received, 1=sent
    data,                   -- message body
    timestamp,              -- message time
    received_timestamp,     -- received time
    sent_timestamp,         -- sent time
    read_timestamp,         -- read time
    played_timestamp,       -- played time (audio/video)
    message_type,           -- 0=text, 1=image, 2=audio, 3=video, 5=location, 7=document, etc.
    media_size,             -- file size
    media_mime_type,        -- MIME type
    media_name,             -- filename
    media_url,              -- local path
    media_caption,          -- caption
    latitude,               -- GPS latitude (location messages)
    longitude,              -- GPS longitude
    location_name,          -- place name
    retry_count,
    raw_data,               -- binary data
    quoted_row_id,          -- quoted message
    parent_row_id,          -- parent message
    needs_push,
    status                  -- message delivery status
FROM messages
ORDER BY timestamp DESC;

-- Chats
SELECT
    _id,
    key_remote_jid,
    key_from_me,
    data,                   -- last message
    timestamp,
    message_count,
    archived,
    pinned,
    spam,
    sort
FROM chat_list
ORDER BY timestamp DESC;

-- Contacts
SELECT
    _id,
    jid,
    is_group,
    subject,                -- group name
    created,
    modified
FROM wa_contacts;

-- Media
SELECT
    _id,
    mid,                    -- message ID
    file,                   -- file path
    file_size,
    mime_type,
    media_name,
    transfer_progress,
    suspended,
    transmitted,
    pending,
    autodownload,
    doodle_path
FROM media;
```

**Used by:** Agent 15 (Messaging Apps), Agent 19 (Image Forensics), Agent 21 (Video Intel), Agent 22 (Audio Transcription), Agent 23 (Speaker Analysis), Agent 32 (Cross Correlation)

---

## 24. Files & Media — Telegram

**Directories to collect:**

```text
/sdcard/Android/data/org.telegram.messenger/files/
├── Telegram/
│   ├── Telegram Documents/
│   ├── Telegram Audio/
│   ├── Telegram Video/
│   ├── Telegram Images/
│   ├── Telegram Voice Notes/
│   ├── Telegram Profile Photos/
│   ├── Telegram Animations/
│   ├── Telegram Video Messages/
│   └── Telegram Chats/
├── Telegram.db
├── cache/
└── thumbnails/
```

**Telegram.db tables:**

```sql
-- Messages
SELECT
    mid,
    uid,                    -- user/chat ID
    sender_uid,
    date,
    message,
    out,
    media_type,             -- 0=text, 1=photo, 2=video, 3=audio, 4=document, 5=location, etc.
    media_size,
    media_file,
    media_caption,
    reply_header_msg_id,
    edit_date,
    post_author,
    mentioned,
    muted,
    read,
    pinned,
    forwarding,
    replies_header,
    grouped_id
FROM messages_v2
ORDER BY date DESC;

-- Chats
SELECT
    did,
    name,
    date,
    date_usd,
    uid,
    left,
    kicked,
    id,
    flags
FROM dialogs;

-- Users
SELECT
    uid,
    name,
    phone,
    username,
    photo_id,
    photo_small,
    photo_big,
    status,
    last_seen,
    birthday,
    online,
    about,
    common_chats_count
FROM users;
```

**Used by:** Agent 15 (Messaging Apps), Agent 19 (Image Forensics), Agent 21 (Video Intel), Agent 22 (Audio Transcription)

---

## 25. Files & Media — Signal

**Directories to collect:**

```text
/sdcard/Android/data/org.thoughtcrime.securesms/files/
├── Signal/
│   ├── Attachments/
│   │   ├── Sent/
│   │   └── Received/
│   ├── Thumbnails/
│   └── Profile Photos/
/sdcard/Android/data/org.thoughtcrime.securesms/databases/
├── Signal.db
├── Signal.db-wal
├── Signal.db-shm
```

**Signal.db tables:**

```sql
-- Messages
SELECT
    _id,
    date_sent,
    date_received,
    read,
    body,
    display_extras,
    recipient_id,
    thread_id,
    type,               -- incoming, outgoing, etc.
    msg_box,
    subject,
    seen,
    starred,
    service_center
FROM message
ORDER BY date_sent DESC;

-- Conversations (threads)
SELECT
    _id,
    date,
    message_count,
    recipient_ids,
    snippet,
    snippet_cs,
    draft,
    pinned,
    is_group
FROM thread;

-- Recipients
SELECT
    _id,
    display_name,
    phone_number,
    email,
    system_display_name
FROM recipient;
```

**Used by:** Agent 15 (Messaging Apps), Agent 22 (Audio Transcription), Agent 32 (Cross Correlation)

---

## 26. Files & Media — Other Messaging Apps

### Instagram

```text
/sdcard/Android/data/com.instagram.android/databases/
├── direct_threads.db
├── direct_messages.db
└── media.db
```

### Facebook Messenger

```text
/sdcard/Android/data/com.facebook.orca/databases/
├── threads_db2
├── messages_db2
└── mqtt_providers.db
```

### WeChat

```text
/sdcard/Android/data/com.tencent.mm/MicroMsg/
├── <hash>/EnMicroMsg.db
├── <hash>/FTS5IndexMicroMsg_encrypt.db
├── <hash>/WxFileIndex2.db
└── <hash>/system_config.cfg
```

### Skype

```text
/sdcard/Android/data/com.skype.raider/files/
├── <user_id>/main.db
└── <user_id>/files.db
```

**Used by:** Agent 15 (Messaging Apps)

---

## 27. Files & Media — Application Databases

### All Databases to Extract

```bash
# Find all SQLite databases
find /data/data/ -name "*.db" -type f 2>/dev/null

# Find all WAL/journal files (for Agent 42 - Deleted Data Recovery)
find /data/data/ -name "*.db-wal" -o -name "*.db-journal" -o -name "*.db-shm" 2>/dev/null

# Find all databases for installed apps
for pkg in $(pm list packages -3 | cut -d: -f2); do
    echo "=== $pkg ==="
    ls -la /data/data/$pkg/databases/ 2>/dev/null
    # Also list WAL/journal files
    find /data/data/$pkg/databases/ -name "*.db-wal" -o -name "*.db-journal" -o -name "*.db-shm" 2>/dev/null
done
```

**High-priority databases:**

```text
├── com.android.providers.telephony/databases/mmssms.db
├── com.android.providers.contacts/databases/contacts2.db
├── com.android.providers.calendar/databases/calendar.db
├── com.whatsapp/databases/msgstore.db
├── com.whatsapp/databases/wa.db
├── org.telegram.messenger/files/Telegram.db
├── org.thoughtcrime.securesms/databases/Signal.db
├── com.google.android.gm/databases/contacts2.db
├── com.google.android.apps.maps/databases/gmm.db
├── com.instagram.android/databases/direct_messages.db
├── com.facebook.orca/databases/messages_db2
└── <any other app databases found>
```

**Processing:**

```bash
# For each database, list tables and dump
for db in $(find /path/to/evidence -name "*.db"); do
    echo "=== $db ==="
    sqlite3 "$db" ".tables"
    sqlite3 "$db" ".schema"
    # Dump relevant tables
done
```

**Used by:** Agent 15 (Messaging Apps), Agent 29 (Entity Extraction), Agent 32 (Cross Correlation)

---

## 28. Notifications Log

**Files to collect:**

```text
/data/system/users/0/notifications.xml
/data/system/notification_log.db
/data/system/notifications/
```

**Command to execute:**

```bash
dumpsys notification --noredact
```

**Data points:**

```text
├── package
├── notification title
├── notification text
├── timestamp
├── notification channel
├── priority
├── category
├── is_ongoing
├── is_clearable
└── notification extras
```

**Output schema:**

```json
{
  "notification_id": "NT-001",
  "package": "com.whatsapp",
  "title": "Rahul",
  "text": "Hey, are you free?",
  "timestamp": "2026-07-29T14:30:00+05:30",
  "channel": "Messages",
  "priority": "high",
  "category": "message"
}
```

**Used by:** Agent 28 (Activity Patterns), Agent 32 (Cross Correlation)

---

## 29. Clipboard History

**Files to collect:**

```text
/data/data/com.android.providers.settings/databases/settings.db
/data/misc/clipboard/
/data/user/0/clipboard/
```

**Command to execute:**

```bash
dumpsys clipboard
```

**Data points:**

```text
├── clipboard content
├── timestamp
├── source app
└── content type (text, image, URL, etc.)
```

**Used by:** Agent 29 (Entity Extraction), Agent 34 (Anomaly Detection)

---

## 30. System Logs

### Logcat

```bash
# Full logcat
logcat -d -b all > logcat.txt

# System log
logcat -d -b system > system_log.txt

# Events log
logcat -d -b events > events_log.txt

# Radio log
logcat -d -b radio > radio_log.txt

# Main log
logcat -d -b main > main_log.txt

# Crash log
logcat -d -b crash > crash_log.txt

# Kernel log
dmesg > kernel_log.txt
```

**Data to extract from logs:**

```text
├── App crash reports
├── ANR (Application Not Responding) events
├── Force close events
├── System service start/stop
├── Network connection events
├── WiFi connect/disconnect events
├── Bluetooth events
├── Location request events
├── Camera usage events
├── Media playback events
├── Security events
├── Boot events
├── USB connection events
└── App installation/removal events
```

**Used by:** Agent 7 (Device Profile), Agent 28 (Activity Patterns), Agent 34 (Anomaly Detection)

---

## 31. Kernel /proc Data

**Files to collect:**

```text
/proc/version
/proc/cpuinfo
/proc/meminfo
/proc/stat
/proc/uptime
/proc/loadavg
/proc/mounts
/proc/net/tcp
/proc/net/udp
/proc/net/if_inet6
/proc/net/route
/proc/net/arp
/proc/net/dev
/proc/net/wireless
/proc/net/xt_qtaguid/stats
/proc/net/xt_qtaguid/iface_stats
```

**Data points:**

| File | Data |
|------|------|
| `/proc/version` | Kernel version |
| `/proc/cpuinfo` | CPU model, cores, frequency |
| `/proc/meminfo` | Total RAM, free, cached, swap |
| `/proc/uptime` | Device uptime |
| `/proc/stat` | CPU usage statistics |
| `/proc/mounts` | Mounted filesystems |
| `/proc/net/tcp` | TCP connections |
| `/proc/net/udp` | UDP connections |
| `/proc/net/route` | Network routes |
| `/proc/net/arp` | ARP table (connected devices) |
| `/proc/net/dev` | Network interface stats |

**Used by:** Agent 7 (Device Profile), Agent 34 (Anomaly Detection)

---

## 32. Package Manager Data

**Commands to execute:**

```bash
# All packages with paths
pm list packages -f

# System packages
pm list packages -s

# Third-party packages
pm list packages -3

# Disabled packages
pm list packages -d

# Enabled packages
pm list packages -e

# Uninstalled but kept packages
pm list packages -u

# Package details
dumpsys package <package>

# Installation history
dumpsys package -f

# Package verifier state
dumpsys package verifier
```

**Used by:** Agent 8 (Application Intel), Agent 34 (Anomaly Detection)

---

## 33. Content Provider Databases

**Content providers to query:**

```bash
# SMS/MMS content provider
content query --uri content://sms
content query --uri content://mms
content query --uri content://mms-sms/conversations

# Contacts content provider
content query --uri content://contacts/phones
content query --uri content://com.android.contacts/data

# Call log content provider
content query --uri content://call_log/calls

# Calendar content provider
content query --uri content://com.android.calendar/events

# Media content provider
content query --uri content://media/external/images/media
content query --uri content://media/external/video/media
content query --uri content://media/external/audio/media

# Download content provider
content query --uri content://downloads/all_downloads

# Settings content provider
content query --uri content://settings/system
content query --uri content://settings/secure
content query --uri content://settings/global
```

**System settings to extract:**

```bash
# System settings
settings list system

# Secure settings
settings list secure

# Global settings
settings list global
```

**Used by:** Agent 7 (Device Profile), Agent 8 (Application Intel), Agent 28 (Activity Patterns)

---

## 34. Root-Specific Collections

These require root access. If device is not rooted, skip or use ADB backup methods.

**Root-only files:**

```text
/data/system/users/0/accounts_ce.db
/data/system/users/0/accounts_de.db
/data/system/users/0/notifications.xml
/data/system/locksettings.db
/data/system/wifi/WifiConfigStore.xml
/data/misc/wifi/WifiConfigStore.xml
/data/misc/bluedroid/bt_config.conf
/data/data/com.android.providers.contacts/databases/contacts2.db
/data/data/com.android.providers.telephony/databases/mmssms.db
/data/data/com.android.providers.calendar/databases/calendar.db
/data/system/sync/accounts.xml
/data/system/wifi/WifiService.log
/data/system/telephony.registry
/data/misc/location/
/data/anr/                  # ANR traces
/data/tombstones/           # Native crash logs
/data/system/dropbox/       # System event logs
/data/system_ce/0/          # Credential-encrypted storage
/data/system_de/0/          # Device-encrypted storage
```

**If root is unavailable, use ADB fallback:**

```bash
# ADB backup (limited)
adb backup -f backup.ab -noapk -shared

# Pull accessible files
adb pull /sdcard/

# Access content providers
adb shell content query --uri content://sms
```

**Used by:** Agent 7 (Device Profile), all forensic agents

---

## 35. ADB Backup Exclusions

**ADB backup limitations:**

```text
ADB backup CANNOT access:
├── /data/data/ (requires root)
├── Application data (requires root)
├── System databases (requires root)
├── WiFi passwords (requires root)
├── Bluetooth pairing keys (requires root)
├── Encryption keys (requires root)
├── Protected app data (requires root)
├── App private directories (requires root)
├── System logs (limited access)
├── Process memory (requires root)
└── Hardware-level data (requires root)
```

**ADB backup CAN access:**

```text
ADB backup CAN access:
├── /sdcard/ (internal storage)
├── /sdcard/DCIM/
├── /sdcard/Download/
├── /sdcard/Documents/
├── /sdcard/WhatsApp/
├── /sdcard/Telegram/
├── Shared storage
├── Public files
├── Media files
├── Downloaded files
├── Public databases
├── App external files
├── Public chat exports
├── Screenshots
├── Camera photos
└── Downloaded content
```

**Root priority: HIGH** — Root access dramatically increases evidence collection capability.

---

## 36. Output Format

### manifest.json

```json
{
  "ingestor_version": "1.0.0",
  "ingestion_timestamp": "2026-07-29T15:00:00+05:30",
  "device": {
    "manufacturer": "Samsung",
    "model": "SM-G991B",
    "android_version": "14",
    "sdk_level": 34,
    "serial": "RFXXXXXXXX",
    "imei": "XXXXXXXXXXXXXXX",
    "is_rooted": false,
    "is_encrypted": true
  },
  "sim": [
    {
      "slot": 0,
      "operator": "Jio",
      "mcc": "405",
      "mnc": "840",
      "phone_number": "+91XXXXXXXXXX",
      "iccid": "89XXXXXXXXXXXX"
    }
  ],
  "collection_summary": {
    "total_files": 12847,
    "total_size_bytes": 5368709120,
    "total_sms": 4521,
    "total_calls": 1289,
    "total_contacts": 347,
    "total_emails": 892,
    "total_images": 2456,
    "total_videos": 189,
    "total_audio": 523,
    "total_documents": 312,
    "total_databases": 47,
    "total_installed_apps": 89,
    "total_notifications": 15234,
    "total_transactions": 234,
    "total_browser_history": 15234
  },
  "categories_collected": [
    "device",
    "telephony",
    "calls",
    "contacts",
    "sms_mms",
    "installed_apps",
    "app_permissions",
    "app_usage",
    "browser",
    "wifi",
    "bluetooth",
    "location",
    "accounts",
    "calendar",
    "email",
    "financial",
    "vpn_network",
    "voice_assistant",
    "notes",
    "dcim",
    "downloads",
    "documents",
    "whatsapp",
    "telegram",
    "signal",
    "other_messaging",
    "databases",
    "notifications",
    "clipboard",
    "logs",
    "proc",
    "package_manager",
    "content_providers"
  ],
  "files": [
    {
      "path": "device/info.json",
      "size_bytes": 2048,
      "hash_sha256": "abc123...",
      "category": "device",
      "description": "Device system information"
    },
    {
      "path": "communication/sms.json",
      "size_bytes": 1048576,
      "hash_sha256": "def456...",
      "category": "communication",
      "description": "SMS message database"
    },
    {
      "path": "email/gmail.json",
      "size_bytes": 524288,
      "hash_sha256": "ghi789...",
      "category": "email",
      "description": "Gmail email database"
    },
    {
      "path": "financial/google_pay.json",
      "size_bytes": 262144,
      "hash_sha256": "jkl012...",
      "category": "financial",
      "description": "Google Pay transaction history"
    }
  ],
  "checksums": {
    "manifest": "abc123...",
    "total_hash": "xyz789..."
  }
}
```

---

## 37. File Checksums

### Checksum Calculation

```bash
# SHA-256 for every collected file
find /path/to/evidence -type f -exec sha256sum {} \;

# Generate checksum manifest
sha256sum evidence/**/* > checksums.txt
```

### Checksum Manifest

```json
{
  "checksum_type": "SHA-256",
  "generated_at": "2026-07-29T15:05:00+05:30",
  "files": {
    "device/info.json": "abc123def456...",
    "communication/sms.json": "789ghi012jkl...",
    "files/dcim/Camera/IMG_20260729.jpg": "mno345pqr678...",
    "databases/contacts.db": "stu901vwx234..."
  },
  "total_files": 12847,
  "overall_hash": "hash_of_entire_evidence_package"
}
```

### Evidence Integrity Rules

```text
1. Calculate SHA-256 of EVERY file immediately after extraction
2. Store original hash in manifest.json
3. NEVER modify original evidence files
4. Compare hashes before and after any processing
5. Record hash mismatches as integrity failures
6. Chain hashes: original_hash → processing_hash → output_hash
7. Each agent run records input_hash and output_hash
```

**Used by:** Agent 11 (Hash & Evidence Integrity)

---

## Appendix A: Collection Priority

### Critical (Collect Always)

```text
1. Device information (build.prop)
2. SMS/MMS database
3. Call log database
4. Contacts database
5. Installed apps list
6. WiFi configuration
7. Bluetooth paired devices
8. Accounts
9. All images (DCIM)
10. WhatsApp data (if present)
```

### High (Collect When Available)

```text
11. Telegram data
12. Signal data
13. Browser history (all browsers)
14. Calendar events
15. Downloaded files
16. Document files
17. Location history
18. App usage statistics
19. System logs
20. All databases
21. Email databases (Gmail, Outlook)
22. Payment app data (Google Pay, PhonePe, Paytm)
23. VPN configurations and databases
24. Network usage stats
25. Google Assistant / Voice data
26. Sideloaded APK files
27. Samsung Internet browser data
```

### Medium (Collect If Rooted)

```text
28. App-private databases
29. WiFi password hashes
30. Bluetooth keys
31. Notification history
32. Clipboard history
33. Screen recording data
34. Application caches
35. Temp files
36. Shared preferences
37. Encryption metadata
38. Deleted data remnants (WAL/journal files)
39. Thumbnail caches
40. Database free pages
```

### Low (Collect If Time Permits)

```text
41. System fonts
42. Keyboard dictionaries
43. Voice recognition data
44. Widget configurations
45. Wallpaper information
46. Accessibility settings
47. Developer options state
48. Battery history
49. Storage analysis
50. Network statistics
```

---

## Appendix B: ExifTool Commands

```bash
# Extract all EXIF from images
exiftool -json -a -u -g1 -r /path/to/images/

# Extract GPS coordinates
exiftool -gps:all -json -r /path/to/images/

# Extract timestamps
exiftool -datetimeoriginal -json -r /path/to/images/

# Extract camera info
exiftool -make -model -software -json -r /path/to/images/

# Extract video metadata
exiftool -json -a -u -g1 -r /path/to/videos/

# Extract audio metadata
exiftool -json -a -u -g1 -r /path/to/audio/

# Extract document metadata
exiftool -json -a -u -g1 -r /path/to/documents/

# Check for synthetic/modified metadata
exiftool -a -u -g1 -history /path/to/images/
```

---

## Appendix C: ADB Commands

```bash
# Device info
adb shell getprop ro.build.fingerprint
adb shell getprop ro.product.model
adb shell getprop ro.build.version.release
adb shell settings list system
adb shell settings list secure
adb shell settings list global

# App list
adb shell pm list packages -f
adb shell pm list packages -3
adb shell dumpsys package <package>

# Databases
adb shell content query --uri content://sms
adb shell content query --uri content://call_log/calls
adb shell content query --uri content://contacts/phones

# Logs
adb logcat -d -b all > logcat.txt
adb shell dmesg > kernel.txt

# Files
adb pull /sdcard/ /path/to/evidence/

# Usage stats
adb shell dumpsys usagestats
adb shell dumpsys batterystats
adb shell dumpsys notification --noredact

# Network
adb shell dumpsys connectivity
adb shell dumpsys wifi
adb shell dumpsys telephony.registry
```

---

## Appendix D: Evidence Size Estimates

| Data Type | Typical Size | Collection Time |
|-----------|-------------|-----------------|
| Device info | <1 MB | <1 sec |
| SMS/MMS | 10-500 MB | 1-5 sec |
| Call logs | 1-10 MB | <1 sec |
| Contacts | 1-50 MB | <1 sec |
| App list + permissions | 5-20 MB | 2-5 sec |
| WiFi config | <1 MB | <1 sec |
| Bluetooth config | <1 MB | <1 sec |
| Accounts | <1 MB | <1 sec |
| Browser history | 10-100 MB | 2-5 sec |
| Calendar | 1-10 MB | <1 sec |
| Email (Gmail/Outlook) | 50-500 MB | 5-15 sec |
| Financial/Payment apps | 5-50 MB | 1-5 sec |
| VPN configs | <1 MB | <1 sec |
| Voice assistant | 10-100 MB | 2-5 sec |
| Images (DCIM) | 500 MB - 50 GB | 30-300 sec |
| Videos | 100 MB - 100 GB | 10-600 sec |
| Audio | 50 MB - 10 GB | 5-60 sec |
| Documents | 10 MB - 1 GB | 2-10 sec |
| WhatsApp | 100 MB - 10 GB | 5-60 sec |
| Telegram | 50 MB - 5 GB | 2-30 sec |
| Signal | 10 MB - 1 GB | 1-10 sec |
| All databases | 50 MB - 500 MB | 5-15 sec |
| System logs | 10-100 MB | 2-10 sec |
| App usage stats | 1-10 MB | 2-5 sec |
| **Total estimate** | **1-200+ GB** | **2-30+ min** |

**Note:** Size varies dramatically based on device usage, installed apps, and media content.
