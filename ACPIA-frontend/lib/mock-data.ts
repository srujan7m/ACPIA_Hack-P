import { AGENTS, agentName } from '@/lib/agents'
import type {
  AgentStatus,
  BoardHistoryEntry,
  BoardNote,
  BoardSuggestion,
  EvidenceNode,
  ExternalRequest,
  Finding,
  GraphData,
  GraphEdge,
  GraphNode,
  Investigation,
  PipelineProgress,
  Report,
  TimelineEvent,
  TimelineEventType,
} from '@/types'

/** Small deterministic PRNG so SSR and client render identical mock data. */
function mulberry32(seed: number) {
  return function () {
    seed |= 0
    seed = (seed + 0x6d2b79f5) | 0
    let t = Math.imul(seed ^ (seed >>> 15), 1 | seed)
    t = (t + Math.imul(t ^ (t >>> 7), 61 | t)) ^ t
    return ((t ^ (t >>> 14)) >>> 0) / 4294967296
  }
}

export const PRIMARY_ID = 'INV-A1B2C3D4E5F6'

export const INVESTIGATIONS: Investigation[] = [
  {
    id: PRIMARY_ID,
    title: 'Operation Nightingale',
    description:
      'Suspected online grooming and image-sharing network operating across two messaging platforms. Single seized Android device, multi-account correlation in progress.',
    victim_age: 13,
    primary_language: 'Hindi',
    suspect_count: 3,
    status: 'Validation',
    evidence_hash: 'a1b2c3d4e5f60718293a4b5c6d7e8f90112233445566778899aabbccddeeff00',
    risk_level: 'critical',
    risk_score: 0.87,
    created_at: '2026-07-24T09:12:00Z',
    updated_at: '2026-07-29T16:40:00Z',
    completed_at: null,
    case_reference: 'CR-2026-0731-PS-CYBER',
    lead_investigator: 'Insp. R. Mehra',
    assigned_investigators: ['Insp. R. Mehra', 'SI A. Banerjee', 'DC P. Nair'],
  },
  {
    id: 'INV-77FF20CD91AB',
    title: 'Operation Willow',
    description:
      'Financial coercion linked to a compromised UPI account. Awaiting second device import before pattern detection can complete.',
    victim_age: 15,
    primary_language: 'Bengali',
    suspect_count: 1,
    status: 'AI Analysis',
    evidence_hash: '77ff20cd91ab00c1d2e3f4a5b6c7d8e9fa0b1c2d3e4f5061728394a5b6c7d8e9',
    risk_level: 'high',
    risk_score: 0.71,
    created_at: '2026-07-28T11:05:00Z',
    updated_at: '2026-07-31T08:22:00Z',
    completed_at: null,
    case_reference: 'CR-2026-0728-PS-CYBER',
    lead_investigator: 'Insp. S. Iyer',
    assigned_investigators: ['Insp. S. Iyer', 'SI M. Rao'],
  },
  {
    id: 'INV-3C0FA1229E44',
    title: 'Operation Harbor',
    description:
      'Cross-border contact identification. Report approved and archived pending external data responses.',
    victim_age: 12,
    primary_language: 'English',
    suspect_count: 2,
    status: 'Approved',
    evidence_hash: '3c0fa1229e44aa55bb66cc77dd88ee99ff001122334455667788990011223344',
    risk_level: 'medium',
    risk_score: 0.44,
    created_at: '2026-06-30T14:00:00Z',
    updated_at: '2026-07-20T10:00:00Z',
    completed_at: '2026-07-20T10:00:00Z',
    case_reference: 'CR-2026-0630-PS-CYBER',
    lead_investigator: 'Insp. D. Kapoor',
    assigned_investigators: ['Insp. D. Kapoor'],
  },
  {
    id: 'INV-9BE1440022FC',
    title: 'Operation Aspen',
    description: 'New intake. Evidence package uploaded, integrity verification not yet started.',
    victim_age: null,
    primary_language: 'Unknown',
    suspect_count: 0,
    status: 'Draft',
    evidence_hash: '',
    risk_level: 'none',
    risk_score: 0,
    created_at: '2026-07-31T07:50:00Z',
    updated_at: '2026-07-31T07:50:00Z',
    completed_at: null,
    case_reference: 'CR-2026-0731-PS-CYBER-2',
    lead_investigator: 'Insp. R. Mehra',
    assigned_investigators: ['Insp. R. Mehra'],
  },
]

// ---- Agents (initial idle roster; simulator drives live states) ----------

export function initialAgentStatuses(): AgentStatus[] {
  return AGENTS.map((a) => ({
    id: a.id,
    name: a.name,
    layer: a.layer,
    state: 'idle',
    progress: 0,
    current_task: null,
    last_finding_id: null,
    error: null,
  }))
}

