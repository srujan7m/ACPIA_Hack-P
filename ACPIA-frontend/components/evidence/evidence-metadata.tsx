'use client'

import { useMemo } from 'react'
import { Card, CardContent, CardHeader, CardTitle } from '@/components/ui/card'
import { Badge } from '@/components/ui/badge'
import { Tabs, TabsContent, TabsList, TabsTrigger } from '@/components/ui/tabs'
import type { EvidenceNode, Finding } from '@/types'

interface EvidenceMetadataProps {
  selectedFile: EvidenceNode | null
  findings: Finding[]
}

export function EvidenceMetadata({ selectedFile, findings }: EvidenceMetadataProps) {
  const linkedFindings = useMemo(
    () => findings.filter((finding) => finding.source_paths.includes(selectedFile?.name ?? '') || finding.source_paths.includes(selectedFile?.path ?? '')).slice(0, 10),
    [findings, selectedFile],
  )

  const formatFileSize = (bytes?: number) => {
    if (!bytes) return 'Unknown'
    const units = ['Bytes', 'KB', 'MB', 'GB']
    const index = Math.min(Math.floor(Math.log(bytes) / Math.log(1024)), units.length - 1)
    return `${Math.round((bytes / 1024 ** index) * 100) / 100} ${units[index]}`
  }

  if (!selectedFile) {
    return (
      <div className="flex h-full items-center justify-center text-muted-foreground">
        <p className="text-sm">Select a file to view details</p>
      </div>
    )
  }

  return (
    <div className="flex h-full flex-col p-4">
      <div className="flex-1 space-y-4 overflow-y-auto">
        <div>
          <h2 className="text-lg font-semibold">{selectedFile.name}</h2>
          <p className="mt-1 text-sm text-muted-foreground">{selectedFile.path}</p>
        </div>

        <Tabs defaultValue="details" className="w-full">
          <TabsList className="grid w-full grid-cols-3">
            <TabsTrigger value="details">Details</TabsTrigger>
            <TabsTrigger value="findings">Findings</TabsTrigger>
            <TabsTrigger value="analysis">Analysis</TabsTrigger>
          </TabsList>

          <TabsContent value="details" className="space-y-4">
            <Card>
              <CardContent className="grid grid-cols-2 gap-4 pt-6">
                <div>
                  <p className="text-xs text-muted-foreground">File Size</p>
                  <p className="text-sm font-semibold">{formatFileSize(selectedFile.size)}</p>
                </div>
                <div>
                  <p className="text-xs text-muted-foreground">MIME Type</p>
                  <p className="text-sm font-semibold">{selectedFile.mime ?? 'Unknown'}</p>
                </div>
                <div className="col-span-2">
                  <p className="text-xs text-muted-foreground">SHA256 Hash</p>
                  <p className="break-all font-mono text-xs">{selectedFile.sha256 ?? 'Not available'}</p>
                </div>
                <div className="col-span-2">
                  <p className="mb-2 text-xs text-muted-foreground">Verification Status</p>
                  <Badge className={selectedFile.verified ? 'bg-green-100 text-green-800' : 'bg-yellow-100 text-yellow-800'}>
                    {selectedFile.verified ? 'Verified & Integrity Confirmed' : 'Verification Pending'}
                  </Badge>
                </div>
              </CardContent>
            </Card>
          </TabsContent>

          <TabsContent value="findings" className="space-y-3">
            <p className="text-sm text-muted-foreground">{linkedFindings.length} findings linked to this evidence</p>
            {linkedFindings.map((finding) => (
              <Card key={finding.id} className="p-3">
                <div className="space-y-2">
                  <div className="flex items-start justify-between">
                    <div>
                      <p className="text-sm font-medium">{finding.title}</p>
                      <p className="text-xs text-muted-foreground">{finding.id}</p>
                    </div>
                    <Badge variant="outline" className="text-xs">
                      {Math.round(finding.confidence * 100)}%
                    </Badge>
                  </div>
                  <Badge variant="secondary" className="text-xs">
                    {finding.type}
                  </Badge>
                </div>
              </Card>
            ))}
          </TabsContent>

          <TabsContent value="analysis" className="space-y-4">
            <Card>
              <CardHeader className="pb-3">
                <CardTitle className="text-sm">Extraction Summary</CardTitle>
              </CardHeader>
              <CardContent className="space-y-3">
                <div className="flex justify-between text-sm">
                  <span className="text-muted-foreground">Linked findings:</span>
                  <span className="font-semibold">{linkedFindings.length}</span>
                </div>
                <div className="flex justify-between text-sm">
                  <span className="text-muted-foreground">Evidence references:</span>
                  <span className="font-semibold">
                    {linkedFindings.reduce((sum, finding) => sum + finding.evidence_ids.length, 0)}
                  </span>
                </div>
                <div className="flex justify-between text-sm">
                  <span className="text-muted-foreground">Highest confidence:</span>
                  <span className="font-semibold">
                    {linkedFindings.length ? `${Math.round(Math.max(...linkedFindings.map((finding) => finding.confidence)) * 100)}%` : 'N/A'}
                  </span>
                </div>
              </CardContent>
            </Card>
          </TabsContent>
        </Tabs>
      </div>
    </div>
  )
}
