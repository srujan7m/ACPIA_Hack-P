'use client'

import { Card, CardContent, CardDescription, CardHeader, CardTitle } from '@/components/ui/card'
import { Progress } from '@/components/ui/progress'
import { AlertCircle, CheckCircle, AlertTriangle } from 'lucide-react'
import type { Report } from '@/types'

interface MetricsTabProps {
  report: Report | null
}

export function MetricsTab({ report }: MetricsTabProps) {
  if (!report) {
    return (
      <Card>
        <CardContent className="pt-6 text-center text-sm text-muted-foreground">
          Generate a report to view quality metrics
        </CardContent>
      </Card>
    )
  }

  const metrics = report.metrics
  const metricsList = [
    {
      label: 'Evidence Coverage',
      value: metrics.evidence_coverage,
      description: 'Percentage of findings backed by evidence',
    },
    {
      label: 'Citation Completeness',
      value: metrics.citation_completeness,
      description: 'Findings properly cited with source references',
    },
    {
      label: 'Validated Findings',
      value: metrics.validated_findings_pct,
      description: 'Percentage of findings approved by investigator',
    },
    {
      label: 'Timeline Completeness',
      value: metrics.timeline_completeness,
      description: 'Chronological coverage of events',
    },
    {
      label: 'Relationship Validation',
      value: metrics.relationship_validation_rate,
      description: 'Entity relationships verified and documented',
    },
  ]

  const getStatusIcon = (value: number) => {
    if (value >= 0.8) return <CheckCircle className="w-5 h-5 text-green-600" />
    if (value >= 0.6) return <AlertTriangle className="w-5 h-5 text-yellow-600" />
    return <AlertCircle className="w-5 h-5 text-red-600" />
  }

  return (
    <div className="space-y-4">
      <Card>
        <CardHeader>
          <CardTitle>Quality Metrics</CardTitle>
          <CardDescription>
            Assess report completeness and validation coverage
          </CardDescription>
        </CardHeader>
        <CardContent className="space-y-6">
          {metricsList.map((metric) => (
            <div key={metric.label} className="space-y-2">
              <div className="flex items-center justify-between">
                <div className="flex items-center gap-2">
                  {getStatusIcon(metric.value)}
                  <div>
                    <p className="font-medium text-sm">{metric.label}</p>
                    <p className="text-xs text-muted-foreground">{metric.description}</p>
                  </div>
                </div>
                <span className="font-semibold text-sm">
                  {Math.round(metric.value * 100)}%
                </span>
              </div>
              <Progress value={metric.value * 100} className="h-2" />
            </div>
          ))}
        </CardContent>
      </Card>

      <Card>
        <CardHeader>
          <CardTitle>Outstanding Items</CardTitle>
          <CardDescription>
            Issues requiring investigator attention
          </CardDescription>
        </CardHeader>
        <CardContent>
          <div className="space-y-2">
            <div className="flex items-start gap-2 text-sm">
              <AlertCircle className="w-4 h-4 text-yellow-600 mt-0.5 flex-shrink-0" />
              <span>
                {metrics.outstanding_questions} questions requiring follow-up evidence
              </span>
            </div>
            <div className="flex items-start gap-2 text-sm">
              <AlertCircle className="w-4 h-4 text-yellow-600 mt-0.5 flex-shrink-0" />
              <span>
                {Math.round((1 - metrics.validated_findings_pct) * 100)}% of findings need
                validation
              </span>
            </div>
            <div className="flex items-start gap-2 text-sm">
              <AlertCircle className="w-4 h-4 text-yellow-600 mt-0.5 flex-shrink-0" />
              <span>
                {Math.round((1 - metrics.citation_completeness) * 100)}% of citations need
                completion
              </span>
            </div>
          </div>
        </CardContent>
      </Card>
    </div>
  )
}
