"""
Pydantic Models — Data validation schemas
"""

from pydantic import BaseModel, Field
from typing import Optional, List, Dict, Any
from datetime import datetime
from enum import Enum


# ── Enums ──

class InvestigationStatus(str, Enum):
    CREATED = "created"
    RUNNING = "running"
    COMPLETED = "completed"
    FAILED = "failed"

class AgentState(str, Enum):
    PENDING = "pending"
    RUNNING = "running"
    COMPLETED = "completed"
    FAILED = "failed"
    CANCELLED = "cancelled"

class ThreatLevel(str, Enum):
    NONE = "none"
    LOW = "low"
    MEDIUM = "medium"
    HIGH = "high"
    CRITICAL = "critical"

class RiskLevel(str, Enum):
    LOW = "low"
    MEDIUM = "medium"
    HIGH = "high"
    CRITICAL = "critical"
    EMERGENCY = "emergency"


# ── Investigation ──

class InvestigationCreate(BaseModel):
    title: str
    description: str = ""
    victim_age: Optional[int] = None
    primary_language: str = "english"
    suspect_count: int = 0

class InvestigationUpdate(BaseModel):
    title: Optional[str] = None
    description: Optional[str] = None
    status: Optional[str] = None
    evidence_hash: Optional[str] = None
    victim_age: Optional[int] = None
    primary_language: Optional[str] = None
    suspect_count: Optional[int] = None
    risk_score: Optional[int] = None

class InvestigationResponse(BaseModel):
    id: str
    title: str
    description: str
    status: str
    evidence_hash: Optional[str]
    victim_age: Optional[int]
    primary_language: str
    suspect_count: int
    risk_score: int
    created_at: str
    updated_at: str


# ── Agent ──

class AgentTask(BaseModel):
    id: str
    investigation_id: str
    agent_id: int
    agent_name: str
    state: str
    finding_id: Optional[str]
    started_at: Optional[str]
    completed_at: Optional[str]
    error_message: Optional[str]

class AgentFinding(BaseModel):
    finding_id: str
    agent_id: int
    agent_name: str
    investigation_id: str
    finding_type: str = "info"
    title: str
    description: str = ""
    confidence: float = 0.0
    data: Dict[str, Any] = {}
    evidence_ids: List[str] = []
    source_paths: List[str] = []
    cross_references: List[str] = []
    limitations: str = ""
    model_version: str = ""
    method: str = ""
    created_at: str = ""
    validation: Optional[Dict[str, Any]] = None

class AgentStatus(BaseModel):
    agent_id: int
    agent_name: str
    state: str
    current_investigation: Optional[str] = None
    findings_count: int = 0


# ── Evidence ──

class EvidenceManifest(BaseModel):
    investigation_id: str
    device_info: Dict[str, Any] = {}
    total_files: int = 0
    hash_algorithm: str = "SHA-256"
    collections: List[str] = []
    created_at: str = ""


# ── Graph ──

class EntityNode(BaseModel):
    id: str
    label: str
    properties: Dict[str, Any] = {}

class EntityEdge(BaseModel):
    source: str
    target: str
    type: str
    properties: Dict[str, Any] = {}

class GraphData(BaseModel):
    nodes: List[EntityNode] = []
    edges: List[EntityEdge] = []
    node_count: int = 0
    edge_count: int = 0


# ── Report ──

class ReportSection(BaseModel):
    title: str
    content: str
    order: int
    finding_refs: List[str] = []

class ReportResponse(BaseModel):
    id: str
    investigation_id: str
    report_type: str
    sections: List[ReportSection] = []
    executive_summary: str = ""
    risk_score: int = 0
    created_at: str = ""


# ── WebSocket ──

class ExternalRequestCreate(BaseModel):
    provider: str
    provider_type: str
    data_types: List[str]
    legal_basis: str
    status: str = "DRAFT"
    drafted_by: str = "Insp. R. Mehra"
    approved_by: Optional[str] = None


class ExternalRequestUpdate(BaseModel):
    provider: Optional[str] = None
    provider_type: Optional[str] = None
    data_types: Optional[List[str]] = None
    legal_basis: Optional[str] = None
    status: Optional[str] = None
    drafted_by: Optional[str] = None
    approved_by: Optional[str] = None


class BoardNoteCreate(BaseModel):
    text: str
    kind: str = "observation"
    author: str = "Insp. R. Mehra"


class ReportSectionPayload(BaseModel):
    id: str
    title: str
    content: str
    finding_ids: List[str] = []
    authored_by: str = "ai"
    edited_by: Optional[str] = None


class ReportPayload(BaseModel):
    id: str
    investigation_id: str
    version: int = 1
    status: str = "draft"
    sections: List[ReportSectionPayload] = []
    metrics: Dict[str, Any] = {}
    approved_by: Optional[str] = None
    approved_at: Optional[str] = None


class FindingValidationPayload(BaseModel):
    action: str
    investigator: str = "Insp. R. Mehra"
    note: Optional[str] = None


class WSMessage(BaseModel):
    type: str
    data: Dict[str, Any] = {}
