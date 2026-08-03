"""
API Router - REST endpoints for investigations, workspace state, and pipeline operations.
"""

import asyncio
import json
import re
import uuid
from datetime import datetime, timezone
from typing import Dict, List, Optional

from fastapi import APIRouter, File, HTTPException, Path, Query, Request, UploadFile

from app.models.schemas import (
    BoardNoteCreate,
    ExternalRequestCreate,
    ExternalRequestUpdate,
    FindingValidationPayload,
    InvestigationCreate,
    InvestigationUpdate,
    ReportPayload,
)

api_router = APIRouter()

INV_ID_PATTERN = re.compile(r"^INV-[A-F0-9]{12}$")
VALID_AGENT_IDS = set(range(1, 46))

DEFAULT_WORKSPACE_STATE = {
    "external_requests": [],
    "board_notes": [],
    "board_history": [],
    "report": None,
}


def _now_iso() -> str:
    return datetime.now(timezone.utc).isoformat()


def _risk_level(score: int) -> str:
    if score >= 90:
        return "emergency"
    if score >= 75:
        return "critical"
    if score >= 60:
        return "high"
    if score >= 35:
        return "medium"
    if score > 0:
        return "low"
    return "none"


def _workspace_state(raw: Optional[Dict]) -> Dict:
    state = {**DEFAULT_WORKSPACE_STATE}
    if raw:
        state.update(raw)
    for key, default_value in DEFAULT_WORKSPACE_STATE.items():
        state.setdefault(key, default_value if not isinstance(default_value, list) else list(default_value))
    return state


def _report_from_findings(inv_id: str, findings: List[Dict], investigation: Dict) -> Dict:
    top_findings = findings[:9]
    sections = []
    chunks = [
        ("Executive Summary", top_findings[:3]),
        ("Evidence Analysis", top_findings[3:6]),
        ("Key Findings", top_findings[6:9]),
    ]
    for index, (title, section_findings) in enumerate(chunks, 1):
        if not section_findings:
            continue
        content = " ".join(
            f"{finding.get('title', 'Untitled')}: {finding.get('description', '')}".strip()
            for finding in section_findings
        )
        sections.append(
            {
                "id": f"section-{index}",
                "title": title,
                "content": content,
                "finding_ids": [finding.get("finding_id", "") for finding in section_findings if finding.get("finding_id")],
                "authored_by": "ai",
            }
        )

    validated = sum(1 for finding in findings if finding.get("validation"))
    report = {
        "id": f"RPT-{inv_id}-001",
        "investigation_id": inv_id,
        "version": 1,
        "status": "draft",
        "sections": sections,
        "metrics": {
            "evidence_coverage": min(1.0, len(findings) / 12) if findings else 0.0,
            "citation_completeness": min(1.0, sum(1 for f in findings if f.get("source_paths")) / max(len(findings), 1)),
            "validated_findings_pct": validated / max(len(findings), 1),
            "human_approval_rate": 0.0,
            "outstanding_questions": max(0, 3 - min(3, validated)),
            "timeline_completeness": min(1.0, sum(1 for f in findings if "timeline" in str(f.get("finding_type", "")).lower()) / 3),
            "relationship_validation_rate": min(
                1.0,
                sum(1 for f in findings if f.get("cross_references")) / max(len(findings), 1),
            ),
        },
        "approved_by": None,
        "approved_at": None,
        "generated_at": _now_iso(),
        "source_title": investigation.get("title", ""),
    }
    return report


