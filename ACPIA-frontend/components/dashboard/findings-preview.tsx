"use client"

import Link from "next/link"
import { Panel, PanelHeader, EmptyState } from "@/components/ui/panel"
import { ConfidenceBadge, RiskBadge } from "@/components/ui/badges"
import type { Finding } from "@/types"
import { FileSearch, ArrowRight } from "lucide-react"

export function FindingsPreview({
  findings,
  investigationId,
}: {
  findings: Finding[]
  investigationId: string
}) {
  const top = [...findings]
    .sort((a, b) => b.confidence - a.confidence)
    .slice(0, 6)

  return (
    <Panel>
      <PanelHeader
        title="Recent findings"
        subtitle={`${findings.length} total`}
        actions={
          <Link
            href={`/investigations/${investigationId}/findings`}
            className="flex items-center gap-1 text-xs font-medium text-primary hover:underline"
          >
            View all
            <ArrowRight className="size-3.5" />
          </Link>
        }
      />
      <div className="p-2">
        {top.length === 0 ? (
          <EmptyState icon={FileSearch} title="No findings yet" description="Findings appear as agents complete." />
        ) : (
          <ul className="divide-y divide-border">
            {top.map((f) => (
              <li key={f.id}>
                <Link
                  href={`/investigations/${investigationId}/findings?finding=${f.id}`}
                  className="flex items-start gap-3 rounded-md px-2 py-2.5 transition-colors hover:bg-muted/40"
                >
                  <div className="min-w-0 flex-1">
                    <div className="truncate text-sm font-medium text-foreground">{f.title}</div>
                    <div className="mt-0.5 truncate text-xs text-muted-foreground">
                      {f.agent_name} · {f.type}
                    </div>
                  </div>
                  <div className="flex shrink-0 items-center gap-1.5">
                    <ConfidenceBadge value={f.confidence} />
                    <RiskBadge value={f.risk_level} />
                  </div>
                </Link>
              </li>
            ))}
          </ul>
        )}
      </div>
    </Panel>
  )
}
