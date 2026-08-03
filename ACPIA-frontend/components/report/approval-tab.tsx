'use client'

import { useState } from 'react'
import { Button } from '@/components/ui/button'
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from '@/components/ui/card'
import { Textarea } from '@/components/ui/textarea'
import { Badge } from '@/components/ui/badge'
import { CheckCircle2, Clock, AlertCircle } from 'lucide-react'
import type { Report } from '@/types'

interface ApprovalTabProps {
  report: Report | null
  setReport: (report: Report) => void | Promise<void>
}

export function ApprovalTab({ report, setReport }: ApprovalTabProps) {
  const [reviewNote, setReviewNote] = useState('')
  const [isSubmitting, setIsSubmitting] = useState(false)

  if (!report) {
    return (
      <Card>
        <CardContent className="pt-6 text-center text-sm text-muted-foreground">
          Generate a report draft first to proceed to approval
        </CardContent>
      </Card>
    )
  }

  const canApprove =
    report.metrics.evidence_coverage >= 0.75 &&
    report.metrics.citation_completeness >= 0.75 &&
    report.metrics.validated_findings_pct >= 0.5

  const handleRequestChanges = async () => {
    setIsSubmitting(true)
    await new Promise((resolve) => setTimeout(resolve, 1000))

    await setReport({
      ...report,
      status: 'draft',
    })

    setReviewNote('')
    setIsSubmitting(false)
  }

  const handleApprove = async () => {
    setIsSubmitting(true)
    await new Promise((resolve) => setTimeout(resolve, 1000))

    await setReport({
      ...report,
      status: 'approved',
      approved_by: 'Insp. R. Mehra',
      approved_at: new Date().toISOString(),
    })

    setReviewNote('')
    setIsSubmitting(false)
  }

  const handleSubmitForReview = async () => {
    setIsSubmitting(true)
    await new Promise((resolve) => setTimeout(resolve, 1000))

    await setReport({
      ...report,
      status: 'review',
    })

    setReviewNote('')
    setIsSubmitting(false)
  }

  return (
    <div className="space-y-4">
      {/* Status Overview */}
      <Card>
        <CardHeader>
          <CardTitle className="flex items-center gap-2">
            {report.status === 'approved' ? (
              <>
                <CheckCircle2 className="w-5 h-5 text-green-600" />
                Report Approved
              </>
            ) : report.status === 'review' ? (
              <>
                <Clock className="w-5 h-5 text-blue-600" />
                Under Review
              </>
            ) : (
              <>
                <AlertCircle className="w-5 h-5 text-yellow-600" />
                Draft Status
              </>
            )}
          </CardTitle>
          <CardDescription>
            {report.status === 'approved'
              ? `Approved by ${report.approved_by} on ${new Date(report.approved_at || '').toLocaleDateString()}`
              : 'Submit report for investigator review and approval'}
          </CardDescription>
        </CardHeader>
      </Card>

      {/* Readiness Checklist */}
      <Card>
        <CardHeader>
          <CardTitle>Approval Readiness</CardTitle>
          <CardDescription>
            Minimum requirements for approval
          </CardDescription>
        </CardHeader>
        <CardContent className="space-y-3">
          <div className="flex items-center gap-3">
            {report.metrics.evidence_coverage >= 0.75 ? (
              <CheckCircle2 className="w-5 h-5 text-green-600 flex-shrink-0" />
            ) : (
              <AlertCircle className="w-5 h-5 text-red-600 flex-shrink-0" />
            )}
            <div>
              <p className="text-sm font-medium">Evidence Coverage ≥75%</p>
              <p className="text-xs text-muted-foreground">
                Current: {Math.round(report.metrics.evidence_coverage * 100)}%
              </p>
            </div>
          </div>

          <div className="flex items-center gap-3">
            {report.metrics.citation_completeness >= 0.75 ? (
              <CheckCircle2 className="w-5 h-5 text-green-600 flex-shrink-0" />
            ) : (
              <AlertCircle className="w-5 h-5 text-red-600 flex-shrink-0" />
            )}
            <div>
              <p className="text-sm font-medium">Citation Completeness ≥75%</p>
              <p className="text-xs text-muted-foreground">
                Current: {Math.round(report.metrics.citation_completeness * 100)}%
              </p>
            </div>
          </div>

          <div className="flex items-center gap-3">
            {report.metrics.validated_findings_pct >= 0.5 ? (
              <CheckCircle2 className="w-5 h-5 text-green-600 flex-shrink-0" />
            ) : (
              <AlertCircle className="w-5 h-5 text-red-600 flex-shrink-0" />
            )}
            <div>
              <p className="text-sm font-medium">Validated Findings ≥50%</p>
              <p className="text-xs text-muted-foreground">
                Current: {Math.round(report.metrics.validated_findings_pct * 100)}%
              </p>
            </div>
          </div>
        </CardContent>
      </Card>

      {/* Review Actions */}
      {report.status !== 'approved' && (
        <Card>
          <CardHeader>
            <CardTitle>Review Actions</CardTitle>
          </CardHeader>
          <CardContent className="space-y-4">
            <div>
              <label className="text-sm font-medium">Review Notes (Optional)</label>
              <Textarea
                value={reviewNote}
                onChange={(e) => setReviewNote(e.target.value)}
                placeholder="Add comments or feedback..."
                className="mt-2 min-h-24"
              />
            </div>

            <div className="flex gap-2">
              {report.status === 'draft' && (
                <>
                  <Button
                    onClick={handleSubmitForReview}
                    disabled={isSubmitting}
                    className="flex-1"
                  >
                    {isSubmitting ? 'Submitting...' : 'Submit for Review'}
                  </Button>
                </>
              )}

              {report.status === 'review' && canApprove && (
                <>
                  <Button
                    onClick={handleApprove}
                    disabled={isSubmitting}
                    className="flex-1 bg-green-600 hover:bg-green-700"
                  >
                    {isSubmitting ? 'Approving...' : 'Approve Report'}
                  </Button>
                  <Button
                    onClick={handleRequestChanges}
                    disabled={isSubmitting}
                    variant="outline"
                    className="flex-1"
                  >
                    {isSubmitting ? 'Sending...' : 'Request Changes'}
                  </Button>
                </>
              )}

              {report.status === 'review' && !canApprove && (
                <div className="w-full text-sm text-amber-600">
                  Report does not meet minimum requirements for approval
                </div>
              )}
            </div>
          </CardContent>
        </Card>
      )}
    </div>
  )
}