def _board_suggestions(findings: List[Dict]) -> List[Dict]:
    zone_map = {
        "communication": "Communication Network",
        "financial": "Financial Activity",
        "location": "Location Analysis",
        "media": "Media Evidence",
        "relationship": "Known Associates",
        "entity": "Known Associates",
        "browser": "Online Activity",
        "device": "Online Activity",
        "risk": "Online Activity",
        "anomaly": "Online Activity",
    }
    suggestions = []
    for finding in findings[:12]:
        finding_type = str(finding.get("finding_type", "anomaly")).lower()
        zone = zone_map.get(finding_type, "Online Activity")
        suggestions.append(
            {
                "id": f"suggestion-{finding.get('finding_id', uuid.uuid4().hex[:8])}",
                "zone": zone,
                "type": "timeline_conflict" if finding_type in {"timeline", "anomaly"} else "possible_duplicate",
                "what_changed": finding.get("title", "New pattern detected"),
                "why_it_matters": finding.get("description", "Relevant correlation surfaced during analysis."),
                "evidence_ids": finding.get("evidence_ids", []),
                "confidence": finding.get("confidence", 0.0),
                "potential_impact": f"Derived from {finding.get('agent_name', 'agent')} output",
                "status": "open",
            }
        )
    return suggestions


async def _get_findings_for_report(storage, inv_id: str, limit: int = 100) -> List[Dict]:
    if not storage.mongo:
        return []
    return await storage.mongo.get_findings(inv_id, limit=limit)


async def _delete_minio_prefix(storage, inv_id: str):
    files = await storage.minio.list_files(inv_id)
    for file_info in files:
        await storage.minio.delete_file(inv_id, file_info["name"])


# Investigations

@api_router.get("/investigations")
async def list_investigations(request: Request, limit: int = Query(default=50, le=200)):
    investigations = await request.app.state.storage.postgres.list_investigations(limit=limit)
    return {"investigations": investigations}


@api_router.post("/investigations")
async def create_investigation(data: InvestigationCreate, request: Request):
    storage = request.app.state.storage
    inv_id = f"INV-{uuid.uuid4().hex[:12].upper()}"
    investigation = await storage.postgres.create_investigation(
        {
            "id": inv_id,
            "title": data.title,
            "description": data.description,
            "victim_age": data.victim_age,
            "primary_language": data.primary_language,
            "suspect_count": data.suspect_count,
        }
    )
    await storage.postgres.update_workspace_state(inv_id, DEFAULT_WORKSPACE_STATE)
    return investigation


@api_router.get("/investigations/{inv_id}")
async def get_investigation(inv_id: str = Path(pattern=r"^INV-[A-F0-9]{12}$"), request: Request = None):
    investigation = await request.app.state.storage.postgres.get_investigation(inv_id)
    if not investigation:
        raise HTTPException(status_code=404, detail="Investigation not found")
    return investigation


@api_router.put("/investigations/{inv_id}")
async def update_investigation(
    data: InvestigationUpdate,
    inv_id: str = Path(pattern=r"^INV-[A-F0-9]{12}$"),
    request: Request = None,
):
    payload = {k: v for k, v in data.model_dump().items() if v is not None}
    if not payload:
        raise HTTPException(status_code=400, detail="No fields provided for update")
    storage = request.app.state.storage
    await storage.postgres.update_investigation(inv_id, payload)
    updated = await storage.postgres.get_investigation(inv_id)
    if not updated:
        raise HTTPException(status_code=404, detail="Investigation not found")
    return updated


@api_router.delete("/investigations/{inv_id}")
async def delete_investigation(inv_id: str = Path(pattern=r"^INV-[A-F0-9]{12}$"), request: Request = None):
    storage = request.app.state.storage
    investigation = await storage.postgres.get_investigation(inv_id)
    if not investigation:
        raise HTTPException(status_code=404, detail="Investigation not found")

    if storage.mongo:
        await storage.mongo.delete_investigation(inv_id)
    if storage.neo4j and storage.neo4j.driver:
        await storage.neo4j.query_cypher(
            "MATCH (n) WHERE n.investigation_id = $inv_id DETACH DELETE n",
            {"inv_id": inv_id},
        )
    if storage.redis and storage.redis.client:
        await storage.redis.client.delete(f"pipeline:{inv_id}:progress")
    await _delete_minio_prefix(storage, inv_id)
    await storage.postgres.delete_investigation(inv_id)
    return {"deleted": True, "investigation_id": inv_id}


