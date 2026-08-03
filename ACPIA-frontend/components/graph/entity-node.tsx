"use client"

import { Handle, Position, type NodeProps } from "@xyflow/react"
import { cn } from "@/lib/utils"
import { ENTITY_META } from "@/lib/tokens"
import type { EntityType, CreationSource } from "@/types"

export type EntityNodeData = {
  label: string
  entityType: EntityType
  confidence: number
  evidenceCount: number
  source: CreationSource
  selected?: boolean
}

export function EntityNode({ data, selected }: NodeProps & { data: EntityNodeData }) {
  const meta = ENTITY_META[data.entityType] ?? { text: "text-foreground", dot: "bg-muted-foreground", icon: null }
  const Icon = meta.icon

  return (
    <div
      className={cn(
        "flex min-w-36 max-w-48 items-center gap-2 rounded-lg border bg-card px-3 py-2 shadow-sm transition-all",
        selected ? "border-ring ring-2 ring-ring" : "border-border",
        data.source === "investigator" && "border-dashed",
      )}
    >
      <Handle type="target" position={Position.Left} className="!size-1.5 !border-0 !bg-muted-foreground" />
      <span className={cn("flex size-7 shrink-0 items-center justify-center rounded-md bg-muted", meta.text)}>
        {Icon ? <Icon className="size-3.5" /> : <span className={cn("size-2 rounded-full", meta.dot)} />}
      </span>
      <div className="min-w-0 flex-1">
        <div className="truncate text-xs font-semibold text-card-foreground">{data.label}</div>
        <div className="flex items-center gap-1.5">
          <span className={cn("text-[10px] font-medium", meta.text)}>{data.entityType}</span>
          <span className="font-mono text-[10px] text-muted-foreground">{Math.round(data.confidence * 100)}%</span>
        </div>
      </div>
      <Handle type="source" position={Position.Right} className="!size-1.5 !border-0 !bg-muted-foreground" />
    </div>
  )
}
