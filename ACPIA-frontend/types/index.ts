/**
 * ACPIA type contract — Section 9 / FRONTEND_MASTER_DOCUMENT §10.
 * These are the source-of-truth interfaces shared across every view.
 */

export type InvestigationStatus =
  | 'Draft'
  | 'Evidence Import'
  | 'Processing'
  | 'AI Analysis'
  | 'Review'
  | 'Validation'
  | 'Report Draft'
  | 'Report Review'
  | 'Approved'
  | 'Archived'
  | 'created'
  | 'running'
  | 'completed'
  | 'failed'

export type RiskLevel =
  | 'none'
  | 'low'
  | 'medium'
  | 'high'
  | 'critical'
  | 'emergency'

export interface Investigation {
  id: string // INV-A1B2C3D4E5F6
  title: string
  description: string
  victim_age: number | null
  primary_language: string
  suspect_count: number
  status: InvestigationStatus
  evidence_hash: string
  risk_level: RiskLevel
  risk_score: number
  created_at: string
  updated_at: string
  completed_at: string | null
  // Workflow-doc fields (Section 16 gap #3) surfaced as optional metadata.
  case_reference?: string
  lead_investigator?: string
  assigned_investigators?: string[]
}

// ---- Findings ------------------------------------------------------------

export type CrossRefType =
  | 'supports'
  | 'contradicts'
  | 'extends'
  | 'correlates'
  | 'derives_from'
  | 'references'

export interface CrossRef {
  finding_id: string
  reference_type: CrossRefType
  note?: string
}

export type FindingType =
  | 'entity'
  | 'relationship'
  | 'timeline'
  | 'communication'
  | 'media'
  | 'location'
  | 'financial'
  | 'risk'
  | 'anomaly'
  | 'device'

export interface Finding {
  id: string // F-<agent_id>-<yyyymmdd>-<hash>
  investigation_id: string
  agent_id: number
  agent_name: string
  type: FindingType
  title: string
  description: string
  confidence: number // 0..1
  risk_level: RiskLevel
  evidence_ids: string[]
  source_paths: string[]
  method: string
  limitations: string
  alternative_interpretations: string[]
  reasoning: string
  cross_refs: CrossRef[]
  created_at: string
  validation: ValidationRecord | null
}

export type ReviewAction =
  | 'accept'
  | 'reject'
  | 'investigate_further'
  | 'postpone'
  | 'request_more_evidence' // Board-only 5th action (§5.5)

export interface ValidationRecord {
  action: ReviewAction
  investigator: string
  timestamp: string
  note?: string
}

// ---- Agents --------------------------------------------------------------

export type AgentState =
  | 'idle'
  | 'queued'
  | 'running'
  | 'completed'
  | 'failed'
  | 'retrying'
  | 'dead'
  | 'skipped'
  | 'cancelled'

export type AgentLayer = 'A' | 'B' | 'C' | 'D' | 'E' | 'F' | 'G' | 'H'

export interface AgentStatus {
  id: number
  name: string
  layer: AgentLayer
  state: AgentState
  progress: number // 0..100
  current_task: string | null
  last_finding_id: string | null
  error: string | null
}

// ---- Pipeline ------------------------------------------------------------

export interface PipelineTrack {
  label: string
  agents: number[]
  progress: number
}

export interface PipelineStep {
  step: number
  name: string
  estimate_seconds: number
  progress: number
  state: 'pending' | 'running' | 'completed' | 'failed' | 'awaiting_human'
  tracks?: PipelineTrack[]
}

export interface PipelineProgress {
  investigation_id: string
  started_at: string | null
  current_step: number
  steps: PipelineStep[]
  total_findings: number
}

// ---- Graph ---------------------------------------------------------------

export type EntityType =
  | 'Person'
  | 'Phone'
  | 'Email'
  | 'Username'
  | 'Device'
  | 'App'
  | 'File'
  | 'URL'
  | 'Location'
  | 'Account'
  | 'Organization'
  | 'IP'
  | 'Timestamp'
  | 'Transaction'
  | 'NetworkEvent'

export type RelationshipType =
  | 'OWNS'
  | 'USES'
  | 'CONTACTED'
  | 'SENT'
  | 'CONTAINS'
  | 'CREATED_AT'
  | 'HAS_ACCOUNT'
  | 'BELONGS_TO'
  | 'TRANSACTED'
  | 'CONNECTED_TO'
  | 'COMMUNICATES_WITH'

export type CreationSource = 'ai' | 'investigator'

export interface GraphNode {
  id: string
  label: string
  type: EntityType
  confidence: number
  finding_ids: string[]
  evidence_count: number
  source: CreationSource
  updated_count: number
  x?: number
  y?: number
}

export interface GraphEdge {
  id: string
  source: string
  target: string
  type: RelationshipType
  confidence: number
  evidence_ids: string[]
  creation_source: CreationSource
  validation: ValidationRecord | null
  review_history: ValidationRecord[]
  note?: string
}