@api_router.post("/investigations/{inv_id}/run")
async def run_pipeline(inv_id: str = Path(pattern=r"^INV-[A-F0-9]{12}$"), request: Request = None):
    asyncio.create_task(request.app.state.orchestrator.run_pipeline(inv_id))
    return {"status": "started", "investigation_id": inv_id}


# Evidence

@api_router.post("/evidence/upload")
async def upload_evidence(request: Request, file: UploadFile = File(...), inv_id: Optional[str] = Query(default=None)):
    storage = request.app.state.storage
    settings = storage.settings
    content = await file.read()
    if len(content) > settings.max_upload_size_bytes:
        raise HTTPException(
            status_code=413,
            detail=f"File too large. Maximum size: {settings.MAX_UPLOAD_SIZE_MB}MB",
        )

    if inv_id and INV_ID_PATTERN.match(inv_id):
        existing = await storage.postgres.get_investigation(inv_id)
        if not existing:
            raise HTTPException(status_code=404, detail="Investigation not found")
    else:
        inv_id = f"INV-{uuid.uuid4().hex[:12].upper()}"
        await storage.postgres.create_investigation(
            {"id": inv_id, "title": f"Investigation from {file.filename}", "evidence_hash": ""}
        )
        await storage.postgres.update_workspace_state(inv_id, DEFAULT_WORKSPACE_STATE)

    await storage.minio.upload_file(inv_id, file.filename, content, content_type=file.content_type or "application/octet-stream")
    return {"investigation_id": inv_id, "filename": file.filename, "size": len(content)}


@api_router.get("/evidence/{inv_id}/files")
async def list_evidence_files(inv_id: str = Path(pattern=r"^INV-[A-F0-9]{12}$"), request: Request = None):
    files = await request.app.state.storage.minio.list_files(inv_id)
    return {"files": files}


@api_router.get("/evidence/{inv_id}/tree")
async def get_evidence_tree(inv_id: str = Path(pattern=r"^INV-[A-F0-9]{12}$"), request: Request = None):
    files = await request.app.state.storage.minio.list_files(inv_id)
    root = {"path": "/", "name": "Evidence Root", "kind": "dir", "children": []}

    def ensure_dir(parent: Dict, name: str, path: str) -> Dict:
        for child in parent["children"]:
            if child["kind"] == "dir" and child["path"] == path:
                return child
        node = {"path": path, "name": name, "kind": "dir", "children": []}
        parent["children"].append(node)
        return node

    for file_info in files:
        parts = [part for part in file_info["name"].split("/") if part]
        current = root
        current_path = ""
        for part in parts[:-1]:
            current_path = f"{current_path}/{part}" if current_path else f"/{part}"
            current = ensure_dir(current, part, current_path)
        file_path = f"{current_path}/{parts[-1]}" if parts[:-1] else f"/{parts[-1]}"
        current["children"].append(
            {
                "path": file_path,
                "name": parts[-1],
                "kind": "file",
                "size": file_info.get("size"),
                "mime": None,
                "verified": None,
                "last_modified": file_info.get("last_modified"),
            }
        )

    return root


# Agents

@api_router.get("/agents")
async def list_agents():
    from app.agents.registry import get_all_agents

    return {"agents": get_all_agents()}


