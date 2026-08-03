"use client"

import { Suspense, useMemo, useState } from "react"
import { useSearchParams } from "next/navigation"
import { useInvestigation } from "@/components/investigation-provider"
import { Panel, PanelHeader, EmptyState, Stat } from "@/components/ui/panel"
import { ConfidenceBadge, RiskBadge, FindingStatusBadge } from "@/components/ui/badges"
import { FindingDetail } from "@/components/findings/finding-detail"
import { cn } from "@/lib/utils"
import type { Finding, FindingType, RiskLevel } from "@/types"
import { FileSearch, ArrowUpDown, Search } from "lucide-react"

const TYPES: (FindingType | "all")[] = [
  "all", "entity", "relationship", "timeline", "communication", "media",
  "location", "financial", "risk", "anomaly", "device",
]
const RISKS: (RiskLevel | "all")[] = ["all", "emergency", "critical", "high", "medium", "low", "none"]
const STATUSES = ["all", "open", "accept", "reject", "investigate_further", "postpone"] as const
type SortKey = "confidence" | "risk" | "created" | "agent"

const RISK_ORDER: Record<RiskLevel, number> = { emergency: 5, critical: 4, high: 3, medium: 2, low: 1, none: 0 }

export default function FindingsPage() {
  return (
    <Suspense fallback={null}>
      <FindingsExplorer />
    </Suspense>
  )
}

function FindingsExplorer() {
  const { findings, validateFinding } = useInvestigation()
  const params = useSearchParams()
  const deepLink = params.get("finding")

  const [type, setType] = useState<(typeof TYPES)[number]>("all")
  const [risk, setRisk] = useState<(typeof RISKS)[number]>("all")
  const [status, setStatus] = useState<(typeof STATUSES)[number]>("all")
  const [query, setQuery] = useState("")
  const [sort, setSort] = useState<SortKey>("confidence")
  const [openId, setOpenId] = useState<string | null>(deepLink)

  const filtered = useMemo(() => {
    const q = query.trim().toLowerCase()
    const list = findings.filter((f) => {
      if (type !== "all" && f.type !== type) return false
      if (risk !== "all" && f.risk_level !== risk) return false
      const s = f.validation?.action ?? "open"
      if (status !== "all" && s !== status) return false
      if (q && !`${f.title} ${f.description} ${f.agent_name}`.toLowerCase().includes(q)) return false
      return true
    })
    list.sort((a, b) => {
      switch (sort) {
        case "confidence": return b.confidence - a.confidence
        case "risk": return RISK_ORDER[b.risk_level] - RISK_ORDER[a.risk_level]
        case "agent": return a.agent_id - b.agent_id
        case "created": return b.created_at.localeCompare(a.created_at)
      }
    })
    return list
  }, [findings, type, risk, status, query, sort])

  const open = findings.find((f) => f.id === openId) ?? null
  const validatedCount = findings.filter((f) => f.validation).length

  return (
    <div className="space-y-4">
      <div className="grid grid-cols-2 gap-3 md:grid-cols-4">
        <Stat label="Total findings" value={findings.length} />
        <Stat label="Filtered" value={filtered.length} />
        <Stat label="Reviewed" value={validatedCount} />
        <Stat label="High+ risk" value={findings.filter((f) => RISK_ORDER[f.risk_level] >= 3).length} />
      </div>

      <Panel>
        <PanelHeader
          title="Findings explorer"
          subtitle="Every finding is evidence-backed and reviewable"
        />

        <div className="flex flex-wrap items-center gap-2 border-b border-border p-3">
          <div className="relative min-w-52 flex-1">
            <Search className="pointer-events-none absolute left-2.5 top-1/2 size-4 -translate-y-1/2 text-muted-foreground" />
            <input
              value={query}
              onChange={(e) => setQuery(e.target.value)}
              placeholder="Filter by keyword…"
              className="h-9 w-full rounded-md border border-border bg-background pl-9 pr-3 text-sm text-foreground outline-none placeholder:text-muted-foreground focus:border-ring"
            />
          </div>
          <FilterSelect label="Type" value={type} onChange={(v) => setType(v as never)} options={TYPES} />
          <FilterSelect label="Risk" value={risk} onChange={(v) => setRisk(v as never)} options={RISKS} />
          <FilterSelect label="Status" value={status} onChange={(v) => setStatus(v as never)} options={STATUSES as unknown as string[]} />
          <FilterSelect
            label="Sort"
            value={sort}
            onChange={(v) => setSort(v as SortKey)}
            options={["confidence", "risk", "created", "agent"]}
            icon={ArrowUpDown}
          />
        </div>

        {filtered.length === 0 ? (
          <EmptyState icon={FileSearch} title="No findings match" description="Adjust the filters to see more results." />
        ) : (
          <div className="overflow-x-auto">
            <table className="w-full text-sm">
              <thead>
                <tr className="border-b border-border text-left text-xs uppercase tracking-wide text-muted-foreground">
                  <th className="px-4 py-2 font-medium">Finding</th>
                  <th className="px-3 py-2 font-medium">Agent</th>
                  <th className="px-3 py-2 font-medium">Type</th>
                  <th className="px-3 py-2 font-medium">Confidence</th>
                  <th className="px-3 py-2 font-medium">Risk</th>
                  <th className="px-3 py-2 font-medium">Status</th>
                </tr>
              </thead>
              <tbody>
                {filtered.map((f) => (
                  <FindingRow key={f.id} f={f} onOpen={() => setOpenId(f.id)} active={openId === f.id} />
                ))}
              </tbody>
            </table>
          </div>
        )}
      </Panel>

      <FindingDetail finding={open} onClose={() => setOpenId(null)} onValidate={validateFinding} />
    </div>
  )
}

function FindingRow({ f, onOpen, active }: { f: Finding; onOpen: () => void; active: boolean }) {
  return (
    <tr
      onClick={onOpen}
      className={cn(
        "cursor-pointer border-b border-border transition-colors hover:bg-muted/40",
        active && "bg-muted/50",
      )}
    >
      <td className="max-w-md px-4 py-2.5">
        <div className="truncate font-medium text-foreground">{f.title}</div>
        <div className="truncate text-xs text-muted-foreground">{f.description}</div>
      </td>
      <td className="whitespace-nowrap px-3 py-2.5 text-xs text-muted-foreground">{f.agent_name}</td>
      <td className="px-3 py-2.5 text-xs capitalize text-foreground/80">{f.type}</td>
      <td className="px-3 py-2.5"><ConfidenceBadge value={f.confidence} /></td>
      <td className="px-3 py-2.5"><RiskBadge value={f.risk_level} /></td>
      <td className="px-3 py-2.5"><FindingStatusBadge value={f.validation?.action ?? "open"} /></td>
    </tr>
  )
}

function FilterSelect({
  label,
  value,
  onChange,
  options,
  icon: Icon,
}: {
  label: string
  value: string
  onChange: (v: string) => void
  options: readonly string[]
  icon?: React.ComponentType<{ className?: string }>
}) {
  return (
    <label className="flex items-center gap-1.5 rounded-md border border-border bg-background px-2.5 text-xs text-muted-foreground focus-within:border-ring">
      {Icon ? <Icon className="size-3.5" /> : <span>{label}:</span>}
      <select
        value={value}
        onChange={(e) => onChange(e.target.value)}
        className="h-9 bg-transparent pr-1 text-xs font-medium capitalize text-foreground outline-none"
      >
        {options.map((o) => (
          <option key={o} value={o} className="bg-card capitalize">
            {o.replace(/_/g, " ")}
          </option>
        ))}
      </select>
    </label>
  )
}
