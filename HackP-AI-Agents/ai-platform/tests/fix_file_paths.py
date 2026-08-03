import os, re, json

# Map of agent files -> old path -> new fallback paths
fixes = {
    "foundational/sms_intel.py": [("sms/sms_messages.json", "sms_messages.json")],
    "foundational/contacts_intel.py": [("contacts/contacts.json", "contacts.json")],
    "communication/call_intel.py": [("calls/call_log.json", "call_log.json")],
    "communication/browser.py": [("browser/history.json", "browser_history.json")],
    "communication/email_intel.py": [("email/emails.json", "email_messages.json")],
    "communication/location_intel.py": [("location/gps_history.json", "location_data.json")],
    "communication/messaging_apps.py": [
        ("messaging/whatsapp.json", "whatsapp_messages.json"),
        ("messaging/telegram.json", "telegram_messages.json"),
    ],
    "communication/language.py": [
        ("sms/sms_messages.json", "sms_messages.json"),
        ("messaging/whatsapp.json", "whatsapp_messages.json"),
    ],
    "communication/activity_patterns.py": [
        ("usage/app_usage.json", "app_usage.json"),
        ("notifications/notifications.json", "notifications.json"),
    ],
    "communication/audio_transcription.py": [("media/audio.json", "audio_files.json")],
    "communication/speaker_analysis.py": [("media/speakers.json", "audio_files.json")],
    "communication/voice_assistant.py": [("voice/voice_commands.json", "voice_assistant.json")],
    "communication/search_intent.py": [("browser/searches.json", "browser_history.json")],
    "foundational/app_intel.py": [
        ("apps/installed_packages.json", "installed_packages.json"),
        ("apps/permissions.json", "app_permissions.json"),
    ],
    "foundational/device_profile.py": [
        ("device/device_info.json", "device_info.json"),
        ("device/build.prop", "build_info.json"),
    ],
    "foundational/file_system.py": [
        ("files/directory_tree.json", "file_system.json"),
        ("files/recent_files.json", "recent_files.json"),
    ],
    "foundational/metadata_forensics.py": [("metadata/file_metadata.json", "file_metadata.json")],
    "security/apk_analysis.py": [("apps/apk_analysis.json", "installed_packages.json")],
    "security/deleted_evidence.py": [("recovery/deleted_data.json", "deleted_files.json")],
    "security/network_forensics.py": [("network/network_config.json", "network_config.json")],
    "security/security_analysis.py": [("device/security_settings.json", "device_info.json")],
    "security/system_logs.py": [
        ("apps/app_usage.json", "app_usage.json"),
        ("network/app_network.json", "network_config.json"),
    ],
    "communication/image_forensics.py": [("media/images.json", "media_files.json")],
    "communication/ocr.py": [("media/ocr_results.json", "media_files.json")],
    "communication/synthetic_detector.py": [("media/all_media.json", "media_files.json")],
    "communication/video_intel.py": [("media/videos.json", "media_files.json")],
    "communication/conversation.py": [("messaging/conversations.json", "whatsapp_messages.json")],
}

base = r"E:\HackP\ai-platform\app\agents"
changed = 0

for agent_file, path_fixes in fixes.items():
    filepath = os.path.join(base, agent_file)
    if not os.path.exists(filepath):
        print(f"MISSING: {agent_file}")
        continue
    with open(filepath, "r", encoding="utf-8") as f:
        content = f.read()
    original = content
    for old_path, new_fallback in path_fixes:
        # Replace: get_file("old_path") -> get_file("new_fallback") or get_file("old_path")
        # Simple approach: just change the primary path
        content = content.replace(
            f'get_file("{old_path}")',
            f'get_file("{new_fallback}") or get_file("{old_path}")'
        )
    if content != original:
        with open(filepath, "w", encoding="utf-8") as f:
            f.write(content)
        changed += 1
        print(f"FIXED: {agent_file}")

print(f"\nTotal files changed: {changed}")