@api_router.get("/agents/statuses")
async def get_agent_statuses(inv_id: str = Query(pattern=r"^INV-[A-F0-9]{12}$"), request: Request = None):
    from app.agents.registry import get_all_agents

    storage = request.app.state.storage
    tasks = await storage.postgres.get_tasks(inv_id)
    tasks_by_agent = {}
    for task in tasks:
        tasks_by_agent[task["agent_id"]] = task

    statuses = []
    for agent_id, agent_info in get_all_agents().items():
        task = tasks_by_agent.get(agent_id, {})
        live_state = await storage.redis.get_agent_state(inv_id, agent_id)
        statuses.append(
            {
                "agent_id": agent_id,
                "agent_name": agent_info.get("agent_name", f"Agent {agent_id}"),
                "state": live_state or task.get("state") or "idle",
                "task_id": task.get("id"),
                "finding_id": task.get("finding_id"),
                "error_message": task.get("error_message"),
                "started_at": task.get("started_at"),
                "completed_at": task.get("completed_at"),
            }
        )
    return {"agents": statuses}


@api_router.get("/agents/{agent_id}/status")
async def get_agent_status(
    agent_id: int = Path(ge=1, le=45),
    inv_id: str = Query(pattern=r"^INV-[A-F0-9]{12}$"),
    request: Request = None,
):
    state = await request.app.state.storage.redis.get_agent_state(inv_id, agent_id)
    return {"agent_id": agent_id, "state": state or "idle"}


@api_router.post("/agents/{agent_id}/rerun")
async def rerun_agent(
    agent_id: int = Path(ge=1, le=45),
    inv_id: str = Query(pattern=r"^INV-[A-F0-9]{12}$"),
    request: Request = None,
):
    if agent_id not in VALID_AGENT_IDS:
        raise HTTPException(status_code=404, detail="Unknown agent")
    storage = request.app.state.storage
    findings = await _get_findings_for_report(storage, inv_id, limit=250)

    async def run_single():
        await request.app.state.orchestrator._run_single_agent(inv_id, agent_id, findings)

    asyncio.create_task(run_single())
    return {"status": "started", "investigation_id": inv_id, "agent_id": agent_id}


# Findings

@api_router.get("/findings/{inv_id}")
async def get_findings(
    inv_id: str = Path(pattern=r"^INV-[A-F0-9]{12}$"),
    request: Request = None,
    agent_id: Optional[int] = Query(default=None, ge=1, le=45),
    finding_type: Optional[str] = Query(default=None, max_length=100),
    limit: int = Query(default=100, le=500),
):
    storage = request.app.state.storage
    if not storage.mongo:
        return {"findings": [], "count": 0, "note": "MongoDB not available"}
    findings = await storage.mongo.get_findings(inv_id, agent_id=agent_id, finding_type=finding_type, limit=limit)
    return {"findings": findings, "count": len(findings)}


@api_router.get("/findings/{inv_id}/{finding_id}")
async def get_finding(
    inv_id: str = Path(pattern=r"^INV-[A-F0-9]{12}$"),
    finding_id: str = Path(pattern=r"^F-\d+-[A-F0-9]{8}$"),
    request: Request = None,
):
    storage = request.app.state.storage
    if not storage.mongo:
        return {"findings": [], "count": 0, "note": "MongoDB not available"}
    finding = await storage.mongo.get_finding(inv_id, finding_id)
    if not finding:
        raise HTTPException(status_code=404, detail="Finding not found")
    return finding


@api_router.post("/findings/{inv_id}/search")
async def search_findings(inv_id: str = Path(pattern=r"^INV-[A-F0-9]{12}$"), request: Request = None):
    body = await request.json()
    query = body.get("query", "")
    if not query or len(query) > 1000:
        raise HTTPException(status_code=400, detail="Query must be 1-1000 characters")
    storage = request.app.state.storage
    orchestrator = request.app.state.orchestrator

    try:
        embedding = await orchestrator.nim.embed_single(query)
        results = await storage.vector.search(query_vector=embedding, investigation_id=inv_id, limit=20)
    except Exception:
        results = await _get_findings_for_report(storage, inv_id, limit=20)

    return {"results": results, "query": query}


