"use client"

import Link from "next/link"
import { useRouter } from "next/navigation"
import { useMemo, useState } from "react"
import { api } from "@/lib/api"
import { RiskBadge } from "@/components/ui/badges"
import { EmptyState, Loading } from "@/components/ui/panel"
import { relativeTime } from "@/lib/format"
import { ShieldAlert, ArrowRight, Boxes, Plus } from "lucide-react"
import { useApi } from "@/hooks/use-api"

export default function InvestigationsListPage() {
  const router = useRouter()
  const { data: investigations, loading, refetch } = useApi(() => api.listInvestigations(), [])
  const [creating, setCreating] = useState(false)
  const [title, setTitle] = useState("")
  const [description, setDescription] = useState("")
  const [victimAge, setVictimAge] = useState("")
  const [primaryLanguage, setPrimaryLanguage] = useState("english")
  const [suspectCount, setSuspectCount] = useState("0")

  const canCreate = useMemo(() => title.trim().length > 2 && !creating, [title, creating])

  async function handleCreate() {
    if (!canCreate) return
    setCreating(true)
    try {
      const investigation = await api.createInvestigation({
        title: title.trim(),
        description: description.trim(),
        victim_age: victimAge ? Number(victimAge) : null,
        primary_language: primaryLanguage.trim() || "english",
        suspect_count: Number(suspectCount || 0),
      })
      refetch()
      router.push(`/investigations/${investigation.id}`)
    } finally {
      setCreating(false)
    }
  }

  return (
    <div className="min-h-screen bg-background text-foreground">
      <header className="border-b border-border bg-background/80 backdrop-blur">
        <div className="mx-auto flex max-w-6xl items-center gap-3 px-6 py-4">
          <span className="flex size-9 items-center justify-center rounded-md bg-primary text-primary-foreground">
            <ShieldAlert className="size-5" />
          </span>
          <div>
            <h1 className="text-base font-semibold">ACPIA - Investigation Operating System</h1>
            <p className="text-xs text-muted-foreground">
              Evidence-backed, explainable, human-directed child-protection analysis
            </p>
          </div>
        </div>
      </header>

      <main className="mx-auto max-w-6xl px-6 py-8">
        <div className="grid gap-6 lg:grid-cols-[1.5fr_1fr]">
          <section>
            <div className="mb-5 flex items-center justify-between">
              <div>
                <h2 className="text-lg font-semibold">Active investigations</h2>
                <p className="text-sm text-muted-foreground">Select a case to open the analysis workspace.</p>
              </div>
            </div>

            {loading && <Loading label="Loading investigations..." />}

            {!loading && (!investigations || investigations.length === 0) && (
              <EmptyState
                icon={Boxes}
                title="No investigations yet"
                description="Create a new investigation to start the AI-assisted workflow."
              />
            )}

            {!loading && investigations && investigations.length > 0 && (
              <ul className="grid gap-3 md:grid-cols-2">
                {investigations.map((inv) => (
                  <li key={inv.id}>
                    <Link
                      href={`/investigations/${inv.id}`}
                      className="group flex flex-col gap-3 rounded-lg border border-border bg-card p-4 transition-colors hover:border-ring"
                    >
                      <div className="flex items-start justify-between gap-3">
                        <div className="min-w-0">
                          <div className="truncate text-sm font-semibold text-card-foreground">{inv.title}</div>
                          <div className="mt-0.5 font-mono text-xs text-muted-foreground">{inv.id}</div>
                        </div>
                        <RiskBadge value={inv.risk_level} score={inv.risk_score} />
                      </div>

                      <p className="line-clamp-2 text-sm text-muted-foreground">{inv.description}</p>

                      <div className="mt-auto flex items-center justify-between border-t border-border pt-3 text-xs text-muted-foreground">
                        <span>{inv.status}</span>
                        <span className="flex items-center gap-1.5">
                          Updated {relativeTime(inv.updated_at)}
                          <ArrowRight className="size-3.5 transition-transform group-hover:translate-x-0.5" />
                        </span>
                      </div>
                    </Link>
                  </li>
                ))}
              </ul>
            )}
          </section>

          <section className="rounded-xl border border-border bg-card p-5">
            <div className="mb-4 flex items-center gap-2">
              <span className="flex size-8 items-center justify-center rounded-md bg-primary/10 text-primary">
                <Plus className="size-4" />
              </span>
              <div>
                <h3 className="text-base font-semibold">New Investigation</h3>
                <p className="text-xs text-muted-foreground">Create and enter a new case workspace.</p>
              </div>
            </div>

            <div className="space-y-3">
              <label className="block text-sm">
                <span className="mb-1 block text-muted-foreground">Title</span>
                <input
                  value={title}
                  onChange={(event) => setTitle(event.target.value)}
                  placeholder="Child exploitation review - Device A"
                  className="h-10 w-full rounded-md border border-border bg-background px-3 text-sm outline-none focus:border-ring"
                />
              </label>

              <label className="block text-sm">
                <span className="mb-1 block text-muted-foreground">Description</span>
                <textarea
                  value={description}
                  onChange={(event) => setDescription(event.target.value)}
                  placeholder="Case summary, seizure context, or operating hypothesis..."
                  className="min-h-24 w-full rounded-md border border-border bg-background px-3 py-2 text-sm outline-none focus:border-ring"
                />
              </label>

              <div className="grid gap-3 sm:grid-cols-3">
                <label className="block text-sm">
                  <span className="mb-1 block text-muted-foreground">Victim Age</span>
                  <input
                    value={victimAge}
                    onChange={(event) => setVictimAge(event.target.value)}
                    inputMode="numeric"
                    className="h-10 w-full rounded-md border border-border bg-background px-3 text-sm outline-none focus:border-ring"
                  />
                </label>
                <label className="block text-sm">
                  <span className="mb-1 block text-muted-foreground">Language</span>
                  <input
                    value={primaryLanguage}
                    onChange={(event) => setPrimaryLanguage(event.target.value)}
                    className="h-10 w-full rounded-md border border-border bg-background px-3 text-sm outline-none focus:border-ring"
                  />
                </label>
                <label className="block text-sm">
                  <span className="mb-1 block text-muted-foreground">Suspects</span>
                  <input
                    value={suspectCount}
                    onChange={(event) => setSuspectCount(event.target.value)}
                    inputMode="numeric"
                    className="h-10 w-full rounded-md border border-border bg-background px-3 text-sm outline-none focus:border-ring"
                  />
                </label>
              </div>

              <button
                type="button"
                disabled={!canCreate}
                onClick={handleCreate}
                className="inline-flex h-10 w-full items-center justify-center rounded-md bg-primary px-4 text-sm font-semibold text-primary-foreground transition-opacity hover:opacity-90 disabled:cursor-not-allowed disabled:opacity-50"
              >
                {creating ? "Creating..." : "Create Investigation"}
              </button>
            </div>
          </section>
        </div>
      </main>
    </div>
  )
}
