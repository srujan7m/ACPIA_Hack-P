"use client"

import { Panel, PanelHeader } from "@/components/ui/panel"
import { cn } from "@/lib/utils"
import { pct } from "@/lib/format"
import type { PipelineProgress, PipelineStep } from "@/types"
import { Check, Loader2, CircleDashed, TriangleAlert, UserCheck } from "lucide-react"

const STATE_META: Record<
  PipelineStep["state"],
  { ring: string; icon: React.ComponentType<{ className?: string }>; text: string; bar: string }
> = {
  pending: { ring: "border-border", icon: CircleDashed, text: "text-muted-foreground", bar: "bg-muted-foreground/40" },
  running: { ring: "border-primary", icon: Loader2, text: "text-primary", bar: "bg-primary" },
  completed: { ring: "border-confidence-high", icon: Check, text: "text-confidence-high", bar: "bg-confidence-high" },
  failed: { ring: "border-risk-critical", icon: TriangleAlert, text: "text-risk-critical", bar: "bg-risk-critical" },
  awaiting_human: { ring: "border-risk-medium", icon: UserCheck, text: "text-risk-medium", bar: "bg-risk-medium" },
}

export function PipelineProgressPanel({ pipeline }: { pipeline: PipelineProgress | null }) {
  if (!pipeline) {
    return (
      <Panel>
        <PanelHeader title="Analysis pipeline" />
        <div className="p-6 text-sm text-muted-foreground">No pipeline data.</div>
      </Panel>
    )
  }

  const completed = pipeline.steps.filter((s) => s.state === "completed").length
  const overall = Math.round((completed / pipeline.steps.length) * 100)

  return (
    <Panel>
      <PanelHeader
        title="Analysis pipeline"
        subtitle={`${completed}/${pipeline.steps.length} stages · ${pipeline.total_findings} findings`}
        actions={<span className="font-mono text-xs text-muted-foreground">{overall}%</span>}
      />
      <div className="p-4">
        <ol className="space-y-1">
          {pipeline.steps.map((step, i) => {
            const meta = STATE_META[step.state]
            const Icon = meta.icon
            const isLast = i === pipeline.steps.length - 1
            return (
              <li key={step.step} className="relative flex gap-3 pb-3">
                {!isLast && <span className="absolute left-[13px] top-7 h-[calc(100%-1rem)] w-px bg-border" />}
                <span
                  className={cn(
                    "z-10 flex size-7 shrink-0 items-center justify-center rounded-full border bg-card",
                    meta.ring,
                  )}
                >
                  <Icon className={cn("size-3.5", meta.text, step.state === "running" && "animate-spin")} />
                </span>
                <div className="min-w-0 flex-1">
                  <div className="flex items-center justify-between gap-2">
                    <span className="truncate text-sm font-medium text-foreground">{step.name}</span>
                    <span className={cn("font-mono text-xs", meta.text)}>
                      {step.state === "awaiting_human" ? "hold" : pct(step.progress / 100)}
                    </span>
                  </div>
                  <div className="mt-1.5 h-1 overflow-hidden rounded-full bg-muted">
                    <div
                      className={cn("h-full rounded-full transition-all duration-500", meta.bar)}
                      style={{ width: `${step.progress}%` }}
                    />
                  </div>
                  {step.tracks && step.tracks.length > 0 && step.state === "running" && (
                    <div className="mt-2 grid gap-1 sm:grid-cols-2">
                      {step.tracks.map((track) => (
                        <div key={track.label} className="flex items-center gap-2">
                          <span className="w-28 shrink-0 truncate text-[11px] text-muted-foreground">
                            {track.label}
                          </span>
                          <div className="h-1 flex-1 overflow-hidden rounded-full bg-muted">
                            <div
                              className="h-full rounded-full bg-primary/70"
                              style={{ width: `${track.progress}%` }}
                            />
                          </div>
                        </div>
                      ))}
                    </div>
                  )}
                </div>
              </li>
            )
          })}
        </ol>
      </div>
    </Panel>
  )
}