/** A partially-completed snapshot for the primary (already-analyzed) case. */
export function primaryAgentStatuses(): AgentStatus[] {
  const rng = mulberry32(42)
  return AGENTS.map((a) => {
    let state: AgentStatus['state'] = 'completed'
    let progress = 100
    if (a.id === 24) state = 'failed'
    else if (a.id === 43) state = 'dead'
    else if (a.id === 44) state = 'skipped'
    else if (a.id === 45) state = 'queued'
    if (state === 'failed' || state === 'dead') progress = Math.floor(rng() * 60) + 20
    if (state === 'skipped' || state === 'queued') progress = 0
    return {
      id: a.id,
      name: a.name,
      layer: a.layer,
      state,
      progress,
      current_task:
        state === 'failed'
          ? 'Video decode error on 3 files'
          : state === 'dead'
            ? 'Repeated APK unpack failure'
            : state === 'skipped'
              ? 'No voice-assistant data in evidence set'
              : null,
      last_finding_id: state === 'completed' ? findingIdFor(a.id) : null,
      error:
        a.id === 24
          ? 'ffprobe returned non-zero exit for 3 of 214 video files'
          : a.id === 43
            ? 'APK container corrupted; unrecoverable after 3 retries'
            : null,
    }
  })
}

function findingIdFor(agentId: number) {
  return `F-${agentId}-20260729-${(agentId * 733).toString(16).toUpperCase().padStart(8, '0').slice(0, 8)}`
}

// ---- Pipeline (Section 8 exact topology) ---------------------------------

export function buildPipeline(id: string, completed: boolean): PipelineProgress {
  const p = (v: number) => (completed ? 100 : v)
  const stepState = (v: number): PipelineProgress['steps'][number]['state'] =>
    completed ? 'completed' : v === 0 ? 'pending' : v === 100 ? 'completed' : 'running'
  return {
    investigation_id: id,
    started_at: completed ? '2026-07-29T14:00:00Z' : null,
    current_step: completed ? 7 : 0,
    total_findings: completed ? 22 : 0,
    steps: [
      {
        step: 1,
        name: 'Hash Verification',
        estimate_seconds: 8,
        progress: p(0),
        state: stepState(completed ? 100 : 0),
      },
      {
        step: 2,
        name: 'Foundational Analysis',
        estimate_seconds: 67,
        progress: p(0),
        state: stepState(completed ? 100 : 0),
        tracks: [
          { label: 'Device / App', agents: [7, 8, 9, 10, 12, 14], progress: p(0) },
          { label: 'Content', agents: [18, 19, 20, 21, 24, 25, 26, 27], progress: p(0) },
          { label: 'Security / Banking', agents: [38, 39, 40, 42, 43], progress: p(0) },
        ],
      },
      {
        step: 3,
        name: 'Communication & Audio',
        estimate_seconds: 89,
        progress: p(0),
        state: stepState(completed ? 100 : 0),
        tracks: [
          { label: 'Messaging', agents: [13, 15, 16, 17], progress: p(0) },
          { label: 'Audio', agents: [22, 23, 44], progress: p(0) },
          { label: 'Activity', agents: [28], progress: p(0) },
        ],
      },
      {
        step: 4,
        name: 'Entity Pipeline',
        estimate_seconds: 112,
        progress: p(0),
        state: stepState(completed ? 100 : 0),
        tracks: [{ label: 'Sequential 29 → 30 → 31', agents: [29, 30, 31], progress: p(0) }],
      },
      {
        step: 5,
        name: 'Pattern Detection',
        estimate_seconds: 56,
        progress: p(0),
        state: stepState(completed ? 100 : 0),
        tracks: [{ label: 'Parallel', agents: [32, 33, 34], progress: p(0) }],
      },
      {
        step: 6,
        name: 'Risk & Report',
        estimate_seconds: 89,
        progress: p(0),
        state: stepState(completed ? 100 : 0),
        tracks: [{ label: 'Parallel', agents: [35, 36, 37], progress: p(0) }],
      },
      {
        step: 7,
        name: 'External Requests',
        estimate_seconds: 12,
        progress: 0,
        state: completed ? 'awaiting_human' : 'pending',
        tracks: [{ label: 'Agent 45 — drafts only', agents: [45], progress: 0 }],
      },
    ],
  }
}

// ---- Findings ------------------------------------------------------------

