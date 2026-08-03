"use client"

import { Panel } from "@/components/ui/panel"
import { RISK_META } from "@/lib/tokens"
import { cn } from "@/lib/utils"
import type { Finding, RiskLevel } from "@/types"

const LEVELS: RiskLevel[] = ["none", "low", "medium", "high", "critical", "emergency"]

export function RiskPanel({
  level,
  score,
  findings,
}: {
  level: RiskLevel | null
  score: number | null
  findings: Finding[]
}) {
  const activeIndex = level ? LEVELS.indexOf(level) : -1
  const meta = level ? RISK_META[level] : null
  const pctScore = score != null ? Math.round(score * 100) : null

  const bySeverity = LEVELS.reduce<Record<RiskLevel, number>>(
    (acc, l) => {
      acc[l] = findings.filter((f) => f.risk_level === l).length
      return acc
    },
    { none: 0, low: 0, medium: 0, high: 0, critical: 0, emergency: 0 },
  )

  return (
    <Panel className="p-4">
      <div className="flex items-center justify-between">
        <span className="text-xs font-semibold uppercase tracking-wider text-muted-foreground">
          Overall risk
        </span>
        {pctScore != null && (
          <span className={cn("font-mono text-2xl font-bold leading-none", meta?.text)}>{pctScore}</span>
        )}
      </div>

      <div className={cn("mt-3 rounded-md px-3 py-2 text-sm font-semibold capitalize", meta?.bg, meta?.text)}>
        {level ?? "Unscored"}
      </div>

      <div className="mt-3 flex gap-1">
        {LEVELS.map((l, i) => (
          <div
            key={l}
            title={l}
            className={cn(
              "h-1.5 flex-1 rounded-full transition-colors",
              i <= activeIndex ? RISK_META[l].dot : "bg-muted",
            )}
          />
        ))}
      </div>

      <dl className="mt-4 grid grid-cols-3 gap-2">
        {LEVELS.filter((l) => l !== "none").map((l) => (
          <div key={l} className="rounded-md border border-border bg-card px-2 py-1.5">
            <dt className={cn("text-[10px] font-medium uppercase tracking-wide", RISK_META[l].text)}>{l}</dt>
            <dd className="font-mono text-sm font-semibold text-foreground">{bySeverity[l]}</dd>
          </div>
        ))}
      </dl>
    </Panel>
  )
}
