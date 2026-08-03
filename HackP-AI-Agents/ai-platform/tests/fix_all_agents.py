import os

base = r"E:\HackP\ai-platform\app\agents"

# Map old get_file paths to new correct paths
fixes = {
    # Agent 12: SMS Intel
    "foundational/sms_intel.py": [
        ('context.get_file("sms_messages.json")', 'context.get_file("sms_backup.json")'),
        ('context.get_file("sms/sms_messages.json")', 'context.get_file("sms_backup.json")'),
    ],
    # Agent 8: App Intel
    "foundational/app_intel.py": [
        ('context.get_file("installed_packages.json")', 'context.get_file("installed_apps.json")'),
        ('context.get_file("apps/installed_packages.json")', 'context.get_file("installed_apps.json")'),
        ('context.get_file("app_permissions.json")', 'context.get_file("installed_apps.json")'),
        ('context.get_file("apps/permissions.json")', 'context.get_file("installed_apps.json")'),
    ],
    # Agent 9: File System
    "foundational/file_system.py": [
        ('context.get_file("file_system.json")', 'context.get_file("file_listing.json")'),
        ('context.get_file("files/directory_tree.json")', 'context.get_file("file_listing.json")'),
        ('context.get_file("recent_files.json")', 'context.get_file("file_listing.json")'),
        ('context.get_file("files/recent_files.json")', 'context.get_file("file_listing.json")'),
    ],
    # Agent 10: Metadata Forensics
    "foundational/metadata_forensics.py": [
        ('context.get_file("file_metadata.json")', 'context.get_file("photos_exif.json")'),
        ('context.get_file("metadata/file_metadata.json")', 'context.get_file("photos_exif.json")'),
    ],
    # Agent 18: Email Intel
    "communication/email_intel.py": [
        ('context.get_file("email_messages.json")', 'context.get_file("email_export.json")'),
        ('context.get_file("email/emails.json")', 'context.get_file("email_export.json")'),
    ],
    # Agent 19: Image Forensics
    "communication/image_forensics.py": [
        ('context.get_file("media_files.json")', 'context.get_file("photos_exif.json")'),
        ('context.get_file("media/images.json")', 'context.get_file("photos_exif.json")'),
    ],
    # Agent 20: OCR
    "communication/ocr.py": [
        ('context.get_file("media_files.json")', 'context.get_file("photos_exif.json")'),
        ('context.get_file("media/ocr_results.json")', 'context.get_file("photos_exif.json")'),
    ],
    # Agent 21: Video Intel
    "communication/video_intel.py": [
        ('context.get_file("media_files.json")', 'context.get_file("photos_exif.json")'),
        ('context.get_file("media/videos.json")', 'context.get_file("photos_exif.json")'),
    ],
    # Agent 24: Synthetic Detection
    "communication/synthetic_detector.py": [
        ('context.get_file("media_files.json")', 'context.get_file("photos_exif.json")'),
        ('context.get_file("media/all_media.json")', 'context.get_file("photos_exif.json")'),
    ],
    # Agent 15: Messaging Apps
    "communication/messaging_apps.py": [
        ('context.get_file("whatsapp_messages.json")', 'context.get_file("telegram_chats.json")'),
        ('context.get_file("messaging/whatsapp.json")', 'context.get_file("telegram_chats.json")'),
        ('context.get_file("telegram_messages.json")', 'context.get_file("telegram_chats.json")'),
        ('context.get_file("messaging/telegram.json")', 'context.get_file("telegram_chats.json")'),
    ],
    # Agent 16: Conversation Analysis
    "communication/conversation.py": [
        ('context.get_file("whatsapp_messages.json")', 'context.get_file("telegram_chats.json")'),
        ('context.get_file("messaging/conversations.json")', 'context.get_file("telegram_chats.json")'),
    ],
    # Agent 17: Language
    "communication/language.py": [
        ('context.get_file("sms_messages.json")', 'context.get_file("sms_backup.json")'),
        ('context.get_file("sms/sms_messages.json")', 'context.get_file("sms_backup.json")'),
        ('context.get_file("whatsapp_messages.json")', 'context.get_file("email_export.json")'),
        ('context.get_file("messaging/whatsapp.json")', 'context.get_file("email_export.json")'),
    ],
    # Agent 27: Location Intel
    "communication/location_intel.py": [
        ('context.get_file("location_data.json")', 'context.get_file("location_history.json")'),
        ('context.get_file("location/gps_history.json")', 'context.get_file("location_history.json")'),
    ],
    # Agent 22: Audio Transcription
    "communication/audio_transcription.py": [
        ('context.get_file("audio_files.json")', 'context.get_file("voice_notes.json")'),
        ('context.get_file("media/audio.json")', 'context.get_file("voice_notes.json")'),
    ],
    # Agent 23: Speaker Analysis
    "communication/speaker_analysis.py": [
        ('context.get_file("audio_files.json")', 'context.get_file("voice_notes.json")'),
        ('context.get_file("media/speakers.json")', 'context.get_file("voice_notes.json")'),
    ],
    # Agent 44: Voice Assistant
    "communication/voice_assistant.py": [
        ('context.get_file("voice_assistant.json")', 'context.get_file("voice_notes.json")'),
        ('context.get_file("voice/voice_commands.json")', 'context.get_file("voice_notes.json")'),
    ],
    # Agent 25: Browser
    "communication/browser.py": [
        ('context.get_file("browser/history.json")', 'context.get_file("browser_history.json")'),
    ],
    # Agent 26: Search Intent
    "communication/search_intent.py": [
        ('context.get_file("browser/searches.json")', 'context.get_file("browser_history.json")'),
    ],
    # Agent 28: Activity Patterns
    "communication/activity_patterns.py": [
        ('context.get_file("usage/app_usage.json")', 'context.get_file("manifest.json")'),
        ('context.get_file("notifications/notifications.json")', 'context.get_file("manifest.json")'),
    ],
    # Agent 14: Contacts Intel
    "foundational/contacts_intel.py": [
        ('context.get_file("contacts/contacts.json")', 'context.get_file("contacts.json")'),
    ],
    # Agent 7: Device Profile
    "foundational/device_profile.py": [
        ('context.get_file("device/device_info.json")', 'context.get_file("manifest.json")'),
        ('context.get_file("device/build.prop")', 'context.get_file("manifest.json")'),
    ],
    # Agent 38: Security Analysis
    "security/security_analysis.py": [
        ('context.get_file("device/security_settings.json")', 'context.get_file("manifest.json")'),
    ],
    # Agent 39: Network Forensics
    "security/network_forensics.py": [
        ('context.get_file("network/network_config.json")', 'context.get_file("network_info.json")'),
    ],
    # Agent 40: System Logs / App Behavior
    "security/system_logs.py": [
        ('context.get_file("apps/app_usage.json")', 'context.get_file("installed_apps.json")'),
        ('context.get_file("network/app_network.json")', 'context.get_file("network_info.json")'),
    ],
    # Agent 42: Deleted Evidence
    "security/deleted_evidence.py": [
        ('context.get_file("recovery/deleted_data.json")', 'context.get_file("file_listing.json")'),
    ],
    # Agent 43: APK Analysis
    "security/apk_analysis.py": [
        ('context.get_file("apps/apk_analysis.json")', 'context.get_file("installed_apps.json")'),
    ],
    # Agent 41: Financial Forensics
    "security/financial_forensics.py": [
        ('context.get_file("financial_transactions.json")', 'context.get_file("financial_transactions.json")'),  # already correct
    ],
}

changed = 0
for agent_file, replacements in fixes.items():
    filepath = os.path.join(base, agent_file)
    if not os.path.exists(filepath):
        print(f"MISSING: {agent_file}")
        continue
    with open(filepath, "r", encoding="utf-8") as f:
        content = f.read()
    original = content
    for old, new in replacements:
        content = content.replace(old, new)
    # Also remove fallback chains - just use the correct filename
    # Replace: context.get_file("X") or context.get_file("Y") or "[]"  -> context.get_file("X") or "[]"
    import re
    content = re.sub(
        r'context\.get_file\("[^"]+"\)\s+or\s+context\.get_file\("[^"]+"\)\s+or\s+"(\[\]|\{\})"',
        r'context.get_file("PLACEHOLDER") or "\1"',
        content
    )
    # Now replace PLACEHOLDER with the first correct filename
    for old, new in replacements:
        if "PLACEHOLDER" in content:
            content = content.replace("PLACEHOLDER", new.split('"')[1])
    
    if content != original:
        with open(filepath, "w", encoding="utf-8") as f:
            f.write(content)
        changed += 1
        print(f"FIXED: {agent_file}")

print(f"\nTotal: {changed}")
