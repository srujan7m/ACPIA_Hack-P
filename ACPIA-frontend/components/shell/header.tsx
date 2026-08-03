"use client"

import { useInvestigation } from "@/components/investigation-provider"
import { ConnectionStatusPill } from "@/components/shell/connection-status"
import { RiskBadge } from "@/components/ui/badges"
import { Button } from "@/components/ui/button"
import { Play, ZapOff } from "lucide-react"

export function InvestigationHeader() {
  const { investigation, riskLevel, riskScore, status, running, run, simulateDrop } = useInvestigation()

  return (
    <header className="flex h-14 shrink-0 items-center justify-between gap-4 border-b border-border bg-background/80 px-5 backdrop-blur">
      <div className="flex min-w-0 items-center gap-3">
        <div className="min-w-0">
          <div className="flex items-center gap-2">
            <span className="truncate text-sm font-semibold text-foreground">
              {investigation?.title ?? "Loading investigation…"}
            </span>
            {investigation && (
              <span className="rounded bg-muted px-1.5 py-0.5 font-mono text-[11px] text-muted-foreground">
                {investigation.id}
              </span>
            )}
          </div>
          {investigation?.status && (
            <div className="text-xs text-muted-foreground">{investigation.status}</div>
          )}
        </div>
      </div>

      <div className="flex items-center gap-2.5">
        {riskLevel && <RiskBadge value={riskLevel} score={riskScore ?? undefined} />}
        <ConnectionStatusPill status={status} />
        <Button
          size="sm"
          variant="outline"
          className="h-8 gap-1.5 text-xs"
          onClick={simulateDrop}
          title="Simulate a dropped socket to show the polling fallback"
        >
          <ZapOff className="size-3.5" />
          Drop socket
        </Button>
        <Button size="sm" className="h-8 gap-1.5 text-xs" disabled={running} onClick={run}>
          <Play className="size-3.5" />
          {running ? "Running…" : "Run pipeline"}
        </Button>
      </div>
    </header>
  )
}
