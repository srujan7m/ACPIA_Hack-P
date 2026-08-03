'use client'

import { useEffect, useState } from 'react'
import { useInvestigation } from '@/components/investigation-provider'
import { Tabs, TabsContent, TabsList, TabsTrigger } from '@/components/ui/tabs'
import { DraftTab } from '@/components/report/draft-tab'
import { SectionsTab } from '@/components/report/sections-tab'
import { MetricsTab } from '@/components/report/metrics-tab'
import { ApprovalTab } from '@/components/report/approval-tab'
import { api } from '@/lib/api'
import type { Report } from '@/types'

export default function ReportPage() {
  const { id } = useInvestigation()
  const [report, setReport] = useState<Report | null>(null)
  const [activeTab, setActiveTab] = useState('draft')

  useEffect(() => {
    api.getReport(id).then(setReport).catch(() => setReport(null))
  }, [id])

  async function persistReport(next: Report) {
    setReport(next)
    try {
      const saved = await api.saveReport(id, next)
      setReport(saved)
    } catch {
      // Keep optimistic client state if persistence is temporarily unavailable.
    }
  }

  return (
    <div className="space-y-4">
      <div className="flex items-center justify-between">
        <div>
          <h1 className="text-2xl font-bold">Report Builder</h1>
          <p className="text-sm text-muted-foreground">
            Create and manage investigation findings report
          </p>
        </div>
        {report && (
          <div className="flex items-center gap-2">
            <span className="text-sm font-medium">Status:</span>
            <span
              className={`px-3 py-1 rounded-full text-xs font-medium ${
                report.status === 'approved'
                  ? 'bg-green-100 text-green-800'
                  : report.status === 'review'
                    ? 'bg-blue-100 text-blue-800'
                    : 'bg-yellow-100 text-yellow-800'
              }`}
            >
              {report.status.charAt(0).toUpperCase() + report.status.slice(1)}
            </span>
          </div>
        )}
      </div>

      <Tabs value={activeTab} onValueChange={setActiveTab} className="w-full">
        <TabsList className="grid w-full grid-cols-4">
          <TabsTrigger value="draft">Draft</TabsTrigger>
          <TabsTrigger value="sections">Sections</TabsTrigger>
          <TabsTrigger value="metrics">Metrics</TabsTrigger>
          <TabsTrigger value="approval">Approval</TabsTrigger>
        </TabsList>

        <TabsContent value="draft" className="space-y-4">
          <DraftTab investigationId={id} report={report} setReport={persistReport} />
        </TabsContent>

        <TabsContent value="sections" className="space-y-4">
          <SectionsTab report={report} setReport={persistReport} />
        </TabsContent>

        <TabsContent value="metrics" className="space-y-4">
          <MetricsTab report={report} />
        </TabsContent>

        <TabsContent value="approval" className="space-y-4">
          <ApprovalTab report={report} setReport={persistReport} />
        </TabsContent>
      </Tabs>
    </div>
  )
}
