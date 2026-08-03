"use client"

import { createContext, useContext, useEffect, useMemo, useState } from "react"
import { useWebSocket, type ConnectionStatus } from "@/hooks/use-websocket"
import { api } from "@/lib/api"
import type {
  AgentStatus,
  Finding,
  Investigation,
  PipelineProgress,
  ReviewAction,
  RiskLevel,
  WSMessage,
} from "@/types"

interface InvestigationContextValue {
  id: string
  investigation: Investigation | null
  agents: AgentStatus[]
  pipeline: PipelineProgress | null
  findings: Finding[]
  riskLevel: RiskLevel | null
  riskScore: number | null
  status: ConnectionStatus
  messages: WSMessage[]
  running: boolean
  run: () => void
  rerunAgent: (agentId: number) => void
  validateFinding: (findingId: string, action: ReviewAction) => void
  simulateDrop: () => void
  // Real-time component state
  lastReportUpdate?: string
  lastBoardSuggestion?: string
  lastGraphUpdate?: string
  lastRequestUpdate?: string
}

const Ctx = createContext<InvestigationContextValue | null>(null)

export function useInvestigation() {
  const v = useContext(Ctx)
  if (!v) throw new Error("useInvestigation must be used within InvestigationProvider")
  return v
}

export function InvestigationProvider({ id, children }: { id: string; children: React.ReactNode }) {
  const [investigation, setInvestigation] = useState<Investigation | null>(null)
  const [agents, setAgents] = useState<AgentStatus[]>([])
  const [pipeline, setPipeline] = useState<PipelineProgress | null>(null)
  const [findings, setFindings] = useState<Finding[]>([])
  const [riskLevel, setRiskLevel] = useState<RiskLevel | null>(null)
  const [riskScore, setRiskScore] = useState<number | null>(null)
  const [running, setRunning] = useState(false)
  const [lastReportUpdate, setLastReportUpdate] = useState<string>()
  const [lastBoardSuggestion, setLastBoardSuggestion] = useState<string>()
  const [lastGraphUpdate, setLastGraphUpdate] = useState<string>()
  const [lastRequestUpdate, setLastRequestUpdate] = useState<string>()

  // Initial hydrate
  useEffect(() => {
    let alive = true
    Promise.all([
      api.getInvestigation(id),
      api.getAgentStatuses(id),
      api.getPipelineProgress(id),
      api.getFindings(id),
    ])
      .then(([inv, ag, pl, fs]) => {
        if (!alive) return
        setInvestigation(inv ?? null)
        setRiskLevel(inv?.risk_level ?? null)
        setRiskScore(inv?.risk_score ?? null)
        setAgents(ag)
        setPipeline(pl)
        setFindings(fs)
        setRunning(pl.current_step > 0 && pl.current_step < pl.steps.length)
      })
      .catch(() => {
        if (!alive) return
        setInvestigation(null)
        setAgents([])
        setPipeline(null)
        setFindings([])
        setRunning(false)
      })
    return () => {
      alive = false
    }
  }, [id])

  const { status, messages, simulateDrop } = useWebSocket(id, (msg) => {
    switch (msg.type) {
      case "pipeline.started":
        setRunning(true)
        break
      case "pipeline.progress":
      case "agent.started":
      case "agent.progress":
      case "agent.completed":
      case "agent.failed":
        // Pull fresh snapshots from the runtime-backed API (cheap in mock mode).
        api.getAgentStatuses(id).then(setAgents)
        api.getPipelineProgress(id).then(setPipeline)
        break
      case "finding.new":
        setFindings((f) => (f.some((x) => x.id === msg.finding.id) ? f : [msg.finding, ...f]))
        break
      case "risk.scored":
        setRiskScore(msg.score)
        setRiskLevel(msg.level)
        break
      case "pipeline.completed":
        setRunning(false)
        api.getFindings(id).then(setFindings)
        api.getPipelineProgress(id).then(setPipeline)
        break
      case "pipeline.failed":
        setRunning(false)
        break
      case "report.section.updated":
        setLastReportUpdate(msg.report_id)
        break
      case "board.suggestion.new":
        setLastBoardSuggestion(msg.suggestion.id)
        break
      case "board.suggestion.resolved":
        setLastBoardSuggestion(msg.suggestion_id)
        break
      case "graph.node.updated":
        setLastGraphUpdate(msg.node_id)
        break
      case "graph.edge.updated":
        setLastGraphUpdate(msg.edge_id)
        break
      case "request.status.changed":
      case "request.approval.received":
        setLastRequestUpdate(msg.request_id)
        break
    }
  })

  const value = useMemo<InvestigationContextValue>(
    () => ({
      id,
      investigation,
      agents,
      pipeline,
      findings,
      riskLevel,
      riskScore,
      status,
      messages,
      running,
      run: () => {
        setRunning(true)
        api.runInvestigation(id)
      },
      rerunAgent: (agentId: number) => {
        api.rerunAgent(id, agentId)
      },
      validateFinding: (findingId: string, action: ReviewAction) => {
        api
          .validateFinding(id, findingId, action)
          .then((updated) => {
            setFindings((prev) => prev.map((finding) => (finding.id === findingId ? updated : finding)))
          })
          .catch(() => {
            setFindings((prev) =>
              prev.map((finding) =>
                finding.id === findingId
                  ? {
                      ...finding,
                      validation: {
                        action,
                        investigator: 'Insp. R. Mehra',
                        timestamp: new Date().toISOString(),
                      },
                    }
                  : finding,
              ),
            )
          })
      },
      simulateDrop,
      lastReportUpdate,
      lastBoardSuggestion,
      lastGraphUpdate,
      lastRequestUpdate,
    }),
    [
      id,
      investigation,
      agents,
      pipeline,
      findings,
      riskLevel,
      riskScore,
      status,
      messages,
      running,
      simulateDrop,
      lastReportUpdate,
      lastBoardSuggestion,
      lastGraphUpdate,
      lastRequestUpdate,
    ],
  )

  return <Ctx.Provider value={value}>{children}</Ctx.Provider>
}
