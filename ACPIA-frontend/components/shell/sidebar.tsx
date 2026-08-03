"use client"

import Link from "next/link"
import { usePathname, useParams } from "next/navigation"
import { cn } from "@/lib/utils"
import { IS_MOCK } from "@/lib/config"
import {
  LayoutDashboard,
  FileSearch,
  Cpu,
  Share2,
  Clock,
  FolderTree,
  ClipboardList,
  FileText,
  Send,
  Search,
  ShieldAlert,
  Boxes,
} from "lucide-react"

type NavItem = { label: string; href: string; icon: React.ComponentType<{ className?: string }> }

function investigationNav(id: string): { section: string; items: NavItem[] }[] {
  const base = `/investigations/${id}`
  return [
    {
      section: "Analysis",
      items: [
        { label: "Dashboard", href: base, icon: LayoutDashboard },
        { label: "Findings", href: `${base}/findings`, icon: FileSearch },
        { label: "Agents", href: `${base}/agents`, icon: Cpu },
        { label: "Semantic Search", href: `${base}/search`, icon: Search },
      ],
    },
    {
      section: "Evidence Graph",
      items: [
        { label: "Entity Graph", href: `${base}/graph`, icon: Share2 },
        { label: "Timeline", href: `${base}/timeline`, icon: Clock },
        { label: "Evidence", href: `${base}/evidence`, icon: FolderTree },
      ],
    },
    {
      section: "Workspace",
      items: [
        { label: "Investigation Board", href: `${base}/board`, icon: ClipboardList },
        { label: "Report Builder", href: `${base}/report`, icon: FileText },
        { label: "Data Requests", href: `${base}/requests`, icon: Send },
      ],
    },
  ]
}

const topNav: NavItem[] = [{ label: "All Investigations", href: "/", icon: Boxes }]

export function Sidebar() {
  const pathname = usePathname()
  const params = useParams<{ id?: string }>()
  const id = params?.id
  const groups = id ? investigationNav(id) : []

  return (
    <aside className="flex w-60 shrink-0 flex-col border-r border-sidebar-border bg-sidebar">
      <div className="flex h-14 items-center gap-2.5 border-b border-sidebar-border px-4">
        <span className="flex size-8 items-center justify-center rounded-md bg-sidebar-primary text-sidebar-primary-foreground">
          <ShieldAlert className="size-4.5" />
        </span>
        <div className="leading-tight">
          <div className="text-sm font-semibold text-sidebar-foreground">ACPIA</div>
          <div className="text-[10px] uppercase tracking-widest text-muted-foreground">Investigation OS</div>
        </div>
      </div>

      <nav className="flex-1 overflow-y-auto px-2 py-3">
        <ul className="space-y-0.5">
          {topNav.map((item) => {
            const active = pathname === item.href
            return (
              <li key={item.href}>
                <Link
                  href={item.href}
                  className={cn(
                    "flex items-center gap-2.5 rounded-md px-3 py-2 text-sm font-medium transition-colors",
                    active
                      ? "bg-sidebar-primary/15 text-sidebar-foreground"
                      : "text-muted-foreground hover:bg-sidebar-accent hover:text-sidebar-foreground",
                  )}
                >
                  <item.icon className="size-4" />
                  {item.label}
                </Link>
              </li>
            )
          })}
        </ul>

        {groups.map((group) => (
          <div key={group.section} className="mt-5">
            <div className="px-3 pb-1.5 text-[10px] font-semibold uppercase tracking-widest text-muted-foreground">
              {group.section}
            </div>
            <ul className="space-y-0.5">
              {group.items.map((item) => {
                const active = pathname === item.href
                return (
                  <li key={item.href}>
                    <Link
                      href={item.href}
                      className={cn(
                        "flex items-center gap-2.5 rounded-md px-3 py-2 text-sm font-medium transition-colors",
                        active
                          ? "bg-sidebar-primary/15 text-sidebar-foreground"
                          : "text-muted-foreground hover:bg-sidebar-accent hover:text-sidebar-foreground",
                      )}
                    >
                      <item.icon className="size-4" />
                      {item.label}
                    </Link>
                  </li>
                )
              })}
            </ul>
          </div>
        ))}
      </nav>

      <div className="border-t border-sidebar-border px-4 py-3">
        <div className="flex items-center gap-2 text-xs text-muted-foreground">
          <span className="size-1.5 rounded-full bg-confidence-high" />
          {IS_MOCK ? "Mock backend" : "Live backend"}
        </div>
      </div>
    </aside>
  )
}
