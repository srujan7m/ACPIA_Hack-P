"use client"

import { Drawer } from "@/components/ui/drawer"
import { ConfidenceBadge, RiskBadge, FindingStatusBadge, CrossRefBadge, Pill } from "@/components/ui/badges"
import { cn } from "@/lib/utils"
import { formatDateTime } from "@/lib/format"
import type { Finding, ReviewAction } from "@/types"
import {
  Check,
  X,
  Search,
  Clock,
  FileStack,
  FlaskConical,
  TriangleAlert,
  GitBranch,
  Brain,
  Fingerprint,
} from "lucide-react"

const ACTIONS: { action: ReviewAction; label: string; icon: React.ComponentType<{ className?: string }>; className: string }[] = [
  { action: "accept", label: "Accept", icon: Check, className: "border-confidence-high/40 text-confidence-high hover:bg-confidence-high/10" },
  { action: "reject", label: "Reject", icon: X, className: "border-risk-critical/40 text-risk-critical hover:bg-risk-critical/10" },
  { action: "investigate_further", label: "Investigate", icon: Search, className: "border-primary/40 text-primary hover:bg-primary/10" },
  { action: "postpone", label: "Postpone", icon: Clock, className: "border-border text-muted-foreground hover:bg-muted" },
]

function Section({
  icon: Icon,
  title,
  children,
}: {
  icon: React.ComponentType<{ className?: string }>
  title: string
  children: React.ReactNode
}) {
  return (
    <section>
      <h4 className="mb-1.5 flex items-center gap-2 text-xs font-semibold uppercase tracking-wider text-muted-foreground">
        <Icon className="size-3.5" />
        {title}
      </h4>
      <div className="text-sm leading-relaxed text-foreground/90">{children}</div>
    </section>
  )
}

export function FindingDetail({
  finding,
  onClose,
  onValidate,
}: {
  finding: Finding | null
  onClose: () => void
  onValidate?: (id: string, action: ReviewAction) => void
}) {
  const status = finding?.validation?.action ?? "open"

  return (
    <Drawer
      open={!!finding}
      onClose={onClose}
      title={finding?.title}
      subtitle={finding ? `${finding.agent_name} · ${finding.type} · ${finding.id}` : undefined}
      footer={
        finding && (
          <div className="flex flex-wrap items-center justify-between gap-3">
            <span className="text-xs text-muted-foreground">
              {finding.validation
                ? `${finding.validation.action} by ${finding.validation.investigator}`
                : "Awaiting investigator review"}
            </span>
            <div className="flex flex-wrap gap-2">
              {ACTIONS.map((a) => (
                <button
                  key={a.action}
                  type="button"
                  onClick={() => onValidate?.(finding.id, a.action)}
                  className={cn(
                    "flex items-center gap-1.5 rounded-md border px-2.5 py-1.5 text-xs font-medium transition-colors",
                    a.className,
                    status === a.action && "ring-1 ring-current",
                  )}
                >
                  <a.icon className="size-3.5" />
                  {a.label}
                </button>
              ))}
            </div>
          </div>
        )
      }
    >
      {finding && (
        <div className="space-y-5">
          <div className="flex flex-wrap items-center gap-2">
            <ConfidenceBadge value={finding.confidence} />
            <RiskBadge value={finding.risk_level} />
            <FindingStatusBadge value={status} />
            <span className="ml-auto text-xs text-muted-foreground">{formatDateTime(finding.created_at)}</span>
          </div>

          <p className="rounded-md bg-muted/40 p-3 text-sm leading-relaxed text-foreground">
            {finding.description}
          </p>

          <Section icon={Brain} title="Reasoning">
            {finding.reasoning}
          </Section>

          <Section icon={FlaskConical} title="Method">
            {finding.method}
          </Section>

          <Section icon={TriangleAlert} title="Limitations">
            <span className="text-risk-medium">{finding.limitations}</span>
          </Section>

          {finding.alternative_interpretations.length > 0 && (
            <Section icon={GitBranch} title="Alternative interpretations">
              <ul className="list-disc space-y-1 pl-4 text-foreground/80">
                {finding.alternative_interpretations.map((alt, i) => (
                  <li key={i}>{alt}</li>
                ))}
              </ul>
            </Section>
          )}

          {finding.cross_refs.length > 0 && (
            <Section icon={GitBranch} title="Cross references">
              <div className="flex flex-wrap gap-2">
                {finding.cross_refs.map((ref) => (
                  <span key={ref.finding_id} className="flex items-center gap-1.5">
                    <CrossRefBadge value={ref.reference_type} />
                    <span className="font-mono text-xs text-muted-foreground">{ref.finding_id}</span>
                  </span>
                ))}
              </div>
            </Section>
          )}

          <div className="grid gap-4 sm:grid-cols-2">
            <Section icon={Fingerprint} title={`Evidence (${finding.evidence_ids.length})`}>
              <div className="flex flex-wrap gap-1.5">
                {finding.evidence_ids.map((e) => (
                  <Pill key={e} className="bg-muted font-mono text-[11px] text-muted-foreground">
                    {e}
                  </Pill>
                ))}
              </div>
            </Section>
            <Section icon={FileStack} title={`Source paths (${finding.source_paths.length})`}>
              <ul className="space-y-0.5">
                {finding.source_paths.map((p) => (
                  <li key={p} className="truncate font-mono text-[11px] text-muted-foreground">
                    {p}
                  </li>
                ))}
              </ul>
            </Section>
          </div>
        </div>
      )}
    </Drawer>
  )
}
