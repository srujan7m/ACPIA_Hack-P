"use client"

import { useMemo, useState } from "react"
import { Panel, PanelHeader } from "@/components/ui/panel"
import { AgentStateBadge } from "@/components/ui/badges"
import { cn } from "@/lib/utils"
import { AGENT_LAYERS } from "@/lib/agents"
import type { AgentLayer, AgentState, AgentStatus } from "@/types"
import { RotateCw } from "lucide-react"

const STATE_DOT: Record<AgentState, string> = {
  idle: "bg-muted-foreground/40",
  queued: "bg-state-queued",
  running: "bg-state-running animate-pulse",
  completed: "bg-state-completed",
  failed: "bg-state-failed",
  retrying: "bg-state-retrying animate-pulse",
  dead: "bg-state-dead",
  skipped: "bg-muted-foreground/30",
  cancelled: "bg-muted-foreground/30",
}

const LAYER_ORDER: AgentLayer[] = ["A", "B", "C", "D", "E", "F", "G", "H"]

export function AgentGrid({
  agents,
  onRerun,
}: {
  agents: AgentStatus[]
  onRerun?: (id: number) => void
}) {
  const [selected, setSelected] = useState<AgentStatus | null>(null)

  const byLayer = useMemo(() => {
    const map = new Map<AgentLayer, AgentStatus[]>()
    for (const a of agents) {
      const arr = map.get(a.layer) ?? []
      arr.push(a)
      map.set(a.layer, arr)
    }
    for (const arr of map.values()) arr.sort((a, b) => a.id - b.id)
    return map
  }, [agents])

  const counts = useMemo(() => {
    const c = { running: 0, completed: 0, failed: 0, dead: 0 }
    for (const a of agents) {
      if (a.state === "running" || a.state === "retrying") c.running++
      else if (a.state === "completed") c.completed++
      else if (a.state === "failed") c.failed++
      else if (a.state === "dead") c.dead++
    }
    return c
  }, [agents])

  return (
    <Panel>
      <PanelHeader
        title="Agent orchestration"
        subtitle="45 specialist agents across 8 layers"
        actions={
          <div className="flex items-center gap-3 text-xs text-muted-foreground">
            <span className="flex items-center gap-1.5">
              <span className="size-1.5 rounded-full bg-state-running" />
              {counts.running} active
            </span>
            <span className="flex items-center gap-1.5">
              <span className="size-1.5 rounded-full bg-state-completed" />
              {counts.completed} done
            </span>
            {counts.failed + counts.dead > 0 && (
              <span className="flex items-center gap-1.5 text-risk-high">
                <span className="size-1.5 rounded-full bg-state-failed" />
                {counts.failed + counts.dead} failed
              </span>
            )}
          </div>
        }
      />
      <div className="space-y-4 p-4">
        {LAYER_ORDER.map((layer) => {
          const list = byLayer.get(layer)
          if (!list || list.length === 0) return null
          const meta = AGENT_LAYERS[layer]
          return (
            <div key={layer}>
              <div className="mb-2 flex items-baseline gap-2">
                <span className="flex size-5 items-center justify-center rounded bg-muted font-mono text-[11px] font-semibold text-foreground">
                  {layer}
                </span>
                <span className="text-xs font-semibold text-foreground">{meta.title}</span>
                <span className="truncate text-[11px] text-muted-foreground">{meta.description}</span>
              </div>
              <div className="grid grid-cols-2 gap-1.5 sm:grid-cols-3 lg:grid-cols-4 xl:grid-cols-5">
                {list.map((agent) => (
                  <button
                    key={agent.id}
                    type="button"
                    onClick={() => setSelected(agent)}
                    className={cn(
                      "group flex items-center gap-2 rounded-md border border-border bg-card px-2.5 py-2 text-left transition-colors hover:border-ring",
                      selected?.id === agent.id && "border-ring ring-1 ring-ring",
                    )}
                  >
                    <span className={cn("size-2 shrink-0 rounded-full", STATE_DOT[agent.state])} />
                    <span className="min-w-0 flex-1">
                      <span className="block truncate text-xs font-medium text-foreground">{agent.name}</span>
                      <span className="font-mono text-[10px] text-muted-foreground">#{agent.id}</span>
                    </span>
                    {agent.state === "running" && (
                      <span className="font-mono text-[10px] text-primary">{agent.progress}%</span>
                    )}
                  </button>
                ))}
              </div>
            </div>
          )
        })}
      </div>

      {selected && (
        <div className="border-t border-border bg-muted/30 p-4">
          <div className="flex items-start justify-between gap-3">
            <div className="min-w-0">
              <div className="flex items-center gap-2">
                <span className="truncate text-sm font-semibold text-foreground">{selected.name}</span>
                <span className="font-mono text-xs text-muted-foreground">#{selected.id}</span>
                <AgentStateBadge value={selected.state} />
              </div>
              <p className="mt-1 text-xs text-muted-foreground">
                {selected.current_task ?? "No active task."}
              </p>
              {selected.error && (
                <p className="mt-1 rounded bg-risk-critical/10 px-2 py-1 text-xs text-risk-critical">
                  {selected.error}
                </p>
              )}
            </div>
            {onRerun && (
              <button
                type="button"
                onClick={() => onRerun(selected.id)}
                className="flex shrink-0 items-center gap-1.5 rounded-md border border-border bg-card px-2.5 py-1.5 text-xs font-medium text-foreground transition-colors hover:border-ring"
              >
                <RotateCw className="size-3.5" />
                Re-run
              </button>
            )}
          </div>
        </div>
      )}
    </Panel>
  )
}
