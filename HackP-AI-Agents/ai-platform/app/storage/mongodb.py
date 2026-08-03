"""
MongoDB Storage — Agent findings (per-agent collections)
"""

from motor.motor_asyncio import AsyncIOMotorClient
from bson import ObjectId
from typing import Optional, List, Dict
from datetime import datetime, timezone
from app.config import Settings
from app.nim.evidence_map import AGENT_EVIDENCE_MAP


def _sanitize(doc):
    """Convert ObjectId to string for JSON serialization."""
    if doc is None:
        return None
    if isinstance(doc, list):
        return [_sanitize(d) for d in doc]
    if isinstance(doc, dict):
        result = {}
        for k, v in doc.items():
            if isinstance(v, ObjectId):
                result[k] = str(v)
            elif isinstance(v, datetime):
                result[k] = v.isoformat()
            else:
                result[k] = v
        return result
    return doc


# Agent ID → Collection name mapping
AGENT_COLLECTIONS = {
    7: "device_profile", 8: "app_intel", 9: "file_system",
    10: "metadata_forensics", 11: "hash_integrity", 12: "sms_intel",
    13: "call_intel", 14: "contacts_intel", 15: "messaging_apps",
    16: "conversation", 17: "language", 18: "email_intel",
    19: "image_forensics", 20: "ocr", 21: "video_intel",
    22: "audio_transcription", 23: "speaker_analysis", 24: "synthetic_detector",
    25: "browser", 26: "search_intent", 27: "location_intel",
    28: "activity_patterns", 29: "entity_extraction", 30: "entity_resolution",
    31: "relationship_graph", 32: "cross_correlation", 33: "timeline",
    34: "anomaly_detection", 35: "risk_assessment", 36: "investigation_gaps",
    37: "report_generator", 38: "security_analysis", 39: "network_forensics",
    40: "system_logs", 41: "financial_forensics", 42: "deleted_evidence",
    43: "apk_analysis", 44: "voice_assistant", 45: "data_requests",
}


