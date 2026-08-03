import { AGENTS, AGENT_BY_ID } from '@/lib/agents'
import { API_CONFIG, IS_MOCK } from '@/lib/config'
import {
  buildBoardHistory,
  buildBoardNotes,
  buildBoardSuggestions,
  buildEvidenceTree,
  buildExternalRequests,
  buildGraph,
  buildReport,
  buildTimeline,
  INVESTIGATIONS,
} from '@/lib/mock-data'
import { runtime } from '@/lib/runtime'
import type {
  AgentLayer,
  AgentStatus,
  BoardHistoryEntry,
  BoardNote,
  BoardSuggestion,
  EvidenceNode,
  ExternalRequest,
  Finding,
  GraphData,
  Investigation,
  PipelineProgress,
  PipelineStep,
  Report,
  ReviewAction,
  RiskLevel,
  TimelineEvent,
} from '@/types'

type Json = Record<string, any>

const LATENCY = {
  redis: 90,
  mongo: 320,
  qdrant: 650,
  neo4j: 780,
  minio: 260,
} as const

const wait = (ms: number) => new Promise((resolve) => setTimeout(resolve, ms))

async function mock<T>(value: T | (() => T), ms: number): Promise<T> {
  await wait(ms)
  return typeof value === 'function' ? (value as () => T)() : value
}

function agentLayer(id: number): AgentLayer {
  return AGENT_BY_ID[id]?.layer ?? 'H'
}

function stateProgress(state: string) {
  switch (state) {
    case 'completed':
      return 100
    case 'running':
      return 60
    case 'failed':
      return 100
    case 'queued':
    case 'pending':
      return 10
    default:
      return 0
  }
}

function riskLevel(score: number): RiskLevel {
  if (score >= 90) return 'emergency'
  if (score >= 75) return 'critical'
  if (score >= 60) return 'high'
  if (score >= 35) return 'medium'
  if (score > 0) return 'low'
  return 'none'
}

function mapInvestigation(inv: Json): Investigation {
  return {
    id: inv.id,
    title: inv.title ?? 'Untitled investigation',
    description: inv.description ?? '',
    victim_age: inv.victim_age ?? null,
    primary_language: inv.primary_language ?? 'english',
    suspect_count: inv.suspect_count ?? 0,
    status: inv.status ?? 'created',
    evidence_hash: inv.evidence_hash ?? '',
    risk_level: riskLevel(inv.risk_score ?? 0),
    risk_score: inv.risk_score ?? 0,
    created_at: inv.created_at ?? new Date().toISOString(),
    updated_at: inv.updated_at ?? inv.created_at ?? new Date().toISOString(),
    completed_at: inv.summary?.completed_at ?? null,
    case_reference: inv.summary?.case_reference,
    lead_investigator: inv.summary?.lead_investigator,
    assigned_investigators: inv.summary?.assigned_investigators,
  }
}

function mapFindingType(type: string): Finding['type'] {
  const normalized = String(type || '').toLowerCase()
  if (normalized.includes('entity')) return 'entity'
  if (normalized.includes('relationship')) return 'relationship'
  if (normalized.includes('timeline')) return 'timeline'
  if (normalized.includes('message') || normalized.includes('communication') || normalized.includes('call') || normalized.includes('email')) return 'communication'
  if (normalized.includes('image') || normalized.includes('video') || normalized.includes('audio') || normalized.includes('ocr') || normalized.includes('media')) return 'media'
  if (normalized.includes('location')) return 'location'
  if (normalized.includes('financial')) return 'financial'
  if (normalized.includes('risk')) return 'risk'
  if (normalized.includes('anomaly')) return 'anomaly'
  return 'device'
}

