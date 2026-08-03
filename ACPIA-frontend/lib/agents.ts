import type { AgentLayer } from '@/types'

export interface AgentDef {
  id: number
  name: string
  layer: AgentLayer
}

export const AGENT_LAYERS: Record<AgentLayer, { title: string; description: string; range: string }> = {
  A: { title: 'Control', description: 'Decision Agent orchestration + Verification gate', range: '1–6' },
  B: { title: 'Device & Forensics', description: 'Device profile, apps, files, metadata, hashes', range: '7–11' },
  C: { title: 'Communication', description: 'SMS, calls, contacts, messaging apps, conversations, language, email', range: '12–18' },
  D: { title: 'Multimedia', description: 'Images, OCR, video, audio transcription, speaker analysis, synthetic-media detection', range: '19–24' },
  E: { title: 'Browser & Activity', description: 'Browser history, search intent, location, activity patterns', range: '25–28' },
  F: { title: 'Investigation', description: 'Entities, relationships, cross-correlation, timeline, anomalies, risk, fusion, report', range: '29–37' },
  G: { title: 'Security & Network', description: 'Security posture, network forensics, app behavior', range: '38–40' },
  H: { title: 'Financial & External', description: 'Financial forensics, deleted data, APK analysis, voice assistant, external data requests', range: '41–45' },
}

/**
 * Names are served by the mock `GET /api/agents` (Section 16 gap #4 says the real
 * frontend must fetch these live, never hardcode a guessed list). Known names from
 * the source docs are preserved verbatim.
 */
export const AGENTS: AgentDef[] = [
  { id: 1, name: 'Decision Agent', layer: 'A' },
  { id: 2, name: 'Task Orchestration Agent', layer: 'A' },
  { id: 3, name: 'Query Router Agent', layer: 'A' },
  { id: 4, name: 'Synthesis Agent', layer: 'A' },
  { id: 5, name: 'Memory Coordinator Agent', layer: 'A' },
  { id: 6, name: 'Verification Agent', layer: 'A' },
  { id: 7, name: 'Device Profile Agent', layer: 'B' },
  { id: 8, name: 'Application Inventory Agent', layer: 'B' },
  { id: 9, name: 'File System Agent', layer: 'B' },
  { id: 10, name: 'Metadata Extraction Agent', layer: 'B' },
  { id: 11, name: 'Hash & Evidence Integrity Agent', layer: 'B' },
  { id: 12, name: 'SMS Analysis Agent', layer: 'C' },
  { id: 13, name: 'Call Log Agent', layer: 'C' },
  { id: 14, name: 'Contacts Agent', layer: 'C' },
  { id: 15, name: 'Messaging App Agent', layer: 'C' },
  { id: 16, name: 'Conversation Analysis Agent', layer: 'C' },
  { id: 17, name: 'Language & Sentiment Agent', layer: 'C' },
  { id: 18, name: 'Email Analysis Agent', layer: 'C' },
  { id: 19, name: 'Image Forensics Agent', layer: 'D' },
  { id: 20, name: 'OCR & Document Agent', layer: 'D' },
  { id: 21, name: 'Audio Transcription Agent', layer: 'D' },
  { id: 22, name: 'Video Intelligence Agent', layer: 'D' },
  { id: 23, name: 'Speaker Analysis Agent', layer: 'D' },
  { id: 24, name: 'Synthetic Media Detection Agent', layer: 'D' },
  { id: 25, name: 'Browser History Agent', layer: 'E' },
  { id: 26, name: 'Search Intent Agent', layer: 'E' },
  { id: 27, name: 'Location Intelligence Agent', layer: 'E' },
  { id: 28, name: 'Activity Pattern Agent', layer: 'E' },
  { id: 29, name: 'Entity Extraction Agent', layer: 'F' },
  { id: 30, name: 'Relationship Analysis Agent', layer: 'F' },
  { id: 31, name: 'Relationship Graph Agent', layer: 'F' },
  { id: 32, name: 'Cross Correlation Agent', layer: 'F' },
  { id: 33, name: 'Timeline Reconstruction Agent', layer: 'F' },
  { id: 34, name: 'Anomaly Detection Agent', layer: 'F' },
  { id: 35, name: 'Risk Assessment Agent', layer: 'F' },
  { id: 36, name: 'Evidence Fusion Agent', layer: 'F' },
  { id: 37, name: 'Report Generation Agent', layer: 'F' },
  { id: 38, name: 'Security Posture Agent', layer: 'G' },
  { id: 39, name: 'Network Forensics Agent', layer: 'G' },
  { id: 40, name: 'App Behavior Agent', layer: 'G' },
  { id: 41, name: 'Financial Pattern Agent', layer: 'H' },
  { id: 42, name: 'Deleted Data Recovery Agent', layer: 'H' },
  { id: 43, name: 'APK Analysis Agent', layer: 'H' },
  { id: 44, name: 'Voice Assistant Agent', layer: 'H' },
  { id: 45, name: 'External Data Request Agent', layer: 'H' },
]

export const AGENT_BY_ID: Record<number, AgentDef> = Object.fromEntries(
  AGENTS.map((a) => [a.id, a]),
)

export function agentName(id: number): string {
  return AGENT_BY_ID[id]?.name ?? `Agent ${id}`
}
