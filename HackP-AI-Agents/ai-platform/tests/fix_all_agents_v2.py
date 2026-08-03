"""
Batch fix ALL agents for real ingester format.
- Correct file paths (sms.json not sms_backup.json, calls.json not call_log.json)
- Handle flat arrays (no wrapper dict)
- skip_evidence=True for agents that build their own prompts
- Fix hash_integrity agent to handle dict manifest
"""
import os
import re

AGENT_DIR = r"E:\HackP\ai-platform\app\agents"

# Agent file -> (old_get_file_calls, new_code_block)
FIXES = {
    # ── Agent 7: Device Profile ──
    "foundational/device_profile.py": {
        "old": '''    async def run(self, context: AgentContext) -> AgentFinding:
        # Read device info from evidence
        manifest = context.get_file("manifest.json") or "{}"
        if isinstance(manifest, dict):
            device_info = json.dumps(manifest.get("device_info", manifest), default=str)
        else:
            device_info = manifest

        user_msg = f"Analyze this Android device information:\\n\\n"
        user_msg += f"Device Info:\\n{device_info}\\n"

        response = await self.call_nim(user_msg, context)''',
        "new": '''    async def run(self, context: AgentContext) -> AgentFinding:
        info = context.get_file("info.json") or context.get_file("manifest.json") or {}
        if isinstance(info, dict):
            # info.json has device fields directly; manifest.json has nested "device" key
            if "manufacturer" in info:
                device_info = info
            elif "device" in info:
                device_info = info["device"]
            else:
                device_info = info
        else:
            device_info = {"raw": str(info)}
        device_str = json.dumps(device_info, default=str, indent=2)

        user_msg = f"Analyze this Android device for a child protection investigation.\\n"
        user_msg += f"Identify security risks (USB debugging, root, encryption status, etc).\\n\\n"
        user_msg += f"Device Info:\\n{device_str}\\n"

        response = await self.call_nim(user_msg, context, skip_evidence=True)'''
    },
    # ── Agent 8: App Intel ──
    "foundational/app_intel.py": {
        "old": '''    async def run(self, context: AgentContext) -> AgentFinding:
        app_data = context.get_file("installed_apps.json") or "[]"
        if isinstance(app_data, dict):
            app_list = json.dumps(app_data.get("installed_apps", []), default=str)
        elif isinstance(app_data, list):
            app_list = json.dumps(app_data, default=str)
        else:
            app_list = app_data

        user_msg = f"Analyze installed apps for suspicious applications:\\n\\n"
        user_msg += f"Installed Packages:\\n{app_list[:3000]}\\n"

        response = await self.call_nim(user_msg, context)''',
        "new": '''    async def run(self, context: AgentContext) -> AgentFinding:
        app_data = context.get_file("installed_apps.json") or []
        if isinstance(app_data, dict):
            app_data = app_data.get("installed_apps", app_data.get("packages", [app_data]))
        if not isinstance(app_data, list):
            app_data = [app_data] if app_data else []
        app_list = json.dumps(app_data, default=str)

        count = len(app_data)
        user_msg = f"Analyze {count} installed apps for suspicious or dangerous applications in a child protection investigation.\\n"
        user_msg += f"Look for: VPNs, encrypted messaging, file shredders, fake apps, stalkerware, dating apps.\\n\\n"
        user_msg += f"Installed Apps ({count} total):\\n{app_list[:4000]}\\n"

        response = await self.call_nim(user_msg, context, skip_evidence=True)'''
    },
    # ── Agent 9: File System ──
    "foundational/file_system.py": {
        "old": '''    async def run(self, context: AgentContext) -> AgentFinding:
        file_data = context.get_file("file_listing.json") or "[]"
        if isinstance(file_data, dict):
            file_tree = json.dumps(file_data.get("files", []), default=str)
            recent_files = json.dumps(file_data.get("deleted_files", []), default=str)
        elif isinstance(file_data, str):
            file_tree = file_data
            recent_files = file_data
        else:
            file_tree = json.dumps(file_data, default=str)
            recent_files = file_tree

        user_msg = f"Analyze file system for suspicious patterns:\\n\\n"
        user_msg += f"Directory Tree:\\n{file_tree[:3000]}\\n\\n"
        user_msg += f"Recent Files:\\n{recent_files[:2000]}\\n"

        response = await self.call_nim(user_msg, context)''',
        "new": '''    async def run(self, context: AgentContext) -> AgentFinding:
        file_data = context.get_file("file_listing.json") or context.get_file("manifest.json") or {}
        files_list = []
        deleted_list = []
        if isinstance(file_data, dict):
            files_list = file_data.get("files", [])
            deleted_list = file_data.get("deleted_files", [])
        elif isinstance(file_data, list):
            files_list = file_data

        # Also extract file info from manifest if available
        manifest = context.get_file("manifest.json")
        if isinstance(manifest, dict) and "files" in manifest:
            files_list = manifest["files"]

        files_str = json.dumps(files_list, default=str)[:3000]
        deleted_str = json.dumps(deleted_list, default=str)[:2000]

        user_msg = f"Analyze file system for suspicious patterns in a child protection case.\\n"
        user_msg += f"Look for: hidden files, encrypted files, suspicious directories, deleted files.\\n\\n"
        user_msg += f"Files ({len(files_list)} total):\\n{files_str}\\n\\n"
        user_msg += f"Deleted Files ({len(deleted_list)} total):\\n{deleted_str}\\n"

        response = await self.call_nim(user_msg, context, skip_evidence=True)'''
    },
    # ── Agent 10: Metadata Forensics ──
    "foundational/metadata_forensics.py": {
        "old": '''    async def run(self, context: AgentContext) -> AgentFinding:
        metadata = context.get_file("photos_exif.json") or "[]"
        if isinstance(metadata, dict):
            metadata = json.dumps(metadata, default=str)

        user_msg = f"Analyze file metadata for forensic evidence:\\n\\n"
        user_msg += f"Metadata:\\n{metadata[:3000]}\\n"

        response = await self.call_nim(user_msg, context)''',
        "new": '''    async def run(self, context: AgentContext) -> AgentFinding:
        metadata = context.get_file("photos.json") or context.get_file("photos_exif.json") or []
        if isinstance(metadata, dict):
            metadata = metadata.get("photos", metadata.get("images", [metadata]))
        if not isinstance(metadata, list):
            metadata = [metadata] if metadata else []
        meta_str = json.dumps(metadata, default=str)[:4000]

        user_msg = f"Analyze file metadata (EXIF, timestamps, GPS) for forensic evidence.\\n"
        user_msg += f"Look for: location leaks, timestamps, camera info, editing traces.\\n\\n"
        user_msg += f"Photo Metadata ({len(metadata)} items):\\n{meta_str}\\n"

        response = await self.call_nim(user_msg, context, skip_evidence=True)'''
    },
    # ── Agent 11: Hash Integrity ──
    "foundational/hash_integrity.py": {
        "old": '''    async def run(self, context: AgentContext) -> AgentFinding:
        manifest = context.get_file("manifest.json") or "{}"
        hashes = context.get_file("hashes.json") or "{}"

        user_msg = f"Verify evidence package integrity:\\n\\n"
        user_msg += f"Manifest:\\n{manifest[:2000]}\\n\\n"
        user_msg += f"Computed Hashes:\\n{hashes[:2000]}\\n"

        response = await self.call_nim(user_msg, context)''',
        "new": '''    async def run(self, context: AgentContext) -> AgentFinding:
        manifest = context.get_file("manifest.json") or context.get_file("checksums.json") or {}
        checksums = context.get_file("checksums.json") or {}
        if isinstance(manifest, dict):
            manifest_str = json.dumps(manifest, default=str, indent=2)[:3000]
        else:
            manifest_str = str(manifest)[:3000]
        if isinstance(checksums, dict):
            checksums_str = json.dumps(checksums, default=str, indent=2)[:3000]
        else:
            checksums_str = str(checksums)[:3000]

        user_msg = f"Verify evidence package integrity for a child protection investigation.\\n"
        user_msg += f"Check SHA-256 hashes, verify no tampering, validate manifest.\\n\\n"
        user_msg += f"Manifest:\\n{manifest_str}\\n\\n"
        user_msg += f"Checksums:\\n{checksums_str}\\n"

        response = await self.call_nim(user_msg, context, skip_evidence=True)'''
    },
    # ── Agent 12: SMS Intel (already fixed, skip) ──
    # ── Agent 13: Call Intel ──
    "communication/call_intel.py": {
        "old": '''    async def run(self, context: AgentContext) -> AgentFinding:
        call_logs = context.get_file("call_log.json") or "[]"
        if isinstance(call_logs, dict):
            call_logs = json.dumps(call_logs, default=str)
        contacts_findings = await context.data_access.get_findings(agent_id=14) if context.data_access else []

        user_msg = f"Analyze call logs for suspicious patterns:\\n\\n"
        user_msg += f"Call Logs:\\n{call_logs[:4000]}\\n\\n"
        user_msg += f"Known Contacts Findings: {len(contacts_findings)}\\n"

        response = await self.call_nim(user_msg, context)''',
        "new": '''    async def run(self, context: AgentContext) -> AgentFinding:
        call_data = context.get_file("calls.json") or context.get_file("call_log.json") or []
        if isinstance(call_data, dict):
            call_data = call_data.get("calls", call_data.get("call_log", [call_data]))
        if not isinstance(call_data, list):
            call_data = [call_data] if call_data else []
        calls_str = json.dumps(call_data, default=str)[:4000]

        contacts_findings = await context.data_access.get_findings(agent_id=14) if context.data_access else []

        user_msg = f"Analyze call logs for suspicious patterns in a child protection investigation.\\n"
        user_msg += f"Look for: unknown numbers, unusual call times, frequent short calls, rejected calls.\\n\\n"
        user_msg += f"Call Logs ({len(call_data)} calls):\\n{calls_str}\\n\\n"
        user_msg += f"Known Contacts Findings: {len(contacts_findings)}\\n"

        response = await self.call_nim(user_msg, context, skip_evidence=True)'''
    },
    # ── Agent 14: Contacts Intel ──
    "foundational/contacts_intel.py": {
        "old": '''    async def run(self, context: AgentContext) -> AgentFinding:
        contacts = context.get_file("contacts.json") or "[]"
        if isinstance(contacts, dict):
            contacts = json.dumps(contacts, default=str)

        user_msg = f"Analyze contacts for suspicious entries:\\n\\n"
        user_msg += f"Contacts:\\n{contacts[:4000]}\\n"

        response = await self.call_nim(user_msg, context)''',
        "new": '''    async def run(self, context: AgentContext) -> AgentFinding:
        contacts = context.get_file("contacts.json") or []
        if isinstance(contacts, dict):
            contacts = contacts.get("contacts", contacts.get("entries", [contacts]))
        if not isinstance(contacts, list):
            contacts = [contacts] if contacts else []
        contacts_str = json.dumps(contacts, default=str)[:4000]

        user_msg = f"Analyze contacts for suspicious entries in a child protection investigation.\\n"
        user_msg += f"Look for: unknown contacts, suspicious names, multiple numbers per contact.\\n\\n"
        user_msg += f"Contacts ({len(contacts)} total):\\n{contacts_str}\\n"

        response = await self.call_nim(user_msg, context, skip_evidence=True)'''
    },
    # ── Agent 15: Messaging Apps (Telegram) ──
    "communication/messaging_apps.py": {
        "old": '''    async def run(self, context: AgentContext) -> AgentFinding:
        chats = context.get_file("telegram_chats.json") or "[]"
        if isinstance(chats, dict):
            chats = json.dumps(chats, default=str)

        user_msg = f"Analyze messaging apps for grooming indicators:\\n\\n"
        user_msg += f"Chat Data:\\n{chats[:4000]}\\n"

        response = await self.call_nim(user_msg, context)''',
        "new": '''    async def run(self, context: AgentContext) -> AgentFinding:
        chats = context.get_file("telegram_chats.json") or context.get_file("chats.json") or []
        if isinstance(chats, dict):
            chats = chats.get("chats", chats.get("conversations", [chats]))
        if not isinstance(chats, list):
            chats = [chats] if chats else []
        chats_str = json.dumps(chats, default=str)[:4000]

        user_msg = f"Analyze messaging app data for grooming indicators and child safety threats.\\n"
        user_msg += f"Look for: age-inappropriate conversations, secret chats, encrypted channels, suspicious contacts.\\n\\n"
        user_msg += f"Chat Data ({len(chats)} entries):\\n{chats_str}\\n"

        response = await self.call_nim(user_msg, context, skip_evidence=True)'''
    },
    # ── Agent 16: Conversation Analysis ──
    "communication/conversation.py": {
        "old": '''    async def run(self, context: AgentContext) -> AgentFinding:
        conversations = context.get_file("telegram_chats.json") or "[]"
        if isinstance(conversations, dict):
            conversations = json.dumps(conversations, default=str)

        user_msg = f"Analyze conversations for manipulation patterns:\\n\\n"
        user_msg += f"Conversations:\\n{conversations[:4000]}\\n"

        response = await self.call_nim(user_msg, context)''',
        "new": '''    async def run(self, context: AgentContext) -> AgentFinding:
        convos = context.get_file("telegram_chats.json") or context.get_file("chats.json") or []
        if isinstance(convos, dict):
            convos = convos.get("chats", convos.get("conversations", [convos]))
        if not isinstance(convos, list):
            convos = [convos] if convos else []
        convos_str = json.dumps(convos, default=str)[:4000]

        user_msg = f"Analyze conversations for manipulation and grooming patterns.\\n"
        user_msg += f"Look for: grooming stages, secrecy requests, isolation tactics, gift offers.\\n\\n"
        user_msg += f"Conversations ({len(convos)} entries):\\n{convos_str}\\n"

        response = await self.call_nim(user_msg, context, skip_evidence=True)'''
    },
    # ── Agent 17: Language ──
    "communication/language.py": {
        "old": '''    async def run(self, context: AgentContext) -> AgentFinding:
        sms = context.get_file("sms_backup.json") or "[]"
        messages = context.get_file("email_export.json") or "[]"
        if isinstance(sms, dict):
            sms = json.dumps(sms, default=str)
        if isinstance(messages, dict):
            messages = json.dumps(messages, default=str)

        user_msg = f"Analyze language patterns and translate non-English content:\\n\\n"
        user_msg += f"SMS:\\n{sms[:2000]}\\n\\n"
        user_msg += f"Messages:\\n{messages[:2000]}\\n"

        response = await self.call_nim(user_msg, context)''',
        "new": '''    async def run(self, context: AgentContext) -> AgentFinding:
        sms = context.get_file("sms.json") or context.get_file("sms_backup.json") or []
        emails = context.get_file("email_export.json") or []
        if isinstance(sms, dict):
            sms = sms.get("sms_messages", sms.get("messages", [sms]))
        if isinstance(emails, dict):
            emails = emails.get("emails", [emails])
        if not isinstance(sms, list):
            sms = [sms] if sms else []
        if not isinstance(emails, list):
            emails = [emails] if emails else []
        sms_str = json.dumps(sms, default=str)[:2000]
        email_str = json.dumps(emails, default=str)[:2000]

        user_msg = f"Analyze language patterns and translate non-English content.\\n"
        user_msg += f"Detect code-switching, sentiment, concerning language.\\n\\n"
        user_msg += f"SMS ({len(sms)} messages):\\n{sms_str}\\n\\n"
        user_msg += f"Emails ({len(emails)} messages):\\n{email_str}\\n"

        response = await self.call_nim(user_msg, context, skip_evidence=True)'''
    },
    # ── Agent 18: Email Intel ──
    "communication/email_intel.py": {
        "old": '''    async def run(self, context: AgentContext) -> AgentFinding:
        emails = context.get_file("email_export.json") or "[]"
        if isinstance(emails, dict):
            emails = json.dumps(emails, default=str)

        user_msg = f"Analyze emails for suspicious content:\\n\\n"
        user_msg += f"Emails:\\n{emails[:4000]}\\n"

        response = await self.call_nim(user_msg, context)''',
        "new": '''    async def run(self, context: AgentContext) -> AgentFinding:
        emails = context.get_file("email_export.json") or context.get_file("emails.json") or []
        if isinstance(emails, dict):
            emails = emails.get("emails", emails.get("messages", [emails]))
        if not isinstance(emails, list):
            emails = [emails] if emails else []
        emails_str = json.dumps(emails, default=str)[:4000]

        user_msg = f"Analyze emails for suspicious content in a child protection investigation.\\n"
        user_msg += f"Look for: phishing, suspicious attachments, inappropriate content, financial requests.\\n\\n"
        user_msg += f"Emails ({len(emails)} total):\\n{emails_str}\\n"

        response = await self.call_nim(user_msg, context, skip_evidence=True)'''
    },
    # ── Agent 19: Image Forensics ──
    "communication/image_forensics.py": {
        "old": '''    async def run(self, context: AgentContext) -> AgentFinding:
        images = context.get_file("photos_exif.json") or "[]"
        if isinstance(images, dict):
            images = json.dumps(images, default=str)

        user_msg = f"Analyze images for concerning content:\\n\\n"
        user_msg += f"Image metadata:\\n{images[:4000]}\\n"

        response = await self.call_nim(user_msg, context)''',
        "new": '''    async def run(self, context: AgentContext) -> AgentFinding:
        images = context.get_file("photos.json") or context.get_file("photos_exif.json") or []
        if isinstance(images, dict):
            images = images.get("photos", images.get("images", [images]))
        if not isinstance(images, list):
            images = [images] if images else []
        images_str = json.dumps(images, default=str)[:4000]

        user_msg = f"Analyze image metadata for concerning content.\\n"
        user_msg += f"Look for: inappropriate filenames, GPS locations, timestamps, camera info.\\n\\n"
        user_msg += f"Images ({len(images)} total):\\n{images_str}\\n"

        response = await self.call_nim(user_msg, context, skip_evidence=True)'''
    },
    # ── Agent 20: OCR ──
    "communication/ocr.py": {
        "old": '''    async def run(self, context: AgentContext) -> AgentFinding:
        ocr_results = context.get_file("photos_exif.json") or "[]"
        if isinstance(ocr_results, dict):
            ocr_results = json.dumps(ocr_results, default=str)

        user_msg = f"Analyze extracted text from images:\\n\\n"
        user_msg += f"OCR Results:\\n{ocr_results[:4000]}\\n"

        response = await self.call_nim(user_msg, context)''',
        "new": '''    async def run(self, context: AgentContext) -> AgentFinding:
        images = context.get_file("photos.json") or context.get_file("photos_exif.json") or []
        if isinstance(images, dict):
            images = images.get("photos", [images])
        if not isinstance(images, list):
            images = [images] if images else []
        images_str = json.dumps(images, default=str)[:4000]

        user_msg = f"Analyze image metadata for text content (OCR) in a child protection investigation.\\n"
        user_msg += f"Look for: text in screenshots, messages in images, document photos.\\n\\n"
        user_msg += f"Image Data ({len(images)} items):\\n{images_str}\\n"

        response = await self.call_nim(user_msg, context, skip_evidence=True)'''
    },
    # ── Agent 21: Video Intel ──
    "communication/video_intel.py": {
        "old": '''    async def run(self, context: AgentContext) -> AgentFinding:
        videos = context.get_file("photos_exif.json") or "[]"
        if isinstance(videos, dict):
            videos = json.dumps(videos, default=str)

        user_msg = f"Analyze videos for concerning content:\\n\\n"
        user_msg += f"Video metadata:\\n{videos[:4000]}\\n"

        response = await self.call_nim(user_msg, context)''',
        "new": '''    async def run(self, context: AgentContext) -> AgentFinding:
        images = context.get_file("photos.json") or context.get_file("photos_exif.json") or []
        if isinstance(images, dict):
            images = images.get("photos", [images])
        if not isinstance(images, list):
            images = [images] if images else []
        images_str = json.dumps(images, default=str)[:4000]

        user_msg = f"Analyze media files for concerning content in a child protection investigation.\\n"
        user_msg += f"Look for: video files, suspicious media, inappropriate content indicators.\\n\\n"
        user_msg += f"Media Data ({len(images)} items):\\n{images_str}\\n"

        response = await self.call_nim(user_msg, context, skip_evidence=True)'''
    },
    # ── Agent 22: Audio Transcription ──
    "communication/audio_transcription.py": {
        "old": '''    async def run(self, context: AgentContext) -> AgentFinding:
        audio_files = context.get_file("voice_notes.json") or "[]"
        if isinstance(audio_files, dict):
            audio_files = json.dumps(audio_files, default=str)

        user_msg = f"Analyze audio files:\\n\\n"
        user_msg += f"Audio files:\\n{audio_files[:4000]}\\n"

        response = await self.call_nim(user_msg, context)''',
        "new": '''    async def run(self, context: AgentContext) -> AgentFinding:
        audio = context.get_file("voice_notes.json") or context.get_file("google_assistant.json") or []
        if isinstance(audio, dict):
            audio = audio.get("voice_notes", audio.get("recordings", [audio]))
        if not isinstance(audio, list):
            audio = [audio] if audio else []
        audio_str = json.dumps(audio, default=str)[:4000]

        user_msg = f"Analyze audio/voice data for evidence in a child protection investigation.\\n"
        user_msg += f"Look for: voice commands, recordings, suspicious audio content.\\n\\n"
        user_msg += f"Audio Data ({len(audio)} items):\\n{audio_str}\\n"

        response = await self.call_nim(user_msg, context, skip_evidence=True)'''
    },
    # ── Agent 23: Speaker Analysis ──
    "communication/speaker_analysis.py": {
        "old": '''    async def run(self, context: AgentContext) -> AgentFinding:
        speaker_data = context.get_file("voice_notes.json") or "[]"
        if isinstance(speaker_data, dict):
            speaker_data = json.dumps(speaker_data, default=str)

        user_msg = f"Analyze speaker patterns:\\n\\n"
        user_msg += f"Speaker data:\\n{speaker_data[:4000]}\\n"

        response = await self.call_nim(user_msg, context)''',
        "new": '''    async def run(self, context: AgentContext) -> AgentFinding:
        audio = context.get_file("voice_notes.json") or []
        if isinstance(audio, dict):
            audio = audio.get("voice_notes", [audio])
        if not isinstance(audio, list):
            audio = [audio] if audio else []
        audio_str = json.dumps(audio, default=str)[:4000]

        user_msg = f"Analyze speaker patterns in audio recordings.\\n"
        user_msg += f"Identify speakers, detect voice changes, analyze tone.\\n\\n"
        user_msg += f"Audio Data ({len(audio)} items):\\n{audio_str}\\n"

        response = await self.call_nim(user_msg, context, skip_evidence=True)'''
    },
    # ── Agent 24: Synthetic Detector ──
    "communication/synthetic_detector.py": {
        "old": '''    async def run(self, context: AgentContext) -> AgentFinding:
        media = context.get_file("photos_exif.json") or "[]"
        if isinstance(media, dict):
            media = json.dumps(media, default=str)

        user_msg = f"Analyze media for synthetic content:\\n\\n"
        user_msg += f"Media files:\\n{media[:4000]}\\n"

        response = await self.call_nim(user_msg, context)''',
        "new": '''    async def run(self, context: AgentContext) -> AgentFinding:
        media = context.get_file("photos.json") or context.get_file("photos_exif.json") or []
        if isinstance(media, dict):
            media = media.get("photos", [media])
        if not isinstance(media, list):
            media = [media] if media else []
        media_str = json.dumps(media, default=str)[:4000]

        user_msg = f"Analyze media metadata for indicators of synthetic/deepfake content.\\n"
        user_msg += f"Look for: editing software traces, unusual metadata, AI generation markers.\\n\\n"
        user_msg += f"Media Files ({len(media)} items):\\n{media_str}\\n"

        response = await self.call_nim(user_msg, context, skip_evidence=True)'''
    },
    # ── Agent 25: Browser Intel ──
    "communication/browser.py": {
        "old": '''    async def run(self, context: AgentContext) -> AgentFinding:
        browser = context.get_file("browser_history.json") or "[]"
        if isinstance(browser, dict):
            browser = json.dumps(browser, default=str)

        user_msg = f"Analyze browsing history:\\n\\n"
        user_msg += f"Browser History:\\n{browser[:4000]}\\n"

        response = await self.call_nim(user_msg, context)''',
        "new": '''    async def run(self, context: AgentContext) -> AgentFinding:
        browser = context.get_file("browser_history.json") or []
        if isinstance(browser, dict):
            browser = browser.get("browser_history", browser.get("history", [browser]))
        if not isinstance(browser, list):
            browser = [browser] if browser else []
        browser_str = json.dumps(browser, default=str)[:4000]

        user_msg = f"Analyze browsing history for concerning web activity in a child protection case.\\n"
        user_msg += f"Look for: inappropriate sites, social media, dating sites, VPN usage, dark web.\\n\\n"
        user_msg += f"Browser History ({len(browser)} entries):\\n{browser_str}\\n"

        response = await self.call_nim(user_msg, context, skip_evidence=True)'''
    },
    # ── Agent 26: Search Intent ──
    "communication/search_intent.py": {
        "old": '''    async def run(self, context: AgentContext) -> AgentFinding:
        searches = context.get_file("browser_history.json") or "[]"
        if isinstance(searches, dict):
            searches = json.dumps(searches, default=str)

        user_msg = f"Analyze search queries for concerning intent:\\n\\n"
        user_msg += f"Searches:\\n{searches[:4000]}\\n"

        response = await self.call_nim(user_msg, context)''',
        "new": '''    async def run(self, context: AgentContext) -> AgentFinding:
        browser = context.get_file("browser_history.json") or []
        if isinstance(browser, dict):
            browser = browser.get("browser_history", browser.get("history", [browser]))
        if not isinstance(browser, list):
            browser = [browser] if browser else []
        browser_str = json.dumps(browser, default=str)[:4000]

        user_msg = f"Analyze search queries and browsing for concerning intent.\\n"
        user_msg += f"Look for: inappropriate search terms, suspicious queries, grooming-related searches.\\n\\n"
        user_msg += f"Browser/Search Data ({len(browser)} entries):\\n{browser_str}\\n"

        response = await self.call_nim(user_msg, context, skip_evidence=True)'''
    },
    # ── Agent 27: Location Intel ──
    "communication/location_intel.py": {
        "old": '''    async def run(self, context: AgentContext) -> AgentFinding:
        location = context.get_file("location_history.json") or "[]"
        if isinstance(location, dict):
            location = json.dumps(location, default=str)

        user_msg = f"Analyze location data:\\n\\n"
        user_msg += f"GPS History:\\n{location[:4000]}\\n"

        response = await self.call_nim(user_msg, context)''',
        "new": '''    async def run(self, context: AgentContext) -> AgentFinding:
        loc_services = context.get_file("location_services.json") or {}
        wifi_scan = context.get_file("wifi_scan.json") or []
        cell_info = context.get_file("cell_info.json") or {}
        if isinstance(wifi_scan, dict):
            wifi_scan = [wifi_scan]

        loc_str = json.dumps(loc_services, default=str)[:1500]
        wifi_str = json.dumps(wifi_scan, default=str)[:1500]
        cell_str = json.dumps(cell_info, default=str)[:1000]

        user_msg = f"Analyze location data for a child protection investigation.\\n"
        user_msg += f"Look for: unusual locations, GPS tracking, meetup locations, school/home patterns.\\n\\n"
        user_msg += f"Location Services:\\n{loc_str}\\n\\n"
        user_msg += f"WiFi Scans ({len(wifi_scan)} networks):\\n{wifi_str}\\n\\n"
        user_msg += f"Cell Info:\\n{cell_str}\\n"

        response = await self.call_nim(user_msg, context, skip_evidence=True)'''
    },
    # ── Agent 28: Activity Patterns ──
    "communication/activity_patterns.py": {
        "old": '''    async def run(self, context: AgentContext) -> AgentFinding:
        manifest = context.get_file("manifest.json") or "{}"
        file_data = context.get_file("file_listing.json") or "{}"
        if isinstance(manifest, dict):
            manifest = json.dumps(manifest, default=str)
        if isinstance(file_data, dict):
            file_data = json.dumps(file_data, default=str)

        user_msg = f"Analyze activity patterns:\\n\\n"
        user_msg += f"Device Info:\\n{manifest[:2000]}\\n\\n"
        user_msg += f"File System:\\n{file_data[:2000]}\\n"

        response = await self.call_nim(user_msg, context)''',
        "new": '''    async def run(self, context: AgentContext) -> AgentFinding:
        logcat = context.get_file("logcat.txt") or {}
        event_log = context.get_file("event_log.txt") or {}
        if isinstance(logcat, dict):
            logcat = logcat.get("log", str(logcat))
        if isinstance(event_log, dict):
            event_log = event_log.get("log", str(event_log))

        user_msg = f"Analyze device activity patterns from logs.\\n"
        user_msg += f"Look for: unusual app usage, time patterns, background activity.\\n\\n"
        user_msg += f"Logcat (first 3000 chars):\\n{str(logcat)[:3000]}\\n\\n"
        user_msg += f"Event Log (first 2000 chars):\\n{str(event_log)[:2000]}\\n"

        response = await self.call_nim(user_msg, context, skip_evidence=True)'''
    },
    # ── Agent 38: Security Analysis ──
    "security/security_analysis.py": {
        "old": None,  # Will check separately
        "new": None
    },
    # ── Agent 39: Network Forensics ──
    "security/network_forensics.py": {
        "old": '''    async def run(self, context: AgentContext) -> AgentFinding:
        network = context.get_file("network_info.json") or "{}"
        if isinstance(network, dict):
            network = json.dumps(network, default=str)

        user_msg = f"Analyze network activity:\\n\\n"
        user_msg += f"Network:\\n{network[:4000]}\\n"

        response = await self.call_nim(user_msg, context)''',
        "new": '''    async def run(self, context: AgentContext) -> AgentFinding:
        connectivity = context.get_file("connectivity.json") or {}
        wifi_info = context.get_file("wifi_info.json") or {}
        bluetooth = context.get_file("bluetooth_info.json") or {}
        proc_net = context.get_file("proc_net.json") or {}
        net_usage = context.get_file("network_usage.json") or {}

        user_msg = f"Analyze network activity for a child protection investigation.\\n"
        user_msg += f"Look for: VPN usage, suspicious connections, data exfil, unknown networks.\\n\\n"
        user_msg += f"Connectivity:\\n{json.dumps(connectivity, default=str)[:1000]}\\n\\n"
        user_msg += f"WiFi Info:\\n{json.dumps(wifi_info, default=str)[:1000]}\\n\\n"
        user_msg += f"Bluetooth:\\n{json.dumps(bluetooth, default=str)[:1000]}\\n\\n"
        user_msg += f"Network Usage:\\n{json.dumps(net_usage, default=str)[:1000]}\\n"

        response = await self.call_nim(user_msg, context, skip_evidence=True)'''
    },
    # ── Agent 40: App Behavior ──
    "security/system_logs.py": {
        "old": '''    async def run(self, context: AgentContext) -> AgentFinding:
        app_data = context.get_file("installed_apps.json") or "[]"
        network_data = context.get_file("network_info.json") or "[]"
        if isinstance(app_data, dict):
            app_data = json.dumps(app_data, default=str)
        if isinstance(network_data, dict):
            network_data = json.dumps(network_data, default=str)

        user_msg = f"Analyze app behavior patterns:\\n\\n"
        user_msg += f"App Data:\\n{app_data[:2000]}\\n\\n"
        user_msg += f"Network Data:\\n{network_data[:2000]}\\n"

        response = await self.call_nim(user_msg, context)''',
        "new": '''    async def run(self, context: AgentContext) -> AgentFinding:
        app_data = context.get_file("installed_apps.json") or []
        if isinstance(app_data, dict):
            app_data = app_data.get("installed_apps", [app_data])
        if not isinstance(app_data, list):
            app_data = [app_data] if app_data else []
        connectivity = context.get_file("connectivity.json") or {}
        wifi_info = context.get_file("wifi_info.json") or {}

        user_msg = f"Analyze app behavior patterns for suspicious activity.\\n"
        user_msg += f"Look for: apps with excessive permissions, background data usage, suspicious network activity.\\n\\n"
        user_msg += f"Installed Apps ({len(app_data)} total):\\n{json.dumps(app_data, default=str)[:2000]}\\n\\n"
        user_msg += f"Network State:\\n{json.dumps(connectivity, default=str)[:1000]}\\n"

        response = await self.call_nim(user_msg, context, skip_evidence=True)'''
    },
    # ── Agent 41: Financial Forensics ──
    "security/financial_forensics.py": {
        "old": '''    async def run(self, context: AgentContext) -> AgentFinding:
        transactions = context.get_file("financial_transactions.json") or "[]"
        if isinstance(transactions, dict):
            transactions = json.dumps(transactions, default=str)

        user_msg = f"Analyze financial transactions for evidence of exploitation, payments, or suspicious activity:\\n\\n"
        user_msg += f"Transactions:\\n{transactions[:4000]}\\n"

        response = await self.call_nim(user_msg, context)''',
        "new": '''    async def run(self, context: AgentContext) -> AgentFinding:
        fin_data = context.get_file("summary.json") or context.get_file("financial_transactions.json") or {}
        if isinstance(fin_data, dict) and "total_transactions" in fin_data:
            fin_str = json.dumps(fin_data, default=str)
        elif isinstance(fin_data, list):
            fin_str = json.dumps(fin_data, default=str)
        else:
            fin_str = json.dumps(fin_data, default=str)

        user_msg = f"Analyze financial data for evidence of exploitation or suspicious payments.\\n"
        user_msg += f"Look for: unusual transactions, gift card purchases, money transfers, financial exploitation.\\n\\n"
        user_msg += f"Financial Data:\\n{fin_str[:4000]}\\n"

        response = await self.call_nim(user_msg, context, skip_evidence=True)'''
    },
    # ── Agent 42: Deleted Evidence ──
    "security/deleted_evidence.py": {
        "old": '''    async def run(self, context: AgentContext) -> AgentFinding:
        file_data = context.get_file("file_listing.json") or "[]"
        if isinstance(file_data, dict):
            recovered = json.dumps(file_data.get("deleted_files", []), default=str)
        else:
            recovered = json.dumps(file_data, default=str) if not isinstance(file_data, str) else file_data

        user_msg = f"Analyze recovered deleted data:\\n\\n"
        user_msg += f"Recovered:\\n{recovered[:4000]}\\n"

        response = await self.call_nim(user_msg, context)''',
        "new": '''    async def run(self, context: AgentContext) -> AgentFinding:
        manifest = context.get_file("manifest.json") or {}
        file_data = context.get_file("file_listing.json") or {}
        deleted = []
        if isinstance(file_data, dict):
            deleted = file_data.get("deleted_files", [])
        if isinstance(manifest, dict) and "files" in manifest:
            deleted = deleted or manifest.get("files", [])[:5]

        user_msg = f"Analyze deleted/recovered evidence in a child protection investigation.\\n"
        user_msg += f"Look for: recently deleted files, hidden partitions, file recovery artifacts.\\n\\n"
        user_msg += f"Deleted/Recovered Files ({len(deleted)} items):\\n{json.dumps(deleted, default=str)[:4000]}\\n"

        response = await self.call_nim(user_msg, context, skip_evidence=True)'''
    },
    # ── Agent 43: APK Analysis ──
    "security/apk_analysis.py": {
        "old": '''    async def run(self, context: AgentContext) -> AgentFinding:
        apks = context.get_file("installed_apps.json") or "[]"
        if isinstance(apks, dict):
            apks = json.dumps(apks, default=str)

        user_msg = f"Analyze APK files for suspicious apps:\\n\\n"
        user_msg += f"APKs:\\n{apks[:4000]}\\n"

        response = await self.call_nim(user_msg, context)''',
        "new": '''    async def run(self, context: AgentContext) -> AgentFinding:
        apps = context.get_file("installed_apps.json") or []
        if isinstance(apps, dict):
            apps = apps.get("installed_apps", [apps])
        if not isinstance(apps, list):
            apps = [apps] if apps else []
        apps_str = json.dumps(apps, default=str)[:4000]

        user_msg = f"Analyze installed APKs for spyware, stalkerware, or malicious apps.\\n"
        user_msg += f"Look for: apps with excessive permissions, known stalkerware packages, fake apps, VPNs.\\n\\n"
        user_msg += f"Installed Apps ({len(apps)} total):\\n{apps_str}\\n"

        response = await self.call_nim(user_msg, context, skip_evidence=True)'''
    },
    # ── Agent 44: Voice Assistant ──
    "communication/voice_assistant.py": {
        "old": '''    async def run(self, context: AgentContext) -> AgentFinding:
        voice_data = context.get_file("voice_notes.json") or "[]"
        if isinstance(voice_data, dict):
            voice_data = json.dumps(voice_data, default=str)

        user_msg = f"Analyze voice assistant data:\\n\\n"
        user_msg += f"Voice Commands:\\n{voice_data[:4000]}\\n"

        response = await self.call_nim(user_msg, context)''',
        "new": '''    async def run(self, context: AgentContext) -> AgentFinding:
        voice = context.get_file("google_assistant.json") or context.get_file("voice_notes.json") or {}
        if isinstance(voice, dict):
            voice_str = json.dumps(voice, default=str)[:3000]
        elif isinstance(voice, list):
            voice_str = json.dumps(voice, default=str)[:3000]
        else:
            voice_str = str(voice)[:3000]

        user_msg = f"Analyze voice assistant data for evidence.\\n"
        user_msg += f"Look for: voice commands, recorded conversations, smart home data.\\n\\n"
        user_msg += f"Voice Assistant Data:\\n{voice_str}\\n"

        response = await self.call_nim(user_msg, context, skip_evidence=True)'''
    },
}