function mapFinding(raw: Json): Finding {
  const type = mapFindingType(raw.finding_type ?? raw.type)
  const scoreFromData = Number(raw.data?.risk_score ?? raw.risk_score ?? 0)
  return {
    id: raw.finding_id ?? raw.id,
    investigation_id: raw.investigation_id,
    agent_id: raw.agent_id,
    agent_name: raw.agent_name ?? AGENT_BY_ID[raw.agent_id]?.name ?? `Agent ${raw.agent_id}`,
    type,
    title: raw.title ?? 'Untitled finding',
    description: raw.description ?? '',
    confidence: Number(raw.confidence ?? 0),
    risk_level: riskLevel(scoreFromData || Math.round(Number(raw.confidence ?? 0) * 100)),
    evidence_ids: raw.evidence_ids ?? [],
    source_paths: raw.source_paths ?? [],
    method: raw.method ?? '',
    limitations: raw.limitations ?? '',
    alternative_interpretations: raw.data?.alternative_interpretations ?? [],
    reasoning: raw.data?.reasoning ?? JSON.stringify(raw.data ?? {}),
    cross_refs: (raw.cross_references ?? []).map((ref: any) =>
      typeof ref === 'string'
        ? { finding_id: ref, reference_type: 'references' as const }
        : {
            finding_id: ref.finding_id ?? ref.id ?? '',
            reference_type: ref.reference_type ?? 'references',
            note: ref.note,
          },
    ),
    created_at: raw.created_at ?? new Date().toISOString(),
    validation: raw.validation ?? null,
  }
}

function mapReport(raw: Json | null): Report | null {
  if (!raw) return null
  return {
    id: raw.id,
    investigation_id: raw.investigation_id,
    version: raw.version ?? 1,
    status: raw.status ?? 'draft',
    sections: (raw.sections ?? []).map((section: any) => ({
      id: section.id,
      title: section.title,
      content: section.content,
      finding_ids: section.finding_ids ?? [],
      authored_by: section.authored_by ?? 'ai',
      edited_by: section.edited_by,
    })),
    metrics: raw.metrics ?? {
      evidence_coverage: 0,
      citation_completeness: 0,
      validated_findings_pct: 0,
      human_approval_rate: 0,
      outstanding_questions: 0,
      timeline_completeness: 0,
      relationship_validation_rate: 0,
    },
    approved_by: raw.approved_by,
    approved_at: raw.approved_at,
  }
}

function mapAgentStatus(raw: Json): AgentStatus {
  const state = (raw.state ?? 'idle') as AgentStatus['state']
  return {
    id: raw.agent_id ?? raw.id,
    name: raw.agent_name ?? AGENT_BY_ID[raw.agent_id]?.name ?? `Agent ${raw.agent_id}`,
    layer: agentLayer(raw.agent_id ?? raw.id),
    state,
    progress: stateProgress(state),
    current_task: raw.task_id ?? null,
    last_finding_id: raw.finding_id ?? null,
    error: raw.error_message ?? null,
  }
}

const PIPELINE_STEPS = [
  { step: 1, name: 'Hash Verification', estimate_seconds: 45, agents: [11] },
  { step: 2, name: 'Foundational Analysis', estimate_seconds: 240, agents: [7, 8, 9, 10, 12, 14, 18, 19, 20, 21, 24, 25, 26, 27, 38, 39, 40, 41, 42, 43] },
  { step: 3, name: 'Communication & Audio Analysis', estimate_seconds: 180, agents: [13, 15, 16, 17, 22, 23, 44, 28] },
  { step: 4, name: 'Entity Pipeline', estimate_seconds: 120, agents: [29, 30, 31] },
  { step: 5, name: 'Pattern Detection', estimate_seconds: 90, agents: [32, 33, 34] },
  { step: 6, name: 'Risk & Report', estimate_seconds: 90, agents: [35, 36, 37] },
  { step: 7, name: 'External Requests', estimate_seconds: 45, agents: [45] },
] as const

function buildPipelineProgress(invId: string, progress: Json, tasks: Json[]): PipelineProgress {
  const currentStep = Number(progress.step ?? 0)
  const steps: PipelineStep[] = PIPELINE_STEPS.map((step) => {
    const matchingTasks = tasks.filter((task) => (step.agents as readonly number[]).includes(task.agent_id))
    const completed = matchingTasks.filter((task) => task.state === 'completed').length
    const failed = matchingTasks.some((task) => task.state === 'failed')
    const running = matchingTasks.some((task) => task.state === 'running')
    const denominator = step.agents.length || 1
    const state: PipelineStep['state'] = failed
      ? 'failed'
      : running || step.step === currentStep
        ? 'running'
        : step.step < currentStep
          ? 'completed'
          : 'pending'
    return {
      step: step.step,
      name: step.name,
      estimate_seconds: step.estimate_seconds,
      progress: denominator ? Math.round((completed / denominator) * 100) : 0,
      state,
      tracks: undefined,
    }
  })
  return {
    investigation_id: invId,
    started_at: progress.started_at ?? null,
    current_step: currentStep,
    steps,
    total_findings: progress.total_findings ?? 0,
  }
}

