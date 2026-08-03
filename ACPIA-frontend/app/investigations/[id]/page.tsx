"use client"

import { useInvestigation } from "@/components/investigation-provider"
import { PipelineProgressPanel } from "@/components/dashboard/pipeline-progress"
import { AgentGrid } from "@/components/dashboard/agent-grid"
import { ActivityFeed } from "@/components/dashboard/activity-feed"
import { RiskPanel } from "@/components/dashboard/risk-panel"
import { FindingsPreview } from "@/components/dashboard/findings-preview"
import { Stat } from "@/components/ui/panel"

export default function DashboardPage() {
  const { id, agents, pipeline, findings, messages, status, riskLevel, riskScore, rerunAgent } = useInvestigation()
  const live = status === "connected"

  const completedAgents = agents.filter((a) => a.state === "completed").length
  const validated = findings.filter((f) => f.validation && f.validation.action === "accept").length

  return (
    <div className="space-y-4">
      <div className="grid grid-cols-2 gap-3 lg:grid-cols-4">
        <Stat label="Agents complete" value={`${completedAgents}/${agents.length || 45}`} />
        <Stat label="Findings" value={findings.length} />
        <Stat label="Validated" value={validated} />
        <Stat label="Pipeline stage" value={pipeline ? `${pipeline.current_step}/${pipeline.steps.length}` : "—"} />
      </div>

      <div className="grid grid-cols-1 gap-4 xl:grid-cols-3">
        <div className="space-y-4 xl:col-span-2">
          <PipelineProgressPanel pipeline={pipeline} />
          <AgentGrid agents={agents} onRerun={rerunAgent} />
        </div>
        <div className="flex flex-col gap-4">
          <RiskPanel level={riskLevel} score={riskScore} findings={findings} />
          <FindingsPreview findings={findings} investigationId={id} />
          <div className="min-h-80 flex-1">
            <ActivityFeed messages={messages} live={live} />
          </div>
        </div>
      </div>
    </div>
  )
}