# Security agents that need separate handling
SECURITY_FIXES = {
    "security/security_analysis.py": {
        "old_run": None,  # Will match on content
        "new_run": '''    async def run(self, context: AgentContext) -> AgentFinding:
        security = context.get_file("security_settings.json") or {}
        info = context.get_file("info.json") or {}
        connectivity = context.get_file("connectivity.json") or {}

        user_msg = f"Perform comprehensive security analysis for a child protection investigation.\\n"
        user_msg += f"Check: root status, USB debugging, encryption, network security, app permissions.\\n\\n"
        user_msg += f"Security Settings:\\n{json.dumps(security, default=str)[:2000]}\\n\\n"
        user_msg += f"Device Info:\\n{json.dumps(info, default=str)[:1500]}\\n\\n"
        user_msg += f"Network:\\n{json.dumps(connectivity, default=str)[:1000]}\\n"

        response = await self.call_nim(user_msg, context, skip_evidence=True)'''
    },
}


def apply_fixes():
    applied = 0
    for rel_path, fix in FIXES.items():
        if fix["old"] is None:
            continue
        full_path = os.path.join(AGENT_DIR, rel_path)
        if not os.path.exists(full_path):
            print(f"SKIP (not found): {rel_path}")
            continue
        with open(full_path, "r", encoding="utf-8") as f:
            content = f.read()
        if fix["old"] not in content:
            print(f"SKIP (old block not found): {rel_path}")
            continue
        content = content.replace(fix["old"], fix["new"])
        with open(full_path, "w", encoding="utf-8") as f:
            f.write(content)
        print(f"FIXED: {rel_path}")
        applied += 1

    # Fix security/security_analysis.py separately
    for rel_path, fix in SECURITY_FIXES.items():
        full_path = os.path.join(AGENT_DIR, rel_path)
        if not os.path.exists(full_path):
            print(f"SKIP (not found): {rel_path}")
            continue
        with open(full_path, "r", encoding="utf-8") as f:
            content = f.read()
        # Find and replace the run method
        import re
        pattern = r'    async def run\(self, context: AgentContext\) -> AgentFinding:.*?(?=\n    async def|\n    def|\nclass |\Z)'
        match = re.search(pattern, content, re.DOTALL)
        if match:
            content = content[:match.start()] + fix["new_run"] + content[match.end():]
            with open(full_path, "w", encoding="utf-8") as f:
                f.write(content)
            print(f"FIXED: {rel_path}")
            applied += 1
        else:
            print(f"SKIP (run method not found): {rel_path}")

    print(f"\nTotal applied: {applied}")


if __name__ == "__main__":
    apply_fixes()
