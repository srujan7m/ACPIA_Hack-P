'use client'

import { useState } from 'react'
import { useInvestigation } from '@/components/investigation-provider'
import { api } from '@/lib/api'
import { Button } from '@/components/ui/button'
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from '@/components/ui/card'
import { Badge } from '@/components/ui/badge'
import type { Report } from '@/types'

interface DraftTabProps {
  investigationId: string
  report: Report | null
  setReport: (report: Report) => void | Promise<void>
}

export function DraftTab({ investigationId, report, setReport }: DraftTabProps) {
  const { findings } = useInvestigation()
  const [isGenerating, setIsGenerating] = useState(false)
  const [selectedFindings, setSelectedFindings] = useState<Set<string>>(new Set())

  const handleGenerateReport = async () => {
    setIsGenerating(true)
    try {
      const generated = await api.generateReport(investigationId)
      await setReport(generated)
    } finally {
      setIsGenerating(false)
    }
  }

  const handleToggleFinding = (findingId: string) => {
    const newSelected = new Set(selectedFindings)
    if (newSelected.has(findingId)) {
      newSelected.delete(findingId)
    } else {
      newSelected.add(findingId)
    }
    setSelectedFindings(newSelected)
  }

  return (
    <div className="space-y-4">
      <Card>
        <CardHeader>
          <CardTitle>Generate Report</CardTitle>
          <CardDescription>
            AI will analyze findings and create initial sections
          </CardDescription>
        </CardHeader>
        <CardContent className="space-y-4">
          <div className="space-y-2">
            <p className="text-sm font-medium">Available Findings: {findings.length}</p>
            <div className="max-h-64 space-y-2 overflow-y-auto rounded-lg border p-3">
              {findings.map((finding) => (
                <div
                  key={finding.id}
                  className="flex items-start gap-3 rounded border p-2 hover:bg-muted cursor-pointer"
                  onClick={() => handleToggleFinding(finding.id)}
                >
                  <input
                    type="checkbox"
                    checked={selectedFindings.has(finding.id)}
                    onChange={() => {}}
                    className="mt-1"
                  />
                  <div className="flex-1">
                    <p className="text-sm font-medium">{finding.title}</p>
                    <p className="text-xs text-muted-foreground">{finding.type}</p>
                  </div>
                  <Badge variant="outline" className="ml-auto">
                    {Math.round(finding.confidence * 100)}%
                  </Badge>
                </div>
              ))}
            </div>
          </div>

          <Button
            onClick={handleGenerateReport}
            disabled={isGenerating || findings.length === 0}
            className="w-full"
          >
            {isGenerating ? 'Generating...' : 'Generate Report'}
          </Button>
        </CardContent>
      </Card>

      {report && (
        <Card>
          <CardHeader>
            <CardTitle>Generated Sections</CardTitle>
            <CardDescription>
              {report.sections.length} sections ready for review
            </CardDescription>
          </CardHeader>
          <CardContent className="space-y-3">
            {report.sections.map((section) => (
              <div key={section.id} className="border rounded-lg p-3">
                <h3 className="font-medium">{section.title}</h3>
                <p className="text-sm text-muted-foreground mt-1">{section.content}</p>
                <div className="flex gap-2 mt-2">
                  <Badge variant="secondary" className="text-xs">
                    {section.finding_ids.length} findings
                  </Badge>
                  <Badge variant="outline" className="text-xs">
                    {section.authored_by === 'ai' ? 'AI Generated' : 'Human Edited'}
                  </Badge>
                </div>
              </div>
            ))}
          </CardContent>
        </Card>
      )}
    </div>
  )
}
