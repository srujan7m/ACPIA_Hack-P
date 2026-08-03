import { agentName } from '@/lib/agents'
import {
  buildFindings,
  buildPipeline,
  initialAgentStatuses,
  primaryAgentStatuses,
  PRIMARY_ID,
} from '@/lib/mock-data'
import type { AgentStatus, Finding, PipelineProgress, WSMessage } from '@/types'

interface InvState {
  agents: AgentStatus[]
  pipeline: PipelineProgress
  findings: Finding[]
  running: boolean
}

type Listener = (msg: WSMessage) => void

/**
 * In-process realtime backend used by the mock. It owns per-investigation live
 * state and drives the 7-step / 45-agent pipeline as a timed sequence, emitting
 * the exact `WSMessage` union that the real Redis pub/sub feed would.
 */
class Runtime {
  private states = new Map<string, InvState>()
  private listeners = new Map<string, Set<Listener>>()
  private timers = new Map<string, ReturnType<typeof setTimeout>[]>()

  private ensure(id: string): InvState {
    let s = this.states.get(id)
    if (!s) {
      const primary = id === PRIMARY_ID
      s = {
        agents: primary ? primaryAgentStatuses() : initialAgentStatuses(),
        pipeline: buildPipeline(id, primary),
        findings: primary ? buildFindings(id) : [],
        running: false,
      }
      this.states.set(id, s)
    }
    return s
  }

  getAgents(id: string) {
    return structuredCloneSafe(this.ensure(id).agents)
  }
  getPipeline(id: string) {
    return structuredCloneSafe(this.ensure(id).pipeline)
  }
  getFindings(id: string) {
    return structuredCloneSafe(this.ensure(id).findings)
  }
  isRunning(id: string) {
    return this.ensure(id).running
  }

  subscribe(id: string, cb: Listener): () => void {
    if (!this.listeners.has(id)) this.listeners.set(id, new Set())
    this.listeners.get(id)!.add(cb)
    return () => this.listeners.get(id)?.delete(cb)
  }

  private emit(id: string, msg: WSMessage) {
    this.listeners.get(id)?.forEach((cb) => cb(msg))
  }