class MongoStorage:
    def __init__(self, settings: Settings):
        self.settings = settings
        self.client: Optional[AsyncIOMotorClient] = None
        self.db = None

    async def connect(self):
        self.client = AsyncIOMotorClient(
            self.settings.MONGO_URI,
            tlsAllowInvalidCertificates=True,
            tlsAllowInvalidHostnames=True,
        )
        self.db = self.client[self.settings.MONGO_DB]
        # Verify connection
        await self.client.admin.command("ping")

    async def disconnect(self):
        if self.client:
            self.client.close()

    def _get_db(self, investigation_id: str):
        """Get the shared database (all investigations use one DB)."""
        return self.client[self.settings.MONGO_DB]

    def _get_collection(self, investigation_id: str, agent_id: int):
        """Get collection for a specific agent in an investigation (prefixed)."""
        db = self._get_db(investigation_id)
        collection_name = AGENT_COLLECTIONS.get(agent_id, f"agent_{agent_id}")
        return db[f"{investigation_id}__{collection_name}"]

    async def save_finding(self, investigation_id: str, finding: Dict):
        """Save a finding to the appropriate agent collection."""
        collection = self._get_collection(investigation_id, finding["agent_id"])

        # Auto-fill empty fields from evidence map
        agent_id = finding.get("agent_id", 0)
        if not finding.get("evidence_ids"):
            finding["evidence_ids"] = AGENT_EVIDENCE_MAP.get(agent_id, [])
        if not finding.get("source_paths"):
            finding["source_paths"] = AGENT_EVIDENCE_MAP.get(agent_id, [])
        if not finding.get("description"):
            finding["description"] = "%s analysis (%s): %s" % (
                finding.get("agent_name", ""),
                finding.get("finding_type", ""),
                finding.get("title", ""),
            )
        if not finding.get("limitations"):
            confidence = finding.get("confidence", 0)
            if confidence < 0.5:
                finding["limitations"] = "Low confidence"
            elif confidence < 0.7:
                finding["limitations"] = "Medium confidence"

        # Add metadata
        finding["created_at"] = datetime.now(timezone.utc).isoformat()
        finding["investigation_id"] = investigation_id

        result = await collection.insert_one(finding)
        finding["_id"] = str(result.inserted_id)

        # Also store in findings index collection (with full data for fast listing)
        index_collection = self._get_db(investigation_id)[f"{investigation_id}__findings_index"]
        await index_collection.insert_one({
            "finding_id": finding.get("finding_id", str(result.inserted_id)),
            "agent_id": finding["agent_id"],
            "agent_name": finding.get("agent_name", ""),
            "finding_type": finding.get("finding_type", ""),
            "title": finding.get("title", ""),
            "description": finding.get("description", ""),
            "confidence": finding.get("confidence", 0.0),
            "data": finding.get("data", {}),
            "evidence_ids": finding.get("evidence_ids", []),
            "source_paths": finding.get("source_paths", []),
            "cross_references": finding.get("cross_references", []),
            "limitations": finding.get("limitations", ""),
            "model_version": finding.get("model_version", ""),
            "method": finding.get("method", ""),
            "created_at": finding["created_at"],
            "investigation_id": investigation_id,
        })

        return finding

    async def get_findings(
        self,
        investigation_id: str,
        agent_id: int = None,
        finding_type: str = None,
        limit: int = 100,
    ) -> List[Dict]:
        """Get findings, optionally filtered by agent_id or type."""
        db = self._get_db(investigation_id)

        if agent_id:
            collection = db[f"{investigation_id}__{AGENT_COLLECTIONS.get(agent_id, f'agent_{agent_id}')}"]
            query = {}
            if finding_type:
                query["finding_type"] = finding_type
            cursor = collection.find(query).sort("created_at", -1).limit(limit)
            return _sanitize(await cursor.to_list(length=limit))
        else:
            # Query the index collection
            collection = db[f"{investigation_id}__findings_index"]
            query = {}
            if finding_type:
                query["finding_type"] = finding_type
            cursor = collection.find(query).sort("created_at", -1).limit(limit)
            return _sanitize(await cursor.to_list(length=limit))

    async def get_finding(self, investigation_id: str, finding_id: str) -> Optional[Dict]:
        """Get a specific finding by ID."""
        db = self._get_db(investigation_id)
        collection = db[f"{investigation_id}__findings_index"]
        doc = await collection.find_one({"finding_id": finding_id})
        if not doc:
            return None

        # Get full finding from agent collection
        agent_id = doc["agent_id"]
        col_name = AGENT_COLLECTIONS.get(agent_id, f"agent_{agent_id}")
        agent_collection = db[f"{investigation_id}__{col_name}"]
        return _sanitize(await agent_collection.find_one({"finding_id": finding_id}))

    async def get_partial_findings(self, investigation_id: str, agent_id: int) -> List[Dict]:
        """Get partial findings from a still-running agent."""
        collection = self._get_collection(investigation_id, agent_id)
        cursor = collection.find({}).sort("created_at", -1).limit(50)
        return _sanitize(await cursor.to_list(length=50))

    async def update_finding(self, investigation_id: str, finding_id: str, updates: Dict) -> Optional[Dict]:
        """Update a finding in both the index and the backing agent collection."""
        db = self._get_db(investigation_id)
        index_collection = db[f"{investigation_id}__findings_index"]
        doc = await index_collection.find_one({"finding_id": finding_id})
        if not doc:
            return None

        await index_collection.update_one({"finding_id": finding_id}, {"$set": updates})

        agent_id = doc["agent_id"]
        col_name = AGENT_COLLECTIONS.get(agent_id, f"agent_{agent_id}")
        agent_collection = db[f"{investigation_id}__{col_name}"]
        await agent_collection.update_one({"finding_id": finding_id}, {"$set": updates})

        return await self.get_finding(investigation_id, finding_id)

    async def delete_investigation(self, investigation_id: str):
        """Drop all Mongo collections associated with an investigation."""
        db = self._get_db(investigation_id)
        collection_names = await db.list_collection_names()
        for name in collection_names:
            if name.startswith(f"{investigation_id}__"):
                await db[name].drop()