function mapGraph(raw: Json, findings: Finding[]): GraphData {
  const nodes = (raw.nodes ?? []).map((node: any, index: number) => {
    const props = node.properties ?? {}
    const label = props.name ?? props.label ?? props.number ?? props.address ?? node.id
    return {
      id: node.id,
      label,
      type: (node.label ?? 'Entity') as any,
      confidence: Number(props.confidence ?? 0.8),
      finding_ids: props.finding_ids ?? findings.slice(0, 3).map((finding) => finding.id),
      evidence_count: Number(props.evidence_count ?? props.count ?? 0),
      source: props.source === 'investigator' ? 'investigator' : 'ai',
      updated_count: Number(props.updated_count ?? 0),
      x: 120 + (index % 4) * 180,
      y: 120 + Math.floor(index / 4) * 150,
    }
  })
  const edges = (raw.edges ?? []).map((edge: any, index: number) => {
    const props = edge.properties ?? {}
    return {
      id: edge.id ?? `edge-${index}`,
      source: edge.source,
      target: edge.target,
      type: edge.type ?? 'CONNECTED_TO',
      confidence: Number(props.confidence ?? 0.75),
      evidence_ids: props.evidence_ids ?? props.evidence ?? [],
      creation_source: props.creation_source === 'investigator' ? 'investigator' : 'ai',
      validation: props.validation ?? null,
      review_history: props.review_history ?? [],
      note: props.description ?? props.note,
    }
  })
  return { investigation_id: raw.investigation_id ?? '', nodes, edges }
}

function mapTimeline(findings: Finding[]): TimelineEvent[] {
  return findings.slice(0, 50).map((finding, index) => ({
    id: `evt-${finding.id}`,
    type:
      finding.type === 'communication'
        ? 'message'
        : finding.type === 'location'
          ? 'location'
          : finding.type === 'financial'
            ? 'transaction'
            : finding.type === 'media'
              ? 'photo'
              : finding.type === 'timeline'
                ? 'system'
                : 'network',
    title: finding.title,
    timestamp: finding.created_at,
    entity_ids: finding.evidence_ids.slice(0, 2),
    finding_ids: [finding.id],
    evidence_ids: finding.evidence_ids,
    confidence: finding.confidence,
  }))
}

async function fetchJson<T>(path: string, init?: RequestInit): Promise<T> {
  const headers = new Headers(init?.headers)
  headers.set('Content-Type', 'application/json')
  if (API_CONFIG.apiKey) headers.set('X-API-Key', API_CONFIG.apiKey)
  const response = await fetch(`${API_CONFIG.baseUrl}${path}`, { ...init, headers, cache: 'no-store' })
  if (!response.ok) {
    const text = await response.text()
    throw new Error(text || `Request failed: ${response.status}`)
  }
  return response.json() as Promise<T>
}

