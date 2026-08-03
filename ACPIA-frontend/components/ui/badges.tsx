import type { ReactNode } from "react"
import { cn } from "@/lib/utils"
import type { AgentState, RiskLevel, ExternalRequestStatus, ReviewAction } from "@/types"
import {
  confidenceTier,
  CONFIDENCE_META,
  RISK_META,
  AGENT_STATE_META,
  CROSSREF_META,
} from "@/lib/tokens"

export function Pill({
  children,
  className,
  dot,
  dotClass,
}: {
  children: ReactNode
  className?: string
  dot?: boolean
  dotClass?: string
}) {
  return (
    <span
      className={cn(
        "inline-flex items-center gap-1.5 rounded-full border px-2 py-0.5 text-xs font-medium whitespace-nowrap",
        className,
      )}
    >
      {dot && <span className={cn("size-1.5 rounded-full", dotClass ?? "bg-current")} />}
      {children}
    </span>
  )
}

export function ConfidenceBadge({ value, className }: { value: number; className?: string }) {
  const meta = CONFIDENCE_META[confidenceTier(value)]
  return (
    <Pill className={cn("border-transparent font-mono", meta.bg, meta.text, className)}>
      <span className={cn("size-1.5 rounded-full", meta.dot)} />
      {(value * 100).toFixed(0)}%
      <span className="opacity-70">{meta.label}</span>
    </Pill>
  )
}

export function RiskBadge({ value, score, className }: { value: RiskLevel; score?: number; className?: string }) {
  const meta = RISK_META[value]
  return (
    <Pill className={cn(meta.bg, meta.text, meta.border, "font-mono uppercase", className)}>
      <span className={cn("size-1.5 rounded-full", meta.dot)} />
      {meta.label}
      {typeof score === "number" && <span className="opacity-70">{score}</span>}
    </Pill>
  )
}

export function AgentStateBadge({ value, className }: { value: AgentState; className?: string }) {
  const meta = AGENT_STATE_META[value]
  const Icon = meta.icon
  return (
    <Pill className={cn(meta.bg, meta.text, meta.border, className)}>
      {Icon && <Icon className={cn("size-3", meta.pulse && "animate-spin")} />}
      {meta.label}
    </Pill>
  )
}

const FINDING_STATUS_META: Record<
  ReviewAction | "open" | "validated",
  { label: string; className: string }
> = {
  open: { label: "Unreviewed", className: "bg-muted text-muted-foreground border-border" },
  validated: { label: "Validated", className: "bg-confidence-high/12 text-confidence-high border-confidence-high/30" },
  accept: { label: "Accepted", className: "bg-confidence-high/12 text-confidence-high border-confidence-high/30" },
  reject: { label: "Rejected", className: "bg-risk-critical/15 text-risk-critical border-risk-critical/30" },
  investigate_further: { label: "Investigate", className: "bg-ev-message/12 text-ev-message border-ev-message/30" },
  postpone: { label: "Postponed", className: "bg-risk-medium/12 text-risk-medium border-risk-medium/30" },
  request_more_evidence: { label: "Need evidence", className: "bg-risk-high/12 text-risk-high border-risk-high/30" },
}

export function FindingStatusBadge({
  value,
  className,
}: {
  value: ReviewAction | "open" | "validated"
  className?: string
}) {
  const meta = FINDING_STATUS_META[value] ?? FINDING_STATUS_META.open
  return <Pill className={cn(meta.className, className)}>{meta.label}</Pill>
}

const REQUEST_STATUS_META: Record<ExternalRequestStatus, string> = {
  DRAFT: "bg-muted text-muted-foreground border-border",
  PENDING_APPROVAL: "bg-risk-medium/12 text-risk-medium border-risk-medium/30",
  APPROVED: "bg-ev-message/12 text-ev-message border-ev-message/30",
  SENT: "bg-ev-browser/12 text-ev-browser border-ev-browser/30",
  AWAITING_RESPONSE: "bg-risk-high/12 text-risk-high border-risk-high/30",
  RECEIVED: "bg-confidence-high/12 text-confidence-high border-confidence-high/30",
}

export function RequestStatusBadge({
  value,
  className,
}: {
  value: ExternalRequestStatus
  className?: string
}) {
  return (
    <Pill className={cn(REQUEST_STATUS_META[value], "uppercase tracking-wide", className)}>
      {value.replace(/_/g, " ")}
    </Pill>
  )
}

export function CrossRefBadge({ value, className }: { value: string; className?: string }) {
  const meta = CROSSREF_META[value] ?? { label: value, text: "text-muted-foreground", bg: "bg-muted" }
  return (
    <Pill className={cn(meta.bg, meta.text, "border-transparent", meta.critical && "font-semibold", className)}>
      {meta.label}
    </Pill>
  )
}