const FINDINGS_SEED: Omit<Finding, 'investigation_id'>[] = [
  {
    id: 'F-29-20260729-A1B2C3D4',
    agent_id: 29,
    agent_name: agentName(29),
    type: 'entity',
    title: 'Primary account "raju_gamerz" linked to device owner',
    description:
      'Extracted a recurring username across three applications resolving to a single account holder. Username co-occurs with the device IMEI in app login metadata.',
    confidence: 0.91,
    risk_level: 'high',
    evidence_ids: ['E-102', 'E-118', 'E-331'],
    source_paths: ['accounts/app_accounts.json', 'databases/whatsapp/wa.db'],
    method: 'Cross-application identifier resolution over login and account tables.',
    limitations: 'Shared device use by multiple people cannot be excluded from metadata alone.',
    alternative_interpretations: ['A second household member reused the same account on this device.'],
    reasoning:
      'The identifier appears in 3 independent application stores with matching recovery email and consistent session timestamps.',
    cross_refs: [
      { finding_id: 'F-30-20260729-2233AABB', reference_type: 'supports' },
      { finding_id: 'F-31-20260729-55AA77CC', reference_type: 'extends' },
    ],
    created_at: '2026-07-29T14:31:00Z',
    validation: { action: 'accept', investigator: 'Insp. R. Mehra', timestamp: '2026-07-29T15:02:00Z' },
  },
  {
    id: 'F-30-20260729-2233AABB',
    agent_id: 30,
    agent_name: agentName(30),
    type: 'relationship',
    title: 'Sustained contact between suspect account and victim account',
    description:
      'Identified 214 message exchanges over 26 days between the primary account and a second account whose registered age indicates a minor.',
    confidence: 0.84,
    risk_level: 'critical',
    evidence_ids: ['E-331', 'E-402', 'E-414'],
    source_paths: ['databases/whatsapp/wa.db', 'communication/chats/'],
    method: 'Conversation graph construction from messaging database threads.',
    limitations: 'Message content language mix required machine translation; nuance may be lost.',
    alternative_interpretations: ['Contact may be a peer of similar age with an inaccurate profile.'],
    reasoning:
      'Bidirectional messaging cadence and escalation pattern is consistent with sustained one-to-one contact.',
    cross_refs: [
      { finding_id: 'F-16-20260729-90ABCDEF', reference_type: 'supports' },
      { finding_id: 'F-34-20260729-DEAD0001', reference_type: 'correlates' },
    ],
    created_at: '2026-07-29T14:44:00Z',
    validation: null,
  },
  {
    id: 'F-19-20260729-A1B2C3D4',
    agent_id: 19,
    agent_name: agentName(19),
    type: 'media',
    title: 'EXIF GPS on 6 images places device at a school perimeter',
    description:
      'Six images in DCIM carry GPS EXIF tags clustering within 40m of a mapped primary school between 15:10–15:40 on multiple days.',
    confidence: 0.77,
    risk_level: 'high',
    evidence_ids: ['E-508', 'E-509', 'E-510', 'E-511', 'E-512', 'E-513'],
    source_paths: ['files/dcim/', 'databases/media_store.db'],
    method: 'EXIF extraction and geospatial clustering against OpenStreetMap POI layer.',
    limitations: 'EXIF timestamps rely on device clock, which was not independently verified.',
    alternative_interpretations: ['Device owner may live or work adjacent to the location.'],
    reasoning: 'Repeated presence in a narrow window aligns spatially and temporally across 4 days.',
    cross_refs: [{ finding_id: 'F-27-20260729-C0FFEE11', reference_type: 'correlates' }],
    created_at: '2026-07-29T14:20:00Z',
    validation: { action: 'investigate_further', investigator: 'SI A. Banerjee', timestamp: '2026-07-29T15:30:00Z', note: 'Confirm clock drift against carrier records.' },
  },
  {
    id: 'F-16-20260729-90ABCDEF',
    agent_id: 16,
    agent_name: agentName(16),
    type: 'communication',
    title: 'Grooming-consistent language escalation detected',
    description:
      'Conversation analysis flags a shift from casual to secrecy-seeking and gift-offering language over the contact window.',
    confidence: 0.68,
    risk_level: 'critical',
    evidence_ids: ['E-331', 'E-420'],
    source_paths: ['communication/chats/thread_88.json'],
    method: 'Sequence classification over translated message turns.',
    limitations: 'Interpretive; requires human review. Not a legal determination.',
    alternative_interpretations: ['Idiomatic phrasing in the source language may inflate the signal.'],
    reasoning: 'Escalation markers cluster after initial rapport-building turns, a documented pattern.',
    cross_refs: [{ finding_id: 'F-30-20260729-2233AABB', reference_type: 'supports' }],
    created_at: '2026-07-29T14:39:00Z',
    validation: null,
  },
  {
    id: 'F-34-20260729-DEAD0001',
    agent_id: 34,
    agent_name: agentName(34),
    type: 'anomaly',
    title: 'Bulk deletion event 40 minutes before seizure',
    description:
      'A cluster of 312 media and message deletions occurred within a 6-minute span shortly before the device was seized.',
    confidence: 0.72,
    risk_level: 'high',
    evidence_ids: ['E-701', 'E-702'],
    source_paths: ['logs/system.log', 'databases/media_store.db'],
    method: 'Deletion-event temporal clustering from filesystem and app logs.',
    limitations: 'Automated cache clearing can produce similar signatures.',
    alternative_interpretations: ['A routine storage-cleanup app may have triggered the deletions.'],
    reasoning: 'Volume and timing relative to seizure exceed the baseline deletion rate by 40x.',
    cross_refs: [{ finding_id: 'F-30-20260729-2233AABB', reference_type: 'correlates' }],
    created_at: '2026-07-29T15:01:00Z',
    validation: null,
  },
  {
    id: 'F-35-20260729-BEEF0002',
    agent_id: 35,
    agent_name: agentName(35),
    type: 'risk',
    title: 'Composite risk assessment: CRITICAL',
    description:
      'Fusion of contact pattern, language escalation, location proximity and deletion anomaly yields a critical composite risk score.',
    confidence: 0.8,
    risk_level: 'critical',
    evidence_ids: ['E-331', 'E-508', 'E-701'],
    source_paths: [],
    method: 'Weighted fusion of contributing findings with human-tunable weights.',
    limitations: 'Score is decision-support only and must not be read as a legal conclusion.',
    alternative_interpretations: ['Individual signals, taken alone, are each below the critical threshold.'],
    reasoning: 'The co-occurrence of four independent high-risk signals drives the composite upward.',
    cross_refs: [
      { finding_id: 'F-30-20260729-2233AABB', reference_type: 'derives_from' },
      { finding_id: 'F-16-20260729-90ABCDEF', reference_type: 'derives_from' },
      { finding_id: 'F-19-20260729-A1B2C3D4', reference_type: 'derives_from' },
    ],
    created_at: '2026-07-29T15:20:00Z',
    validation: null,
  },
  {
    id: 'F-24-20260729-FA11ED03',
    agent_id: 24,
    agent_name: agentName(24),
    type: 'media',
    title: 'Possible synthetic media — contradicts image authenticity claim',
    description:
      'Two images show generative-model artifacts inconsistent with the camera sensor profile, contradicting their DCIM provenance.',
    confidence: 0.52,
    risk_level: 'medium',
    evidence_ids: ['E-560', 'E-561'],
    source_paths: ['files/dcim/'],
    method: 'Frequency-domain and sensor-noise residual analysis.',
    limitations: 'Heavy compression can mimic synthetic-media artifacts; low confidence.',
    alternative_interpretations: ['Images may be re-saved screenshots rather than synthetic.'],
    reasoning: 'Noise residuals diverge from the device sensor fingerprint established by Agent 19.',
    cross_refs: [{ finding_id: 'F-19-20260729-A1B2C3D4', reference_type: 'contradicts' }],
    created_at: '2026-07-29T14:52:00Z',
    validation: null,
  },
  {
    id: 'F-41-20260729-CA5H0004',
    agent_id: 41,
    agent_name: agentName(41),
    type: 'financial',
    title: 'Recurring small UPI transfers to a single beneficiary',
    description:
      'Eleven transfers between INR 200–500 to one UPI handle align temporally with gift-offering messages.',
    confidence: 0.74,
    risk_level: 'high',
    evidence_ids: ['E-640', 'E-641'],
    source_paths: ['databases/upi/transactions.db'],
    method: 'Transaction extraction and beneficiary clustering.',
    limitations: 'UPI handle ownership requires an external data request to confirm.',
    alternative_interpretations: ['Transfers could relate to an unrelated peer-to-peer arrangement.'],
    reasoning: 'Transfer timing correlates with the escalation window identified in the conversation analysis.',
    cross_refs: [{ finding_id: 'F-16-20260729-90ABCDEF', reference_type: 'correlates' }],
    created_at: '2026-07-29T15:10:00Z',
    validation: { action: 'accept', investigator: 'DC P. Nair', timestamp: '2026-07-29T16:00:00Z' },
  },
  {
    id: 'F-27-20260729-C0FFEE11',
    agent_id: 27,
    agent_name: agentName(27),
    type: 'location',
    title: 'Location history corroborates image GPS cluster',
    description:
      'App-derived location history independently places the device near the school perimeter on the same afternoons.',
    confidence: 0.7,
    risk_level: 'medium',
    evidence_ids: ['E-480', 'E-481'],
    source_paths: ['location/history.json'],
    method: 'Location-history parsing and spatial join with the image GPS cluster.',
    limitations: 'Coarse cell-tower fixes reduce precision to ~150m in parts of the window.',
    alternative_interpretations: ['Location signal may reflect a nearby transit route rather than a stop.'],
    reasoning: 'Two independent location sources converge on the same place and time.',
    cross_refs: [{ finding_id: 'F-19-20260729-A1B2C3D4', reference_type: 'supports' }],
    created_at: '2026-07-29T14:26:00Z',
    validation: null,
  },
  {
    id: 'F-11-20260729-0FACE005',
    agent_id: 11,
    agent_name: agentName(11),
    type: 'device',
    title: 'Evidence package integrity verified',
    description: 'All 10,412 files matched their SHA-256 checksums in manifest.json. No tampering detected.',
    confidence: 0.99,
    risk_level: 'none',
    evidence_ids: ['E-1'],
    source_paths: ['manifest.json', 'checksums.json'],
    method: 'Per-file SHA-256 recomputation against the manifest.',
    limitations: 'Verifies package integrity only, not the truthfulness of the underlying data.',
    alternative_interpretations: [],
    reasoning: 'Every recomputed digest matched; the package is intact as delivered by the Ingestor.',
    cross_refs: [],
    created_at: '2026-07-29T14:01:00Z',
    validation: { action: 'accept', investigator: 'Insp. R. Mehra', timestamp: '2026-07-29T14:05:00Z' },
  },
]

