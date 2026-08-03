"use client"

import { cn } from "@/lib/utils"
import type { ConnectionStatus } from "@/hooks/use-websocket"
import { Wifi, WifiOff, RefreshCw, Loader2 } from "lucide-react"

const META: Record<ConnectionStatus, { label: string; dot: string; text: string; icon: React.ComponentType<{ className?: string }>; spin?: boolean }> = {
  connecting: { label: "Connecting", dot: "bg-risk-medium", text: "text-risk-medium", icon: Loader2, spin: true },
  connected: { label: "Live", dot: "bg-confidence-high", text: "text-confidence-high", icon: Wifi },
  polling: { label: "Polling fallback", dot: "bg-risk-high", text: "text-risk-high", icon: RefreshCw, spin: true },
  disconnected: { label: "Offline", dot: "bg-risk-critical", text: "text-risk-critical", icon: WifiOff },
}

export function ConnectionStatusPill({ status }: { status: ConnectionStatus }) {
  const meta = META[status]
  const Icon = meta.icon
  return (
    <span className="inline-flex items-center gap-2 rounded-full border border-border bg-card px-2.5 py-1 text-xs font-medium">
      <span className={cn("relative flex size-2 items-center justify-center")}>
        {status === "connected" && (
          <span className={cn("absolute inline-flex size-2 animate-ping rounded-full opacity-60", meta.dot)} />
        )}
        <span className={cn("size-2 rounded-full", meta.dot)} />
      </span>
      <Icon className={cn("size-3.5", meta.text, meta.spin && "animate-spin")} />
      <span className={meta.text}>{meta.label}</span>
    </span>
  )
}
