"use client"

import { useInvestigation } from "@/components/investigation-provider"
import { AgentGrid } from "@/components/dashboard/agent-grid"
import { Panel, Stat } from "@/components/ui/panel"
import { AGENT_LAYERS } from "@/lib/agents"
import type { AgentLayer } from "@/types"

const LAYER_ORDER: AgentLayer[] = ["A", "B", "C", "D", "E", "F", "G", "H"]

export default function AgentsPage() {
  const { agents, rerunAgent } = useInvestigation()

  const running = agents.filter((a) => a.state === "running" || a.state === "retrying").length
  const completed = agents.filter((a) => a.state === "completed").length
  const failed = agents.filter((a) => a.state === "failed" || a.state === "dead").length

  return (
    <div className="space-y-4">
      <div className="grid grid-cols-2 gap-3 md:grid-cols-4">
        <Stat label="Total agents" value={agents.length || 45} />
        <Stat label="Running" value={running} />
        <Stat label="Completed" value={completed} />
        <Stat label="Failed / dead" value={failed} />
      </div>

      <Panel className="p-4">
        <h3 className="mb-3 text-xs font-semibold uppercase tracking-wider text-muted-foreground">
          Agent layers
        </h3>
        <div className="grid gap-2 sm:grid-cols-2 lg:grid-cols-4">
          {LAYER_ORDER.map((l) => {
            const meta = AGENT_LAYERS[l]
            return (
              <div key={l} className="rounded-md border border-border bg-card p-3">
                <div className="flex items-center gap-2">
                  <span className="flex size-5 items-center justify-center rounded bg-muted font-mono text-[11px] font-semibold text-foreground">
                    {l}
                  </span>
                  <span className="text-sm font-medium text-foreground">{meta.title}</span>
                  <span className="ml-auto font-mono text-[10px] text-muted-foreground">{meta.range}</span>
                </div>
                <p className="mt-1.5 text-xs leading-relaxed text-muted-foreground">{meta.description}</p>
              </div>
            )
          })}
        </div>
      </Panel>

      <AgentGrid agents={agents} onRerun={rerunAgent} />
    </div>
  )
}
