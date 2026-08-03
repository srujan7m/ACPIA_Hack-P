"use client"

import { useState } from "react"
import { useInvestigation } from "@/components/investigation-provider"
import { api } from "@/lib/api"
import { Panel, PanelHeader, EmptyState, Loading } from "@/components/ui/panel"
import { ConfidenceBadge, RiskBadge } from "@/components/ui/badges"
import { FindingDetail } from "@/components/findings/finding-detail"
import type { Finding } from "@/types"
import { Search, Sparkles } from "lucide-react"

const EXAMPLES = [
  "grooming language patterns",
  "shared device between suspects",
  "deleted images recovered",
  "late-night communication spikes",
]

export default function SemanticSearchPage() {
  const { id, validateFinding } = useInvestigation()
  const [query, setQuery] = useState("")
  const [results, setResults] = useState<{ finding: Finding; score: number }[] | null>(null)
  const [loading, setLoading] = useState(false)
  const [openId, setOpenId] = useState<string | null>(null)

  async function run(q: string) {
    setQuery(q)
    if (!q.trim()) {
      setResults(null)
      return
    }
    setLoading(true)
    const r = await api.searchFindings(id, q)
    setResults(r)
    setLoading(false)
  }

  const open = results?.find((r) => r.finding.id === openId)?.finding ?? null
  const maxScore = results && results.length > 0 ? results[0].score : 1

  return (
    <div className="mx-auto max-w-3xl space-y-4">
      <Panel className="p-4">
        <div className="mb-1 flex items-center gap-2">
          <Sparkles className="size-4 text-primary" />
          <h2 className="text-sm font-semibold text-foreground">Semantic finding search</h2>
        </div>
        <p className="mb-3 text-xs text-muted-foreground">
          Vector search across all agent findings (Qdrant-backed). Results ranked by relevance and confidence.
        </p>
        <form
          onSubmit={(e) => {
            e.preventDefault()
            run(query)
          }}
          className="relative"
        >
          <Search className="pointer-events-none absolute left-3 top-1/2 size-4 -translate-y-1/2 text-muted-foreground" />
          <input
            value={query}
            onChange={(e) => setQuery(e.target.value)}
            placeholder="Describe what you're looking for…"
            className="h-11 w-full rounded-md border border-border bg-background pl-10 pr-24 text-sm text-foreground outline-none placeholder:text-muted-foreground focus:border-ring"
          />
          <button
            type="submit"
            className="absolute right-1.5 top-1/2 -translate-y-1/2 rounded-md bg-primary px-3 py-1.5 text-xs font-semibold text-primary-foreground transition-opacity hover:opacity-90"
          >
            Search
          </button>
        </form>
        <div className="mt-3 flex flex-wrap gap-1.5">
          {EXAMPLES.map((ex) => (
            <button
              key={ex}
              type="button"
              onClick={() => run(ex)}
              className="rounded-full border border-border bg-card px-2.5 py-1 text-xs text-muted-foreground transition-colors hover:border-ring hover:text-foreground"
            >
              {ex}
            </button>
          ))}
        </div>
      </Panel>

      {loading && <Loading label="Running vector search…" />}

      {!loading && results && (
        <Panel>
          <PanelHeader title="Results" subtitle={`${results.length} matches for "${query}"`} />
          {results.length === 0 ? (
            <EmptyState icon={Search} title="No matches" description="Try broader or different terms." />
          ) : (
            <ul className="divide-y divide-border">
              {results.map(({ finding, score }) => (
                <li key={finding.id}>
                  <button
                    type="button"
                    onClick={() => setOpenId(finding.id)}
                    className="flex w-full items-start gap-3 px-4 py-3 text-left transition-colors hover:bg-muted/40"
                  >
                    <div className="flex w-12 shrink-0 flex-col items-center">
                      <span className="font-mono text-sm font-semibold text-primary">
                        {(score / maxScore).toFixed(2)}
                      </span>
                      <span className="text-[10px] uppercase text-muted-foreground">score</span>
                      <div className="mt-1 h-1 w-full overflow-hidden rounded-full bg-muted">
                        <div className="h-full bg-primary" style={{ width: `${(score / maxScore) * 100}%` }} />
                      </div>
                    </div>
                    <div className="min-w-0 flex-1">
                      <div className="truncate text-sm font-medium text-foreground">{finding.title}</div>
                      <div className="line-clamp-2 text-xs text-muted-foreground">{finding.description}</div>
                      <div className="mt-1.5 flex items-center gap-1.5">
                        <span className="text-xs text-muted-foreground">{finding.agent_name}</span>
                        <ConfidenceBadge value={finding.confidence} />
                        <RiskBadge value={finding.risk_level} />
                      </div>
                    </div>
                  </button>
                </li>
              ))}
            </ul>
          )}
        </Panel>
      )}

      <FindingDetail finding={open} onClose={() => setOpenId(null)} onValidate={validateFinding} />
    </div>
  )
}
