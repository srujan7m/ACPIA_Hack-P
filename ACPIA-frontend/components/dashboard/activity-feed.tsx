"use client"

import { Panel, PanelHeader, EmptyState } from "@/components/ui/panel"
import { cn } from "@/lib/utils"
import type { WSMessage } from "@/types"
import { agentName } from "@/lib/agents"
import {
  Play,
  Activity,
  CheckCircle2,
  XCircle,
  Sparkles,
  ShieldAlert,
  FileText,
  Radio,
} from "lucide-react"

type FeedLine = { icon: React.ComponentType<{ className?: string }>; tone: string; text: string }

function describe(msg: WSMessage): FeedLine {
  switch (msg.type) {
    case "pipeline.started":
      return { icon: Play, tone: "text-primary", text: "Pipeline started" }
    case "pipeline.progress":
      return { icon: Activity, tone: "text-muted-foreground", text: `${msg.step_name} — ${msg.progress}%` }
    case "pipeline.completed":
      return { icon: CheckCircle2, tone: "text-confidence-high", text: `Pipeline completed · ${msg.total_findings} findings` }
    case "pipeline.failed":
      return { icon: XCircle, tone: "text-risk-critical", text: `Pipeline failed: ${msg.error}` }
    case "agent.started":
      return { icon: Play, tone: "text-state-running", text: `${msg.agent_name} started` }
    case "agent.progress":
      return { icon: Activity, tone: "text-muted-foreground", text: `${agentName(msg.agent_id)} — ${msg.progress}%` }
    case "agent.completed":
      return { icon: CheckCircle2, tone: "text-state-completed", text: `${msg.agent_name} completed` }
    case "agent.failed":
      return { icon: XCircle, tone: "text-state-failed", text: `${agentName(msg.agent_id)} failed: ${msg.error}` }
    case "finding.new":
      return { icon: Sparkles, tone: "text-confidence-medium", text: `New finding: ${msg.finding.title}` }
    case "risk.scored":
      return { icon: ShieldAlert, tone: "text-risk-high", text: `Risk re-scored: ${msg.level} (${Math.round(msg.score * 100)})` }
    case "report.generated":
      return { icon: FileText, tone: "text-primary", text: `Report generated (${msg.report_id})` }
    case "spawn.requested":
      return { icon: Sparkles, tone: "text-accent-foreground", text: `${agentName(msg.agent_id)} requested spawn: ${msg.task}` }
    case "spawn.completed":
      return { icon: CheckCircle2, tone: "text-state-completed", text: `Spawn completed by ${agentName(msg.agent_id)}` }
    default:
      return { icon: Activity, tone: "text-muted-foreground", text: "Event" }
  }
}

export function ActivityFeed({ messages, live }: { messages: WSMessage[]; live: boolean }) {
  const recent = [...messages].slice(-60).reverse()

  return (
    <Panel className="flex h-full flex-col">
      <PanelHeader
        title="Live activity"
        actions={
          <span
            className={cn(
              "flex items-center gap-1.5 text-xs",
              live ? "text-confidence-high" : "text-muted-foreground",
            )}
          >
            <Radio className={cn("size-3.5", live && "animate-pulse")} />
            {live ? "streaming" : "polling"}
          </span>
        }
      />
      <div className="min-h-0 flex-1 overflow-y-auto p-2">
        {recent.length === 0 ? (
          <EmptyState icon={Activity} title="No activity yet" description="Run the pipeline to stream agent events." />
        ) : (
          <ul className="space-y-0.5">
            {recent.map((msg, i) => {
              const line = describe(msg)
              const Icon = line.icon
              return (
                <li
                  key={`${messages.length - i}`}
                  className="flex items-start gap-2.5 rounded-md px-2 py-1.5 text-xs hover:bg-muted/40"
                >
                  <Icon className={cn("mt-0.5 size-3.5 shrink-0", line.tone)} />
                  <span className="text-foreground/90">{line.text}</span>
                </li>
              )
            })}
          </ul>
        )}
      </div>
    </Panel>
  )
}