@api_router.post("/findings/{inv_id}/{finding_id}/validate")
async def validate_finding(
    data: FindingValidationPayload,
    inv_id: str = Path(pattern=r"^INV-[A-F0-9]{12}$"),
    finding_id: str = Path(pattern=r"^F-\d+-[A-F0-9]{8}$"),
    request: Request = None,
):
    storage = request.app.state.storage
    if not storage.mongo:
        raise HTTPException(status_code=503, detail="MongoDB not available")

    validation = {
        "action": data.action,
        "investigator": data.investigator,
        "timestamp": _now_iso(),
        "note": data.note,
    }
    updated = await storage.mongo.update_finding(inv_id, finding_id, {"validation": validation})
    if not updated:
        raise HTTPException(status_code=404, detail="Finding not found")

    state = _workspace_state(await storage.postgres.get_workspace_state(inv_id))
    history_entry = {
        "id": f"history-{uuid.uuid4().hex[:8]}",
        "action": "Finding validated",
        "target": finding_id,
        "investigator": data.investigator,
        "timestamp": validation["timestamp"],
        "after": data.action,
        "note": data.note,
    }
    state["board_history"] = [history_entry, *state.get("board_history", [])][:100]
    await storage.postgres.update_workspace_state(inv_id, state)
    return updated


# Graph

@api_router.get("/graph/{inv_id}")
async def get_graph(inv_id: str = Path(pattern=r"^INV-[A-F0-9]{12}$"), request: Request = None):
    return await request.app.state.storage.neo4j.get_entity_graph(inv_id)


# Pipeline

@api_router.get("/pipeline/{inv_id}/progress")
async def get_pipeline_progress(inv_id: str = Path(pattern=r"^INV-[A-F0-9]{12}$"), request: Request = None):
    progress = await request.app.state.storage.redis.get_pipeline_progress(inv_id)
    return progress or {"step": 0, "total_steps": 7, "status": "not_started"}


@api_router.get("/pipeline/{inv_id}/tasks")
async def get_pipeline_tasks(inv_id: str = Path(pattern=r"^INV-[A-F0-9]{12}$"), request: Request = None):
    tasks = await request.app.state.storage.postgres.get_tasks(inv_id)
    return {"tasks": tasks}


# Workspace - requests, board, report

@api_router.get("/requests/{inv_id}")
async def list_requests(inv_id: str = Path(pattern=r"^INV-[A-F0-9]{12}$"), request: Request = None):
    state = _workspace_state(await request.app.state.storage.postgres.get_workspace_state(inv_id))
    return {"requests": state.get("external_requests", [])}


@api_router.post("/requests/{inv_id}")
async def create_request(
    data: ExternalRequestCreate,
    inv_id: str = Path(pattern=r"^INV-[A-F0-9]{12}$"),
    request: Request = None,
):
    storage = request.app.state.storage
    state = _workspace_state(await storage.postgres.get_workspace_state(inv_id))
    item = {
        **data.model_dump(),
        "id": f"REQ-{uuid.uuid4().hex[:8].upper()}",
        "created_at": _now_iso(),
    }
    state["external_requests"] = [item, *state.get("external_requests", [])]
    await storage.postgres.update_workspace_state(inv_id, state)
    await storage.redis.publish_event(
        "pipeline:events",
        {"type": "request.status.changed", "investigation_id": inv_id, "request_id": item["id"], "status": item["status"]},
    )
    return item


@api_router.put("/requests/{inv_id}/{request_id}")
async def update_request(
    data: ExternalRequestUpdate,
    inv_id: str = Path(pattern=r"^INV-[A-F0-9]{12}$"),
    request_id: str = Path(),
    request: Request = None,
):
    storage = request.app.state.storage
    state = _workspace_state(await storage.postgres.get_workspace_state(inv_id))
    updates = {k: v for k, v in data.model_dump().items() if v is not None}
    requests_list = state.get("external_requests", [])
    updated_item = None
    for index, item in enumerate(requests_list):
        if item["id"] == request_id:
            requests_list[index] = {**item, **updates}
            updated_item = requests_list[index]
            break
    if not updated_item:
        raise HTTPException(status_code=404, detail="Request not found")
    state["external_requests"] = requests_list
    await storage.postgres.update_workspace_state(inv_id, state)
    await storage.redis.publish_event(
        "pipeline:events",
        {"type": "request.status.changed", "investigation_id": inv_id, "request_id": request_id, "status": updated_item.get("status")},
    )
    return updated_item