  /** Kick off (or restart) the pipeline as a compressed live run. */
  startRun(id: string) {
    const s = this.ensure(id)
    this.stop(id)
    // Reset to a fresh run.
    s.agents = initialAgentStatuses()
    s.pipeline = buildPipeline(id, false)
    s.findings = []
    s.running = true
    s.pipeline.started_at = new Date().toISOString()
    this.emit(id, { type: 'pipeline.started', investigation_id: id })

    const timers: ReturnType<typeof setTimeout>[] = []
    this.timers.set(id, timers)
    const at = (ms: number, fn: () => void) => timers.push(setTimeout(fn, ms))

    // Compress ~6.5 min to ~34s; each step gets a slice proportional to estimate.
    const stepDurations = [2500, 6000, 7000, 6000, 4500, 5500, 2500]
    let cursor = 0
    let findingCounter = 0

    s.pipeline.steps.forEach((step, idx) => {
      const startAt = cursor
      const dur = stepDurations[idx]
      cursor += dur + 300
      const agentsInStep = step.tracks
        ? step.tracks.flatMap((t) => t.agents)
        : idx === 0
          ? [11]
          : [45]

      at(startAt, () => {
        step.state = idx === 6 ? 'running' : 'running'
        this.emit(id, { type: 'pipeline.progress', step: step.step, step_name: step.name, progress: 0 })
        agentsInStep.forEach((aid) => {
          this.setAgent(id, aid, { state: 'running', progress: 0, current_task: `Processing (${step.name})` })
          this.emit(id, { type: 'agent.started', agent_id: aid, agent_name: agentName(aid) })
        })
      })

      // Progress ticks.
      const ticks = 5
      for (let t = 1; t <= ticks; t++) {
        at(startAt + (dur * t) / ticks, () => {
          const pct = Math.round((t / ticks) * 100)
          step.progress = pct
          step.tracks?.forEach((tr) => (tr.progress = pct))
          this.emit(id, { type: 'pipeline.progress', step: step.step, step_name: step.name, progress: pct })
          agentsInStep.forEach((aid) => {
            this.setAgent(id, aid, { progress: pct })
            this.emit(id, { type: 'agent.progress', agent_id: aid, progress: pct })
          })
        })
      }

      // Completion of the step and its agents.
      at(startAt + dur, () => {
        if (idx === 6) {
          // External Requests never auto-complete — awaits human approval.
          step.state = 'awaiting_human'
          step.progress = 100
          this.setAgent(id, 45, { state: 'queued', progress: 0, current_task: 'Awaiting human approval to send' })
          return
        }
        step.state = 'completed'
        step.progress = 100
        agentsInStep.forEach((aid) => {
          // Inject realistic failures on the multimedia layer.
          if (aid === 24) {
            this.setAgent(id, aid, { state: 'failed', progress: 62, error: 'ffprobe returned non-zero exit for 3 of 214 video files' })
            this.emit(id, { type: 'agent.failed', agent_id: aid, error: 'video decode error' })
            return
          }
          if (aid === 43) {
            this.setAgent(id, aid, { state: 'dead', progress: 41, current_task: 'Repeated APK unpack failure' })
            this.emit(id, { type: 'agent.failed', agent_id: aid, error: 'APK container corrupted' })
            return
          }
          if (aid === 44) {
            this.setAgent(id, aid, { state: 'skipped', progress: 0, current_task: 'No voice-assistant data in evidence set' })
            return
          }
          const fid = `F-${aid}-20260729-${(aid * 4099 + findingCounter).toString(16).toUpperCase().padStart(8, '0').slice(0, 8)}`
          this.setAgent(id, aid, { state: 'completed', progress: 100, last_finding_id: fid, current_task: null })
          this.emit(id, { type: 'agent.completed', agent_id: aid, agent_name: agentName(aid), finding_id: fid })
        })
        // Publish a couple of headline findings mid-run.
        if (idx === 3 || idx === 5) {
          const seeded = buildFindings(id)
          const f = seeded[findingCounter % seeded.length]
          findingCounter++
          this.ensure(id).findings.push(f)
          this.emit(id, { type: 'finding.new', finding: f })
        }
      })
    })

    // Final events.
    at(cursor + 400, () => {
      this.ensure(id).findings = buildFindings(id)
      this.ensure(id).pipeline.total_findings = this.ensure(id).findings.length
      this.ensure(id).running = false
      this.emit(id, { type: 'risk.scored', score: 0.87, level: 'critical' })
      this.emit(id, { type: 'pipeline.completed', total_findings: this.ensure(id).findings.length })
      this.emit(id, { type: 'report.generated', report_id: 'RPT-INV-A1B2C3D4E5F6-v3' })
    })
  }

  rerunAgent(id: string, agentId: number) {
    this.setAgent(id, agentId, { state: 'retrying', progress: 10, error: null, current_task: 'Retrying…' })
    this.emit(id, { type: 'agent.started', agent_id: agentId, agent_name: agentName(agentId) })
    const t = setTimeout(() => {
      const fid = `F-${agentId}-20260729-RETRY000`
      this.setAgent(id, agentId, { state: 'completed', progress: 100, last_finding_id: fid, current_task: null })
      this.emit(id, { type: 'agent.completed', agent_id: agentId, agent_name: agentName(agentId), finding_id: fid })
    }, 2200)
    this.timers.get(id)?.push(t)
  }

  private setAgent(id: string, agentId: number, patch: Partial<AgentStatus>) {
    const s = this.ensure(id)
    s.agents = s.agents.map((a) => (a.id === agentId ? { ...a, ...patch } : a))
  }

  stop(id: string) {
    this.timers.get(id)?.forEach((t) => clearTimeout(t))
    this.timers.set(id, [])
    const s = this.states.get(id)
    if (s) s.running = false
  }
}

function structuredCloneSafe<T>(v: T): T {
  return typeof structuredClone === 'function' ? structuredClone(v) : JSON.parse(JSON.stringify(v))
}

// Singleton across HMR reloads.
const g = globalThis as unknown as { __acpiaRuntime?: Runtime }
export const runtime = g.__acpiaRuntime ?? (g.__acpiaRuntime = new Runtime())