export function buildFindings(id: string): Finding[] {
  // Fan the seed set out to ~22 by generating additional lower-signal findings.
  const base = FINDINGS_SEED.map((f) => ({ ...f, investigation_id: id }))
  const rng = mulberry32(7)
  const extraAgents = [8, 12, 13, 15, 20, 25, 26, 28, 32, 33, 39, 42]
  const types: Finding['type'][] = ['device', 'communication', 'timeline', 'location', 'media', 'anomaly']
  const extras: Finding[] = extraAgents.map((agent, i) => {
    const conf = 0.4 + rng() * 0.5
    return {
      id: `F-${agent}-20260729-${(agent * 4099 + i).toString(16).toUpperCase().padStart(8, '0').slice(0, 8)}`,
      investigation_id: id,
      agent_id: agent,
      agent_name: agentName(agent),
      type: types[i % types.length],
      title: `${agentName(agent)} supporting observation ${i + 1}`,
      description:
        'Secondary observation contributing corroborating context to the primary findings. Retained for completeness and audit traceability.',
      confidence: Math.round(conf * 100) / 100,
      risk_level: conf > 0.75 ? 'medium' : 'low',
      evidence_ids: [`E-${100 + i * 7}`, `E-${140 + i * 3}`],
      source_paths: ['databases/index.db'],
      method: 'Automated extraction with verification-gate pass.',
      limitations: 'Corroborating only; not independently sufficient for a conclusion.',
      alternative_interpretations: ['Signal may be incidental to unrelated device activity.'],
      reasoning: 'Included because it strengthens or contextualizes a higher-signal finding.',
      cross_refs: [{ finding_id: 'F-35-20260729-BEEF0002', reference_type: 'references' }],
      created_at: `2026-07-29T14:${(10 + i).toString().padStart(2, '0')}:00Z`,
      validation: null,
    }
  })
  return [...base, ...extras]
}

