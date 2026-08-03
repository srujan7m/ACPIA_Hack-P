"""Deep inspection of all findings to understand the outcomes"""
import asyncio
from motor.motor_asyncio import AsyncIOMotorClient
import json

async def check():
    client = AsyncIOMotorClient(
        "mongodb+srv://12vsatish1_db_user:1sq0PWjsxUcFt6YP@cluster0.1ebab52.mongodb.net/",
        tlsAllowInvalidCertificates=True, tlsAllowInvalidHostnames=True,
    )
    # Use the latest investigation
    db = client["investigation_INV-422298AE005F"]
    
    # Get all findings from index
    idx = db["findings_index"]
    docs = await idx.find().sort("agent_id", 1).to_list(50)
    
    print(f"Total findings in index: {len(docs)}")
    print()
    
    for doc in docs:
        aid = doc.get("agent_id")
        col_name = None
        # Map agent_id to collection name
        mapping = {
            7: "device_profile", 8: "app_intel", 9: "file_system", 10: "metadata_forensics",
            11: "hash_integrity", 12: "sms_intel", 13: "call_intel", 14: "contacts_intel",
            15: "messaging_apps", 16: "conversation", 17: "language", 18: "email_intel",
            19: "image_forensics", 20: "ocr", 21: "video_intel", 22: "audio_transcription",
            23: "speaker_analysis", 24: "synthetic_detector", 25: "browser", 26: "search_intent",
            27: "location_intel", 28: "activity_patterns", 29: "entity_extraction",
            30: "entity_resolution", 31: "relationship_graph", 32: "cross_correlation",
            33: "timeline", 34: "anomaly_detection", 35: "risk_assessment",
            36: "investigation_gaps", 37: "report_generator", 38: "security_analysis",
            39: "network_forensics", 40: "system_logs", 42: "deleted_evidence",
            43: "apk_analysis", 44: "voice_assistant", 45: "data_requests",
        }
        col_name = mapping.get(aid, f"agent_{aid}")
        col = db[col_name]
        full_doc = await col.find_one({"finding_id": doc.get("finding_id")})
        
        title = doc.get("title", "?")
        conf = doc.get("confidence", 0)
        
        # Get actual data content
        if full_doc:
            data = full_doc.get("data", {})
            # Check for non-empty meaningful data
            non_empty = {}
            for k, v in data.items():
                if v and v != 0 and v != [] and v != {} and v != "none" and k != "confidence":
                    if isinstance(v, str) and len(v) > 100:
                        non_empty[k] = v[:150] + "..."
                    elif isinstance(v, (list, dict)):
                        non_empty[k] = f"({type(v).__name__}, len={len(v) if isinstance(v, list) else len(v.keys())})"
                    else:
                        non_empty[k] = v
            
            has_data = len(non_empty) > 0
            status = "HAS DATA" if has_data else "EMPTY"
            print(f"Agent {aid:>2} [{status:>8}] conf={conf:.0%} | {title}")
            if has_data:
                for k, v in list(non_empty.items())[:3]:
                    print(f"           {k}: {v}")
        else:
            print(f"Agent {aid:>2} [NO DOC ] conf={conf:.0%} | {title}")
    
    client.close()

asyncio.run(check())