export interface GraphData {
  investigation_id: string
  nodes: GraphNode[]
  edges: GraphEdge[]
}

// ---- Timeline ------------------------------------------------------------

export type TimelineEventType =
  | 'message'
  | 'call'
  | 'location'
  | 'photo'
  | 'video'
  | 'browser'
  | 'transaction'
  | 'audio'
  | 'app_usage'
  | 'system'
  | 'network'

export interface TimelineEvent {
  id: string
  type: TimelineEventType
  title: string
  timestamp: string
  entity_ids: string[]
  finding_ids: string[]
  evidence_ids: string[]
  confidence: number
}

// ---- Evidence ------------------------------------------------------------

export interface EvidenceNode {
  path: string
  name: string
  kind: 'dir' | 'file'
  mime?: string
  size?: number
  sha256?: string
  verified?: boolean | null
  children?: EvidenceNode[]
}

// ---- WebSocket -----------------------------------------------------------

export type WSMessage =
  | { type: 'pipeline.started'; investigation_id: string }
  | { type: 'pipeline.progress'; step: number; step_name: string; progress: number }
  | { type: 'pipeline.completed'; total_findings: number }
  | { type: 'pipeline.failed'; error: string }
  | { type: 'agent.started'; agent_id: number; agent_name: string }
  | { type: 'agent.progress'; agent_id: number; progress: number }
  | { type: 'agent.completed'; agent_id: number; agent_name: string; finding_id: string }
  | { type: 'agent.failed'; agent_id: number; error: string }
  | { type: 'finding.new'; finding: Finding }
  | { type: 'risk.scored'; score: number; level: RiskLevel }
  | { type: 'report.generated'; report_id: string }
  | { type: 'spawn.requested'; agent_id: number; task: string }
  | { type: 'spawn.completed'; agent_id: number; finding_id: string }
  | { type: 'report.section.updated'; report_id: string; section_id: string }
  | { type: 'board.suggestion.new'; suggestion: BoardSuggestion }
  | { type: 'board.suggestion.resolved'; suggestion_id: string; action: ReviewAction }
  | { type: 'board.note.added'; note: BoardNote }
  | { type: 'graph.node.updated'; node_id: string; node: GraphNode }
  | { type: 'graph.edge.updated'; edge_id: string; edge: GraphEdge }
  | { type: 'evidence.file.indexed'; file_path: string }
  | { type: 'request.status.changed'; request_id: string; status: ExternalRequestStatus }
  | { type: 'request.approval.received'; request_id: string; approved_by: string }

// ---- Board ---------------------------------------------------------------

export type BoardZone =
  | 'Communication Network'
  | 'Financial Activity'
  | 'Location Analysis'
  | 'Media Evidence'
  | 'Known Associates'
  | 'Online Activity'

export type SuggestionType =
  | 'possible_duplicate'
  | 'shared_location'
  | 'repeated_communication'
  | 'hidden_relationship'
  | 'timeline_conflict'
  | 'behavior_anomaly'
  | 'suggested_merge'
  | 'suggested_split'

export interface BoardSuggestion {
  id: string
  type: SuggestionType
  what_changed: string
  why_it_matters: string
  evidence_ids: string[]
  confidence: number
  potential_impact: string
  status: 'open' | ReviewAction
}

export interface BoardNote {
  id: string
  author: string
  timestamp: string
  text: string
  kind: 'observation' | 'question' | 'assumption' | 'follow_up'
}

export interface BoardHistoryEntry {
  id: string
  action: string
  target: string
  investigator: string
  timestamp: string
  before?: string
  after?: string
}

// ---- Reports -------------------------------------------------------------

export interface ReportSection {
  id: string
  title: string
  content: string
  finding_ids: string[]
  authored_by: 'ai' | 'investigator'
  edited_by?: string
}

export interface ReportQualityMetrics {
  evidence_coverage: number
  citation_completeness: number
  validated_findings_pct: number
  human_approval_rate: number
  outstanding_questions: number
  timeline_completeness: number
  relationship_validation_rate: number
}

export interface Report {
  id: string
  investigation_id: string
  version: number
  status: 'draft' | 'review' | 'approved'
  sections: ReportSection[]
  metrics: ReportQualityMetrics
  approved_by?: string
  approved_at?: string
}

// ---- External Data Requests (Agent 45) -----------------------------------

export type ExternalRequestStatus =
  | 'DRAFT'
  | 'PENDING_APPROVAL'
  | 'APPROVED'
  | 'SENT'
  | 'AWAITING_RESPONSE'
  | 'RECEIVED'

export interface ExternalRequest {
  id: string
  provider: string
  provider_type: 'platform' | 'telecom' | 'bank' | 'other'
  data_types: string[]
  legal_basis: string
  status: ExternalRequestStatus
  drafted_by: string
  approved_by?: string
  created_at: string
}