// ---- Graph ---------------------------------------------------------------

export function buildGraph(id: string): GraphData {
  const nodes: GraphNode[] = [
    { id: 'n1', label: 'raju_gamerz', type: 'Username', confidence: 0.91, finding_ids: ['F-29-20260729-A1B2C3D4'], evidence_count: 8, source: 'ai', updated_count: 3 },
    { id: 'n2', label: 'Device: SM-G991B', type: 'Device', confidence: 0.99, finding_ids: ['F-11-20260729-0FACE005'], evidence_count: 42, source: 'ai', updated_count: 1 },
    { id: 'n3', label: '+91 98••• ••210', type: 'Phone', confidence: 0.88, finding_ids: ['F-30-20260729-2233AABB'], evidence_count: 12, source: 'ai', updated_count: 2 },
    { id: 'n4', label: 'victim_acct_02', type: 'Account', confidence: 0.82, finding_ids: ['F-30-20260729-2233AABB'], evidence_count: 6, source: 'ai', updated_count: 2 },
    { id: 'n5', label: 'WhatsApp', type: 'App', confidence: 0.95, finding_ids: [], evidence_count: 20, source: 'ai', updated_count: 1 },
    { id: 'n6', label: 'Telegram', type: 'App', confidence: 0.9, finding_ids: [], evidence_count: 14, source: 'ai', updated_count: 1 },
    { id: 'n7', label: 'School perimeter', type: 'Location', confidence: 0.77, finding_ids: ['F-19-20260729-A1B2C3D4', 'F-27-20260729-C0FFEE11'], evidence_count: 8, source: 'ai', updated_count: 2 },
    { id: 'n8', label: 'raju.g@mail.com', type: 'Email', confidence: 0.86, finding_ids: ['F-29-20260729-A1B2C3D4'], evidence_count: 5, source: 'ai', updated_count: 1 },
    { id: 'n9', label: 'UPI: nite****@okaxis', type: 'Account', confidence: 0.74, finding_ids: ['F-41-20260729-CA5H0004'], evidence_count: 11, source: 'ai', updated_count: 1 },
    { id: 'n10', label: 'IMG cluster (DCIM)', type: 'File', confidence: 0.77, finding_ids: ['F-19-20260729-A1B2C3D4'], evidence_count: 6, source: 'ai', updated_count: 1 },
    { id: 'n11', label: 'Associate "vicky_44"', type: 'Username', confidence: 0.61, finding_ids: [], evidence_count: 3, source: 'investigator', updated_count: 0 },
    { id: 'n12', label: 'Suspected same person', type: 'Person', confidence: 0.65, finding_ids: [], evidence_count: 2, source: 'investigator', updated_count: 0 },
  ]
  const edges: GraphEdge[] = [
    { id: 'e1', source: 'n2', target: 'n1', type: 'USES', confidence: 0.91, evidence_ids: ['E-102'], creation_source: 'ai', validation: { action: 'accept', investigator: 'Insp. R. Mehra', timestamp: '2026-07-29T15:02:00Z' }, review_history: [] },
    { id: 'e2', source: 'n1', target: 'n8', type: 'HAS_ACCOUNT', confidence: 0.86, evidence_ids: ['E-118'], creation_source: 'ai', validation: null, review_history: [] },
    { id: 'e3', source: 'n1', target: 'n3', type: 'OWNS', confidence: 0.83, evidence_ids: ['E-120'], creation_source: 'ai', validation: null, review_history: [] },
    { id: 'e4', source: 'n1', target: 'n4', type: 'COMMUNICATES_WITH', confidence: 0.84, evidence_ids: ['E-331', 'E-402'], creation_source: 'ai', validation: null, review_history: [] },
    { id: 'e5', source: 'n1', target: 'n5', type: 'HAS_ACCOUNT', confidence: 0.95, evidence_ids: ['E-150'], creation_source: 'ai', validation: null, review_history: [] },
    { id: 'e6', source: 'n1', target: 'n6', type: 'HAS_ACCOUNT', confidence: 0.9, evidence_ids: ['E-151'], creation_source: 'ai', validation: null, review_history: [] },
    { id: 'e7', source: 'n2', target: 'n10', type: 'CONTAINS', confidence: 0.99, evidence_ids: ['E-508'], creation_source: 'ai', validation: null, review_history: [] },
    { id: 'e8', source: 'n10', target: 'n7', type: 'CREATED_AT', confidence: 0.77, evidence_ids: ['E-508'], creation_source: 'ai', validation: null, review_history: [] },
    { id: 'e9', source: 'n1', target: 'n9', type: 'TRANSACTED', confidence: 0.74, evidence_ids: ['E-640'], creation_source: 'ai', validation: null, review_history: [] },
    { id: 'e10', source: 'n4', target: 'n9', type: 'TRANSACTED', confidence: 0.68, evidence_ids: ['E-641'], creation_source: 'ai', validation: null, review_history: [] },
    { id: 'e11', source: 'n11', target: 'n1', type: 'CONNECTED_TO', confidence: 0.61, evidence_ids: ['E-210'], creation_source: 'investigator', validation: { action: 'accept', investigator: 'SI A. Banerjee', timestamp: '2026-07-30T09:00:00Z', note: 'Manual link pending external confirmation.' }, review_history: [], note: 'Added by SI A. Banerjee — hypothesis under review.' },
    { id: 'e12', source: 'n12', target: 'n1', type: 'BELONGS_TO', confidence: 0.65, evidence_ids: [], creation_source: 'investigator', validation: null, review_history: [], note: 'Added by Insp. R. Mehra — provisional identity merge.' },
  ]
  return { investigation_id: id, nodes, edges }
}