@api_router.delete("/requests/{inv_id}/{request_id}")
async def delete_request(
    inv_id: str = Path(pattern=r"^INV-[A-F0-9]{12}$"),
    request_id: str = Path(),
    request: Request = None,
):
    storage = request.app.state.storage
    state = _workspace_state(await storage.postgres.get_workspace_state(inv_id))
    original = len(state.get("external_requests", []))
    state["external_requests"] = [item for item in state.get("external_requests", []) if item["id"] != request_id]
    if len(state["external_requests"]) == original:
        raise HTTPException(status_code=404, detail="Request not found")
    await storage.postgres.update_workspace_state(inv_id, state)
    return {"deleted": True, "request_id": request_id}


@api_router.get("/board/{inv_id}/suggestions")
async def list_board_suggestions(inv_id: str = Path(pattern=r"^INV-[A-F0-9]{12}$"), request: Request = None):
    findings = await _get_findings_for_report(request.app.state.storage, inv_id, limit=50)
    return {"suggestions": _board_suggestions(findings)}


@api_router.get("/board/{inv_id}/notes")
async def list_board_notes(inv_id: str = Path(pattern=r"^INV-[A-F0-9]{12}$"), request: Request = None):
    state = _workspace_state(await request.app.state.storage.postgres.get_workspace_state(inv_id))
    return {"notes": state.get("board_notes", [])}


@api_router.post("/board/{inv_id}/notes")
async def create_board_note(
    data: BoardNoteCreate,
    inv_id: str = Path(pattern=r"^INV-[A-F0-9]{12}$"),
    request: Request = None,
):
    storage = request.app.state.storage
    state = _workspace_state(await storage.postgres.get_workspace_state(inv_id))
    note = {
        "id": f"note-{uuid.uuid4().hex[:8]}",
        "author": data.author,
        "timestamp": _now_iso(),
        "text": data.text,
        "kind": data.kind,
    }
    history_entry = {
        "id": f"history-{uuid.uuid4().hex[:8]}",
        "action": "Board note added",
        "target": note["id"],
        "investigator": data.author,
        "timestamp": note["timestamp"],
    }
    state["board_notes"] = [note, *state.get("board_notes", [])][:100]
    state["board_history"] = [history_entry, *state.get("board_history", [])][:100]
    await storage.postgres.update_workspace_state(inv_id, state)
    await storage.redis.publish_event("pipeline:events", {"type": "board.note.added", "investigation_id": inv_id, "note": note})
    return note


@api_router.get("/board/{inv_id}/history")
async def list_board_history(inv_id: str = Path(pattern=r"^INV-[A-F0-9]{12}$"), request: Request = None):
    state = _workspace_state(await request.app.state.storage.postgres.get_workspace_state(inv_id))
    return {"history": state.get("board_history", [])}


@api_router.get("/reports/{inv_id}")
async def get_report(inv_id: str = Path(pattern=r"^INV-[A-F0-9]{12}$"), request: Request = None):
    state = _workspace_state(await request.app.state.storage.postgres.get_workspace_state(inv_id))
    return {"report": state.get("report")}


@api_router.post("/reports/{inv_id}/generate")
async def generate_report(inv_id: str = Path(pattern=r"^INV-[A-F0-9]{12}$"), request: Request = None):
    storage = request.app.state.storage
    investigation = await storage.postgres.get_investigation(inv_id)
    if not investigation:
        raise HTTPException(status_code=404, detail="Investigation not found")
    findings = await _get_findings_for_report(storage, inv_id, limit=100)
    report = _report_from_findings(inv_id, findings, investigation)
    state = _workspace_state(await storage.postgres.get_workspace_state(inv_id))
    state["report"] = report
    await storage.postgres.update_workspace_state(inv_id, state)
    await storage.redis.publish_event(
        "pipeline:events",
        {"type": "report.generated", "investigation_id": inv_id, "report_id": report["id"]},
    )
    return {"report": report}


