'use client'

import { useMemo, useState } from 'react'
import { Input } from '@/components/ui/input'
import { ChevronDown, ChevronRight, CheckCircle2, AlertCircle, File, Folder } from 'lucide-react'
import type { EvidenceNode } from '@/types'

interface EvidenceTreeProps {
  tree: EvidenceNode | null
  selectedPath?: string | null
  onSelect: (node: EvidenceNode) => void
}

export function EvidenceTree({ tree, selectedPath, onSelect }: EvidenceTreeProps) {
  const [searchQuery, setSearchQuery] = useState('')
  const [expandedNodes, setExpandedNodes] = useState<Set<string>>(new Set(['/']))

  const toggleNode = (path: string) => {
    setExpandedNodes((previous) => {
      const next = new Set(previous)
      if (next.has(path)) next.delete(path)
      else next.add(path)
      return next
    })
  }

  const filterTree = (node: EvidenceNode, query: string): EvidenceNode | null => {
    const matches = node.name.toLowerCase().includes(query.toLowerCase())
    if (node.kind === 'file') return matches ? node : null
    const children = (node.children ?? [])
      .map((child) => filterTree(child, query))
      .filter(Boolean) as EvidenceNode[]
    if (matches || children.length > 0) return { ...node, children }
    return null
  }

  const displayTree = useMemo(() => {
    if (!tree) return null
    if (!searchQuery.trim()) return tree
    return filterTree(tree, searchQuery) ?? tree
  }, [searchQuery, tree])

  const NodeRow = ({ node, level = 0 }: { node: EvidenceNode; level?: number }) => {
    const isExpanded = expandedNodes.has(node.path)
    const hasChildren = !!node.children?.length
    return (
      <div>
        <div
          onClick={() => {
            if (hasChildren) toggleNode(node.path)
            onSelect(node)
          }}
          className={`flex cursor-pointer items-center gap-2 px-3 py-2 hover:bg-muted ${selectedPath === node.path ? 'bg-muted' : ''}`}
          style={{ paddingLeft: `${level * 20 + 12}px` }}
        >
          {node.kind === 'dir' && hasChildren ? (
            isExpanded ? <ChevronDown className="h-4 w-4 shrink-0" /> : <ChevronRight className="h-4 w-4 shrink-0" />
          ) : (
            <div className="w-4" />
          )}
          {node.kind === 'dir' ? (
            <Folder className="h-4 w-4 shrink-0 text-blue-600" />
          ) : (
            <File className="h-4 w-4 shrink-0 text-gray-600" />
          )}
          <span className="flex-1 truncate text-sm">{node.name}</span>
          {node.kind === 'file' && (
            <div className="flex gap-1">
              {node.verified === true && <CheckCircle2 className="h-4 w-4 text-green-600" />}
              {node.verified === false && <AlertCircle className="h-4 w-4 text-red-600" />}
              {node.verified === null && <AlertCircle className="h-4 w-4 text-yellow-600" />}
            </div>
          )}
        </div>
        {isExpanded && hasChildren && node.children!.map((child) => <NodeRow key={child.path} node={child} level={level + 1} />)}
      </div>
    )
  }

  return (
    <div className="flex h-full flex-col">
      <div className="space-y-2 border-b p-4">
        <h2 className="text-sm font-semibold">Evidence Files</h2>
        <Input
          placeholder="Search files..."
          value={searchQuery}
          onChange={(event) => setSearchQuery(event.target.value)}
          className="text-xs"
        />
      </div>

      <div className="flex-1 overflow-y-auto">
        {displayTree ? (
          <NodeRow node={displayTree} />
        ) : (
          <div className="p-4 text-sm text-muted-foreground">No evidence uploaded yet.</div>
        )}
      </div>
    </div>
  )
}
