"""
Agent-specific evidence file mapping — maps agent IDs to zip filenames they need.
Real ingester zip structure: evidence/device/info.json, evidence/communication/sms.json, etc.
We match by both full path and basename.
"""

AGENT_EVIDENCE_MAP = {
    # Foundational
    7: ["manifest.json", "info.json"],           # Device Profile — device info
    8: ["installed_apps.json"],                   # App Intel — installed apps
    9: ["file_listing.json", "manifest.json"],    # File System — file listing from manifest
    10: ["photos_exif.json", "info.json"],        # Media Analysis — photos + device
    11: ["manifest.json", "checksums.json"],      # Hash Verification — integrity
    12: ["sms.json", "sms_backup.json"],          # SMS Intel — SMS messages
    14: ["contacts.json"],                        # Contacts Intel — contacts
    # Content Analysis
    18: ["email_export.json", "summary.json"],    # Email Intel — emails
    19: ["photos_exif.json", "photos.json"],      # Photo Forensics — photos
    20: ["photos_exif.json", "photos.json"],      # Video Intel — media
    21: ["photos_exif.json", "photos.json"],      # OCR — images
    24: ["photos_exif.json", "photos.json"],      # Image Forensics — images
    25: ["browser_history.json"],                 # Browser Intel — browser
    26: ["browser_history.json"],                 # Search Intent — browser
    27: ["location_history.json", "location_services.json", "wifi_scan.json"],  # Geo Intel
    # Network & Security
    38: ["info.json", "installed_apps.json", "security_settings.json", "connectivity.json"],
    39: ["connectivity.json", "wifi_info.json", "bluetooth_info.json", "proc_net.json", "network_usage.json"],  # Network Forensics
    40: ["installed_apps.json"],                  # App Behavior — installed apps
    41: ["financial_transactions.json", "summary.json"],  # Financial Forensics
    42: ["file_listing.json", "manifest.json"],   # Deleted Evidence — file listing
    43: ["installed_apps.json"],                  # APK Analysis — installed apps
    # Communication
    13: ["calls.json", "call_log.json"],          # Call Intel — calls
    15: ["telegram_chats.json"],                  # Telegram Intel — telegram
    16: ["telegram_chats.json", "sms.json"],      # Cross-Comms — messaging
    17: ["sms.json", "email_export.json"],        # Language Analysis — text content
    # Audio
    22: ["voice_notes.json", "google_assistant.json"],  # Audio Transcription
    23: ["voice_notes.json"],                     # Speaker Analysis
    44: ["voice_notes.json", "google_assistant.json"],  # Synthetic Detector
    # Activity
    28: ["logcat.txt", "event_log.txt"],          # Activity Patterns — logs
    # Entity (gets ALL evidence + previous findings)
    29: ["manifest.json", "sms.json", "calls.json", "contacts.json", "browser_history.json", "installed_apps.json", "photos.json", "location_history.json", "email_export.json", "telegram_chats.json"],
    30: ["manifest.json", "sms.json", "calls.json", "contacts.json", "browser_history.json", "installed_apps.json", "photos.json", "location_history.json"],
    31: ["manifest.json", "sms.json", "calls.json", "contacts.json", "browser_history.json", "installed_apps.json", "photos.json", "location_history.json"],
    # Pattern (gets ALL evidence + previous findings)
    32: ["manifest.json", "sms.json", "calls.json", "contacts.json", "browser_history.json", "installed_apps.json", "photos.json", "location_history.json", "email_export.json", "telegram_chats.json"],
    33: ["manifest.json", "sms.json", "calls.json", "contacts.json", "browser_history.json", "installed_apps.json", "photos.json", "location_history.json", "email_export.json", "telegram_chats.json"],
    34: ["manifest.json", "sms.json", "calls.json", "contacts.json", "browser_history.json", "installed_apps.json", "photos.json", "location_history.json", "email_export.json", "telegram_chats.json"],
    # Reporting (gets ALL evidence + previous findings)
    35: ["manifest.json", "sms.json", "calls.json", "contacts.json", "browser_history.json", "installed_apps.json", "photos.json", "location_history.json", "email_export.json", "telegram_chats.json"],
    36: ["manifest.json", "sms.json", "calls.json", "contacts.json", "browser_history.json", "installed_apps.json", "photos.json", "location_history.json", "email_export.json", "telegram_chats.json"],
    37: ["manifest.json", "sms.json", "calls.json", "contacts.json", "browser_history.json", "installed_apps.json", "photos.json", "location_history.json", "email_export.json", "telegram_chats.json"],
    # External
    45: ["manifest.json", "sms.json", "calls.json", "contacts.json", "browser_history.json"],
}
