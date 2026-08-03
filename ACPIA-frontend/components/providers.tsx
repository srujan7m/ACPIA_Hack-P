'use client'

import { createContext, useCallback, useContext, useState } from 'react'
import { AlertTriangle, Bell, CheckCircle2, Info, X } from 'lucide-react'
import { cn } from '@/lib/utils'

type NotiKind = 'info' | 'success' | 'warning' | 'action'

interface Noti {
  id: string
  kind: NotiKind
  title: string
  body?: string
}

interface NotiContext {
  notify: (n: Omit<Noti, 'id'>) => void
}

const Ctx = createContext<NotiContext | null>(null)

export function useNotify() {
  const ctx = useContext(Ctx)
  if (!ctx) throw new Error('useNotify must be used within Providers')
  return ctx.notify
}

const KIND_META: Record<NotiKind, { icon: typeof Info; cls: string }> = {
  info: { icon: Info, cls: 'text-ev-browser' },
  success: { icon: CheckCircle2, cls: 'text-confidence-high' },
  warning: { icon: AlertTriangle, cls: 'text-risk-high' },
  action: { icon: Bell, cls: 'text-primary' },
}

export function Providers({ children }: { children: React.ReactNode }) {
  const [items, setItems] = useState<Noti[]>([])

  const notify = useCallback((n: Omit<Noti, 'id'>) => {
    const id = Math.random().toString(36).slice(2)
    setItems((prev) => [...prev, { ...n, id }])
    setTimeout(() => setItems((prev) => prev.filter((i) => i.id !== id)), 5200)
  }, [])

  const dismiss = (id: string) => setItems((prev) => prev.filter((i) => i.id !== id))

  return (
    <Ctx.Provider value={{ notify }}>
      {children}
      <div
        className="pointer-events-none fixed bottom-4 right-4 z-[100] flex w-[min(92vw,22rem)] flex-col gap-2"
        aria-live="polite"
        aria-atomic="false"
      >
        {items.map((n) => {
          const Meta = KIND_META[n.kind]
          const Icon = Meta.icon
          return (
            <div
              key={n.id}
              className="motion-flash pointer-events-auto flex items-start gap-3 rounded-lg border border-border bg-popover p-3 shadow-lg"
              role="status"
            >
              <Icon className={cn('mt-0.5 size-4 shrink-0', Meta.cls)} />
              <div className="min-w-0 flex-1">
                <p className="text-sm font-medium text-popover-foreground">{n.title}</p>
                {n.body ? <p className="mt-0.5 text-xs text-muted-foreground">{n.body}</p> : null}
              </div>
              <button
                onClick={() => dismiss(n.id)}
                className="rounded p-0.5 text-muted-foreground hover:text-foreground"
                aria-label="Dismiss notification"
              >
                <X className="size-3.5" />
              </button>
            </div>
          )
        })}
      </div>
    </Ctx.Provider>
  )
}