// ---- Timeline ------------------------------------------------------------

export function buildTimeline(id: string, count = 320): TimelineEvent[] {
  const rng = mulberry32(1234)
  const types: TimelineEventType[] = ['message', 'call', 'location', 'photo', 'video', 'browser', 'transaction', 'audio', 'app_usage', 'system', 'network']
  const start = new Date('2026-07-01T08:00:00Z').getTime()
  const events: TimelineEvent[] = []
  for (let i = 0; i < count; i++) {
    const type = types[Math.floor(rng() * types.length)]
    const ts = new Date(start + Math.floor(rng() * 28 * 24 * 60 * 60 * 1000)).toISOString()
    events.push({
      id: `T-${i + 1}`,
      type,
      title: timelineTitle(type, i),
      timestamp: ts,
      entity_ids: [`n${1 + Math.floor(rng() * 12)}`],
      finding_ids: rng() > 0.7 ? ['F-30-20260729-2233AABB'] : [],
      evidence_ids: [`E-${100 + Math.floor(rng() * 600)}`],
      confidence: Math.round((0.4 + rng() * 0.55) * 100) / 100,
    })
  }
  return events.sort((a, b) => a.timestamp.localeCompare(b.timestamp))
}

function timelineTitle(type: TimelineEventType, i: number): string {
  const map: Record<TimelineEventType, string> = {
    message: 'Message exchanged on WhatsApp',
    call: 'Voice call placed',
    location: 'Location fix recorded',
    photo: 'Photo captured (DCIM)',
    video: 'Video recorded',
    browser: 'Web page visited',
    transaction: 'UPI transaction',
    audio: 'Audio file created',
    app_usage: 'App session',
    system: 'System event',
    network: 'Network connection',
  }
  return `${map[type]} #${i + 1}`
}

// ---- Evidence tree (Section 7 contract) ----------------------------------