export const api = {
  listInvestigations: async (): Promise<Investigation[]> => {
    if (IS_MOCK) return mock(INVESTIGATIONS, LATENCY.mongo)
    const response = await fetchJson<{ investigations: Json[] }>('/api/investigations')
    return response.investigations.map(mapInvestigation)
  },

  createInvestigation: async (payload: Pick<Investigation, 'title' | 'description' | 'victim_age' | 'primary_language' | 'suspect_count'>): Promise<Investigation> => {
    if (IS_MOCK) {
      const created = {
        id: `INV-${Math.random().toString(16).slice(2, 14).toUpperCase()}`,
        status: 'Draft',
        evidence_hash: '',
        risk_level: 'none',
        risk_score: 0,
        created_at: new Date().toISOString(),
        updated_at: new Date().toISOString(),
        completed_at: null,
        ...payload,
      } as Investigation
      return mock(created, LATENCY.mongo)
    }
    const created = await fetchJson<Json>('/api/investigations', {
      method: 'POST',
      body: JSON.stringify(payload),
    })
    return mapInvestigation(created)
  },

  getInvestigation: async (id: string): Promise<Investigation | undefined> => {
    if (IS_MOCK) return mock(() => INVESTIGATIONS.find((item) => item.id === id), LATENCY.mongo)
    const response = await fetchJson<Json>(`/api/investigations/${id}`)
    return mapInvestigation(response)
  },

  runInvestigation: async (id: string): Promise<{ ok: true }> => {
    if (IS_MOCK) {
      runtime.startRun(id)
      return mock({ ok: true } as const, LATENCY.redis)
    }
    await fetchJson(`/api/investigations/${id}/run`, { method: 'POST' })
    return { ok: true }
  },

  listAgents: async () => {
    if (IS_MOCK) return mock(AGENTS, LATENCY.redis)
    const response = await fetchJson<{ agents: Record<string, Json> }>('/api/agents')
    return Object.values(response.agents)
  },

  getAgentStatuses: async (id: string): Promise<AgentStatus[]> => {
    if (IS_MOCK) return mock(() => runtime.getAgents(id), LATENCY.redis)
    const response = await fetchJson<{ agents: Json[] }>(`/api/agents/statuses?inv_id=${encodeURIComponent(id)}`)
    return response.agents.map(mapAgentStatus).sort((a, b) => a.id - b.id)
  },

  rerunAgent: async (id: string, agentId: number): Promise<{ ok: true }> => {
    if (IS_MOCK) {
      runtime.rerunAgent(id, agentId)
      return mock({ ok: true } as const, LATENCY.redis)
    }
    await fetchJson(`/api/agents/${agentId}/rerun?inv_id=${encodeURIComponent(id)}`, { method: 'POST' })
    return { ok: true }
  },

  getPipelineProgress: async (id: string): Promise<PipelineProgress> => {
    if (IS_MOCK) return mock(() => runtime.getPipeline(id), LATENCY.redis)
    const [progress, tasks] = await Promise.all([
      fetchJson<Json>(`/api/pipeline/${id}/progress`),
      fetchJson<{ tasks: Json[] }>(`/api/pipeline/${id}/tasks`),
    ])
    return buildPipelineProgress(id, progress, tasks.tasks)
  },

  getFindings: async (id: string): Promise<Finding[]> => {
    if (IS_MOCK) return mock(() => runtime.getFindings(id), LATENCY.mongo)
    const response = await fetchJson<{ findings: Json[] }>(`/api/findings/${id}`)
    return response.findings.map(mapFinding)
  },

  validateFinding: async (investigationId: string, findingId: string, action: string, note?: string): Promise<Finding> => {
    if (IS_MOCK) {
      const finding = runtime.getFindings(investigationId).find((item) => item.id === findingId)
      if (!finding) throw new Error('Finding not found')
      return mock(
        {
          ...finding,
          validation: {
            action: action as ReviewAction,
            investigator: 'Insp. R. Mehra',
            timestamp: new Date().toISOString(),
            note,
          },
        },
        LATENCY.redis,
      )
    }
    const response = await fetchJson<Json>(`/api/findings/${investigationId}/${findingId}/validate`, {
      method: 'POST',
      body: JSON.stringify({ action, note }),
    })
    return mapFinding(response)
  },

  searchFindings: async (id: string, query: string): Promise<{ finding: Finding; score: number }[]> => {
    if (IS_MOCK) {
      return mock(() => {
        const q = query.trim().toLowerCase()
        const all = runtime.getFindings(id)
        if (!q) return []
        return all
          .map((finding) => {
            const hay = `${finding.title} ${finding.description} ${finding.reasoning} ${finding.type} ${finding.agent_name}`.toLowerCase()
            let score = 0
            for (const term of q.split(/\s+/)) if (hay.includes(term)) score += 1
            return { finding, score: score > 0 ? score + finding.confidence : 0 }
          })
          .filter((result) => result.score > 0)
          .sort((a, b) => b.score - a.score)
      }, LATENCY.qdrant)
    }
    const response = await fetchJson<{ results: Json[] }>(`/api/findings/${id}/search`, {
      method: 'POST',
      body: JSON.stringify({ query }),
    })
    return response.results.map((result) => {
      const finding = mapFinding(result.payload ?? result)
      return { finding, score: Number(result.score ?? result.confidence ?? 0) }
    })
  },

  getGraph: async (id: string): Promise<GraphData> => {
    if (IS_MOCK) return mock(() => buildGraph(id), LATENCY.neo4j)
    const [graph, findings] = await Promise.all([fetchJson<Json>(`/api/graph/${id}`), api.getFindings(id)])
    return mapGraph({ ...graph, investigation_id: id }, findings)
  },

  getTimeline: async (id: string): Promise<TimelineEvent[]> => {
    if (IS_MOCK) return mock(() => buildTimeline(id), LATENCY.mongo)
    const findings = await api.getFindings(id)
    return mapTimeline(findings)
  },

  getEvidenceTree: async (id: string): Promise<EvidenceNode> => {
    if (IS_MOCK) return mock(() => buildEvidenceTree(), LATENCY.minio)
    return fetchJson<EvidenceNode>(`/api/evidence/${id}/tree`)
  },

  getReport: async (id: string): Promise<Report | null> => {
    if (IS_MOCK) return mock(() => buildReport(id), LATENCY.mongo)
    const response = await fetchJson<{ report: Json | null }>(`/api/reports/${id}`)
    return mapReport(response.report)
  },

  generateReport: async (id: string): Promise<Report> => {
    if (IS_MOCK) return mock(() => buildReport(id), LATENCY.mongo)
    const response = await fetchJson<{ report: Json }>(`/api/reports/${id}/generate`, { method: 'POST' })
    return mapReport(response.report)!
  },

  saveReport: async (id: string, report: Report): Promise<Report> => {
    if (IS_MOCK) return mock(report, LATENCY.mongo)
    const response = await fetchJson<{ report: Json }>(`/api/reports/${id}`, {
      method: 'PUT',
      body: JSON.stringify(report),
    })
    return mapReport(response.report)!
  },

  getBoardSuggestions: async (id: string): Promise<BoardSuggestion[]> => {
    if (IS_MOCK) return mock(() => buildBoardSuggestions(), LATENCY.redis)
    const response = await fetchJson<{ suggestions: BoardSuggestion[] }>(`/api/board/${id}/suggestions`)
    return response.suggestions
  },

  getBoardNotes: async (id: string): Promise<BoardNote[]> => {
    if (IS_MOCK) return mock(() => buildBoardNotes(), LATENCY.mongo)
    const response = await fetchJson<{ notes: BoardNote[] }>(`/api/board/${id}/notes`)
    return response.notes
  },

  addBoardNote: async (id: string, payload: Pick<BoardNote, 'text' | 'kind' | 'author'>): Promise<BoardNote> => {
    if (IS_MOCK) {
      return mock({ id: `note-${Date.now()}`, timestamp: new Date().toISOString(), ...payload }, LATENCY.mongo)
    }
    return fetchJson<BoardNote>(`/api/board/${id}/notes`, {
      method: 'POST',
      body: JSON.stringify(payload),
    })
  },

  getBoardHistory: async (id: string): Promise<BoardHistoryEntry[]> => {
    if (IS_MOCK) return mock(() => buildBoardHistory(), LATENCY.mongo)
    const response = await fetchJson<{ history: BoardHistoryEntry[] }>(`/api/board/${id}/history`)
    return response.history
  },

  getExternalRequests: async (id: string): Promise<ExternalRequest[]> => {
    if (IS_MOCK) return mock(() => buildExternalRequests(), LATENCY.mongo)
    const response = await fetchJson<{ requests: ExternalRequest[] }>(`/api/requests/${id}`)
    return response.requests
  },

  createExternalRequest: async (id: string, payload: Omit<ExternalRequest, 'id' | 'created_at'>): Promise<ExternalRequest> => {
    if (IS_MOCK) {
      return mock({ id: `REQ-${Date.now()}`, created_at: new Date().toISOString(), ...payload }, LATENCY.mongo)
    }
    return fetchJson<ExternalRequest>(`/api/requests/${id}`, {
      method: 'POST',
      body: JSON.stringify(payload),
    })
  },

  updateExternalRequest: async (id: string, requestId: string, payload: Partial<ExternalRequest>): Promise<ExternalRequest> => {
    if (IS_MOCK) {
      return mock({ id: requestId, created_at: new Date().toISOString(), ...payload } as ExternalRequest, LATENCY.mongo)
    }
    return fetchJson<ExternalRequest>(`/api/requests/${id}/${requestId}`, {
      method: 'PUT',
      body: JSON.stringify(payload),
    })
  },

  deleteExternalRequest: async (id: string, requestId: string): Promise<{ deleted: true }> => {
    if (IS_MOCK) return mock({ deleted: true } as const, LATENCY.mongo)
    return fetchJson<{ deleted: true }>(`/api/requests/${id}/${requestId}`, { method: 'DELETE' })
  },
}
