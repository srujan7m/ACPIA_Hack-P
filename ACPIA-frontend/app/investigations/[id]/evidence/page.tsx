'use client'

import { useEffect, useMemo, useState } from 'react'
import { useInvestigation } from '@/components/investigation-provider'
import { api } from '@/lib/api'
import { EvidenceTree } from '@/components/evidence/evidence-tree'
import { EvidenceMetadata } from '@/components/evidence/evidence-metadata'
import type { EvidenceNode } from '@/types'

function firstFile(node: EvidenceNode | null): EvidenceNode | null {
  if (!node) return null
  if (node.kind === 'file') return node
  for (const child of node.children ?? []) {
    const match = firstFile(child)
    if (match) return match
  }
  return null
}

export default function EvidencePage() {
  const { id, findings } = useInvestigation()
  const [tree, setTree] = useState<EvidenceNode | null>(null)
  const [selectedFile, setSelectedFile] = useState<EvidenceNode | null>(null)

  useEffect(() => {
    api.getEvidenceTree(id).then(setTree).catch(() => setTree(null))
  }, [id])

  useEffect(() => {
    if (!selectedFile) setSelectedFile(firstFile(tree))
  }, [selectedFile, tree])

  const selectedPath = useMemo(() => selectedFile?.path ?? null, [selectedFile])

  return (
    <div className="h-full space-y-4">
      <div>
        <h1 className="text-2xl font-bold">Evidence Browser</h1>
        <p className="text-sm text-muted-foreground">Explore and manage investigation evidence files</p>
      </div>

      <div className="grid h-[calc(100%-80px)] grid-cols-3 gap-4">
        <div className="col-span-1 overflow-hidden rounded-lg border">
          <EvidenceTree tree={tree} selectedPath={selectedPath} onSelect={setSelectedFile} />
        </div>

        <div className="col-span-2 overflow-hidden rounded-lg border">
          <EvidenceMetadata selectedFile={selectedFile} findings={findings} />
        </div>
      </div>
    </div>
  )
}