export function buildEvidenceTree(): EvidenceNode {
  const file = (name: string, mime: string, size: number, verified: boolean | null = true): EvidenceNode => ({
    path: name,
    name: name.split('/').pop() || name,
    kind: 'file',
    mime,
    size,
    sha256: hashish(name),
    verified,
  })
  const dir = (name: string, children: EvidenceNode[]): EvidenceNode => ({ path: name, name, kind: 'dir', children })
  return dir('evidence.zip', [
    file('manifest.json', 'application/json', 48213),
    file('checksums.json', 'application/json', 91002),
    dir('device', [file('device/device_info.json', 'application/json', 3120), file('device/build.prop', 'text/plain', 8800)]),
    dir('communication', [
      dir('communication/sms', [file('communication/sms/inbox.json', 'application/json', 220144)]),
      dir('communication/calls', [file('communication/calls/call_log.json', 'application/json', 44120)]),
      dir('communication/chats', [file('communication/chats/thread_88.json', 'application/json', 512044, null)]),
    ]),
    dir('browser', [file('browser/history.json', 'application/json', 120432)]),
    dir('location', [file('location/history.json', 'application/json', 340221)]),
    dir('wifi', [file('wifi/known_networks.json', 'application/json', 8123)]),
    dir('bluetooth', [file('bluetooth/paired.json', 'application/json', 3211)]),
    dir('accounts', [file('accounts/app_accounts.json', 'application/json', 15442)]),
    dir('calendar', [file('calendar/events.json', 'application/json', 9120)]),
    dir('files', [
      dir('files/dcim', [
        file('files/dcim/IMG_0508.jpg', 'image/jpeg', 3402113),
        file('files/dcim/IMG_0509.jpg', 'image/jpeg', 2988110),
        file('files/dcim/IMG_0560.jpg', 'image/jpeg', 1502110, false),
      ]),
      dir('files/downloads', [file('files/downloads/receipt.pdf', 'application/pdf', 88213)]),
      dir('files/documents', [file('files/documents/notes.txt', 'text/plain', 2201)]),
      dir('files/app_media', [file('files/app_media/voice_0021.opus', 'audio/opus', 120334)]),
    ]),
    dir('databases', [file('databases/whatsapp/wa.db', 'application/octet-stream', 8421330), file('databases/media_store.db', 'application/octet-stream', 2201441)]),
    dir('logs', [file('logs/system.log', 'text/plain', 1202113)]),
    dir('notifications', [file('notifications/history.json', 'application/json', 44021)]),
    dir('clipboard', [file('clipboard/history.json', 'application/json', 2201)]),
  ])
}

function hashish(seed: string): string {
  let h = 0
  for (let i = 0; i < seed.length; i++) h = (Math.imul(31, h) + seed.charCodeAt(i)) | 0
  const base = (h >>> 0).toString(16)
  return (base + base + base + base + base + base + base + base).slice(0, 64)
}

// ---- Board ---------------------------------------------------------------

export function buildBoardSuggestions(): BoardSuggestion[] {
  return [
    { id: 's1', type: 'possible_duplicate', what_changed: 'Usernames "raju_gamerz" and "vicky_44" may be the same person.', why_it_matters: 'Merging would consolidate the contact graph and clarify the primary actor.', evidence_ids: ['E-102', 'E-210'], confidence: 0.63, potential_impact: 'Affects 4 relationships and 1 report section.', status: 'open' },
    { id: 's2', type: 'timeline_conflict', what_changed: 'Image EXIF time conflicts with location-history fix by 22 minutes.', why_it_matters: 'Could indicate device clock drift affecting several timeline findings.', evidence_ids: ['E-508', 'E-480'], confidence: 0.58, potential_impact: 'May shift 6 timeline events.', status: 'open' },
    { id: 's3', type: 'hidden_relationship', what_changed: 'A shared Wi-Fi network links the device to a second account.', why_it_matters: 'Suggests a physical co-location not yet on the board.', evidence_ids: ['E-330'], confidence: 0.71, potential_impact: 'Adds 1 relationship.', status: 'open' },
    { id: 's4', type: 'repeated_communication', what_changed: 'Repeated late-night call pattern to one number.', why_it_matters: 'Reinforces the sustained-contact finding.', evidence_ids: ['E-402'], confidence: 0.66, potential_impact: 'Strengthens F-30.', status: 'open' },
    { id: 's5', type: 'behavior_anomaly', what_changed: 'Coordinated deletion across two apps within 6 minutes.', why_it_matters: 'Anti-forensic behavior relevant to intent.', evidence_ids: ['E-701', 'E-702'], confidence: 0.72, potential_impact: 'Supports F-34.', status: 'open' },
  ]
}

export function buildBoardNotes(): BoardNote[] {
  return [
    { id: 'note1', author: 'Insp. R. Mehra', timestamp: '2026-07-30T09:14:00Z', text: 'Confirm whether the second account belongs to a peer before treating contact as grooming.', kind: 'question' },
    { id: 'note2', author: 'SI A. Banerjee', timestamp: '2026-07-30T10:02:00Z', text: 'Requested carrier records to verify device clock drift on the image cluster.', kind: 'follow_up' },
    { id: 'note3', author: 'DC P. Nair', timestamp: '2026-07-30T11:20:00Z', text: 'UPI beneficiary handle needs an external data request to SBI for KYC.', kind: 'follow_up' },
    { id: 'note4', author: 'Insp. R. Mehra', timestamp: '2026-07-30T12:00:00Z', text: 'Assumption: single device user. Revisit if household members share it.', kind: 'assumption' },
  ]
}