@api_router.put("/reports/{inv_id}")
async def update_report(
    data: ReportPayload,
    inv_id: str = Path(pattern=r"^INV-[A-F0-9]{12}$"),
    request: Request = None,
):
    storage = request.app.state.storage
    state = _workspace_state(await storage.postgres.get_workspace_state(inv_id))
    state["report"] = data.model_dump()
    await storage.postgres.update_workspace_state(inv_id, state)
    await storage.redis.publish_event(
        "pipeline:events",
        {
            "type": "report.section.updated",
            "investigation_id": inv_id,
            "report_id": data.id,
            "section_id": data.sections[0].id if data.sections else "",
        },
    )
    return {"report": state["report"]}


# Admin

@api_router.post("/admin/cleanup-mongo")
async def cleanup_mongo(request: Request, keep: int = Query(default=2, ge=0, le=10)):
    storage = request.app.state.storage
    if not storage.mongo or not storage.mongo.client:
        return {"error": "MongoDB not available"}

    db = storage.mongo.client[storage.mongo.settings.MONGO_DB]
    cols = await db.list_collection_names()

    inv_prefixes = set()
    for collection_name in cols:
        if "__" in collection_name:
            prefix = collection_name.split("__")[0]
            if prefix.startswith("INV-"):
                inv_prefixes.add(prefix)

    all_dbs = await storage.mongo.client.list_database_names()
    old_inv_dbs = [db_name for db_name in all_dbs if db_name.startswith("investigation_INV-")]

    dropped = 0
    sorted_prefixes = sorted(inv_prefixes)
    to_drop_prefixes = sorted_prefixes[:-keep] if keep > 0 else sorted_prefixes
    for prefix in to_drop_prefixes:
        for collection_name in cols:
            if collection_name.startswith(prefix + "__"):
                await db[collection_name].drop()
                dropped += 1

    for db_name in old_inv_dbs:
        await storage.mongo.client.drop_database(db_name)
        dropped += 1

    remaining_cols = len(await db.list_collection_names())
    return {"dropped": dropped, "remaining_collections": remaining_cols, "inv_databases_dropped": len(old_inv_dbs)}


@api_router.post("/admin/cleanup-all")
async def cleanup_all(request: Request):
    storage = request.app.state.storage
    results = {}

    if storage.mongo and storage.mongo.client:
        db = storage.mongo.client[storage.mongo.settings.MONGO_DB]
        cols = await db.list_collection_names()
        for collection_name in cols:
            await db[collection_name].drop()
        results["mongo"] = {"dropped": len(cols)}

    if storage.postgres and storage.postgres.pool:
        try:
            async with storage.postgres.pool.acquire() as conn:
                await conn.execute("DELETE FROM agent_tasks")
                await conn.execute("DELETE FROM evidence_files")
                await conn.execute("DELETE FROM investigations")
            results["postgresql"] = {"cleaned": True}
        except Exception as exc:
            results["postgresql"] = {"error": str(exc)}

    if storage.neo4j and storage.neo4j.driver:
        try:
            await storage.neo4j.query_cypher("MATCH (n) DETACH DELETE n")
            results["neo4j"] = {"cleaned": True}
        except Exception as exc:
            results["neo4j"] = {"error": str(exc)}

    if storage.redis and storage.redis.client:
        try:
            await storage.redis.client.flushdb()
            results["redis"] = {"cleaned": True}
        except Exception as exc:
            results["redis"] = {"error": str(exc)}

    return {"status": "cleaned", "details": results}