export function buildBoardHistory(): BoardHistoryEntry[] {
  return [
    { id: 'h1', action: 'Relationship approved', target: 'raju_gamerz USES SM-G991B', investigator: 'Insp. R. Mehra', timestamp: '2026-07-29T15:02:00Z' },
    { id: 'h2', action: 'Manual relationship added', target: 'vicky_44 CONNECTED_TO raju_gamerz', investigator: 'SI A. Banerjee', timestamp: '2026-07-30T09:00:00Z' },
    { id: 'h3', action: 'Note added', target: 'Peer-verification question', investigator: 'Insp. R. Mehra', timestamp: '2026-07-30T09:14:00Z' },
    { id: 'h4', action: 'Suggestion rejected', target: 'Suggested split of victim_acct_02', investigator: 'SI A. Banerjee', timestamp: '2026-07-30T10:40:00Z' },
    { id: 'h5', action: 'Entities grouped', target: 'Primary Suspects zone', investigator: 'Insp. R. Mehra', timestamp: '2026-07-30T11:05:00Z' },
  ]
}

// ---- Report --------------------------------------------------------------

export function buildReport(id: string): Report {
  const section = (sid: string, title: string, content: string, findings: string[], by: 'ai' | 'investigator', editedBy?: string): Report['sections'][number] => ({ id: sid, title, content, finding_ids: findings, authored_by: by, edited_by: editedBy })
  return {
    id: 'RPT-INV-A1B2C3D4E5F6-v3',
    investigation_id: id,
    version: 3,
    status: 'draft',
    sections: [
      section('cover', 'Cover Page', 'Operation Nightingale — Investigation INV-A1B2C3D4E5F6. Case CR-2026-0731-PS-CYBER. Lead: Insp. R. Mehra.', [], 'ai'),
      section('exec', 'Executive Summary', 'Analysis of a single seized Android device identified a primary account in sustained contact with a second account associated with a minor. Contact shows language escalation consistent with grooming, corroborated by location proximity to a school and recurring small financial transfers. Composite risk is assessed CRITICAL. All conclusions remain provisional pending investigator validation.', ['F-35-20260729-BEEF0002', 'F-30-20260729-2233AABB'], 'ai'),
      section('scope', 'Investigation Scope', 'Scope limited to the contents of evidence.zip verified under Finding F-11. No external data has yet been received.', ['F-11-20260729-0FACE005'], 'ai'),
      section('evidence', 'Evidence Overview', '10,412 files across 15 categories; integrity verified 100% against manifest.json.', ['F-11-20260729-0FACE005'], 'ai'),
      section('entity', 'Entity Analysis', 'Primary account "raju_gamerz" resolves to the device owner across three applications.', ['F-29-20260729-A1B2C3D4'], 'investigator', 'Insp. R. Mehra'),
      section('relationship', 'Relationship Analysis', 'Bidirectional messaging with victim_acct_02 over 26 days (214 exchanges).', ['F-30-20260729-2233AABB'], 'ai'),
      section('timeline', 'Timeline Reconstruction', 'Contact and location events reconstructed across the 1–29 July window; one bulk-deletion anomaly noted immediately before seizure.', ['F-34-20260729-DEAD0001'], 'ai'),
      section('behaviour', 'Behavioral Observations', 'Observed Behaviour: escalation of message intimacy. Interpretation: consistent with documented grooming stages. Investigator Conclusion: pending validation.', ['F-16-20260729-90ABCDEF'], 'ai'),
      section('outstanding', 'Outstanding Questions', 'Is victim_acct_02 confirmed to be a minor? Is the UPI beneficiary the same actor? Was the device clock accurate?', [], 'investigator', 'SI A. Banerjee'),
    ],
    metrics: {
      evidence_coverage: 0.82,
      citation_completeness: 0.76,
      validated_findings_pct: 0.36,
      human_approval_rate: 0.5,
      outstanding_questions: 3,
      timeline_completeness: 0.68,
      relationship_validation_rate: 0.33,
    },
  }
}

// ---- External requests (Agent 45, India context) -------------------------

export function buildExternalRequests(): ExternalRequest[] {
  return [
    { id: 'EDR-001', provider: 'Google', provider_type: 'platform', data_types: ['Account subscriber info', 'Login IP history'], legal_basis: 'Sec 91 CrPC production order (draft)', status: 'PENDING_APPROVAL', drafted_by: 'External Data Request Agent', created_at: '2026-07-29T15:40:00Z' },
    { id: 'EDR-002', provider: 'Meta', provider_type: 'platform', data_types: ['WhatsApp registration data', 'Device binding'], legal_basis: 'Sec 91 CrPC production order (draft)', status: 'DRAFT', drafted_by: 'External Data Request Agent', created_at: '2026-07-29T15:41:00Z' },
    { id: 'EDR-003', provider: 'Jio', provider_type: 'telecom', data_types: ['CDR', 'Tower dump', 'Subscriber KYC'], legal_basis: 'Sec 92 CrPC (draft)', status: 'APPROVED', drafted_by: 'External Data Request Agent', approved_by: 'Insp. R. Mehra', created_at: '2026-07-29T15:42:00Z' },
    { id: 'EDR-004', provider: 'SBI', provider_type: 'bank', data_types: ['UPI beneficiary KYC', 'Transaction ledger'], legal_basis: 'Sec 91 CrPC (draft)', status: 'DRAFT', drafted_by: 'External Data Request Agent', created_at: '2026-07-29T15:43:00Z' },
  ]
}
