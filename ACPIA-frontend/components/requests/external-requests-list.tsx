'use client'

import { Card, CardContent, CardDescription, CardHeader, CardTitle } from '@/components/ui/card'
import { Badge } from '@/components/ui/badge'
import { Button } from '@/components/ui/button'
import {
  CheckCircle2,
  Clock,
  AlertCircle,
  FileText,
  Send,
  CheckCheck,
  Download,
} from 'lucide-react'
import type { ExternalRequest } from '@/types'

interface ExternalRequestsListProps {
  requests: ExternalRequest[]
  onUpdateRequest: (id: string, updates: Partial<ExternalRequest>) => void
  onDeleteRequest?: (id: string) => void
}

const statusConfig: Record<
  ExternalRequest['status'],
  { icon: React.ReactNode; label: string; color: string }
> = {
  DRAFT: {
    icon: <FileText className="w-4 h-4" />,
    label: 'Draft',
    color: 'bg-gray-100 text-gray-800',
  },
  PENDING_APPROVAL: {
    icon: <Clock className="w-4 h-4" />,
    label: 'Pending Approval',
    color: 'bg-yellow-100 text-yellow-800',
  },
  APPROVED: {
    icon: <CheckCircle2 className="w-4 h-4" />,
    label: 'Approved',
    color: 'bg-green-100 text-green-800',
  },
  SENT: {
    icon: <Send className="w-4 h-4" />,
    label: 'Sent',
    color: 'bg-blue-100 text-blue-800',
  },
  AWAITING_RESPONSE: {
    icon: <AlertCircle className="w-4 h-4" />,
    label: 'Awaiting Response',
    color: 'bg-orange-100 text-orange-800',
  },
  RECEIVED: {
    icon: <CheckCheck className="w-4 h-4" />,
    label: 'Received',
    color: 'bg-purple-100 text-purple-800',
  },
}

export function ExternalRequestsList({
  requests,
  onUpdateRequest,
  onDeleteRequest,
}: ExternalRequestsListProps) {
  const groupedByStatus = requests.reduce(
    (acc, req) => {
      if (!acc[req.status]) acc[req.status] = []
      acc[req.status].push(req)
      return acc
    },
    {} as Record<ExternalRequest['status'], ExternalRequest[]>,
  )

  const statusOrder: ExternalRequest['status'][] = [
    'DRAFT',
    'PENDING_APPROVAL',
    'APPROVED',
    'SENT',
    'AWAITING_RESPONSE',
    'RECEIVED',
  ]

  const handleApprove = (id: string) => {
    onUpdateRequest(id, { status: 'APPROVED', approved_by: 'Asst. Commissioner P. Singh' })
  }

  const handleSend = (id: string) => {
    onUpdateRequest(id, { status: 'SENT' })
  }

  return (
    <div className="space-y-6">
      {statusOrder.map((status) => {
        const statusRequests = groupedByStatus[status]
        if (!statusRequests || statusRequests.length === 0) return null

        const config = statusConfig[status]

        return (
          <div key={status}>
            <h3 className="font-semibold text-sm mb-3 flex items-center gap-2">
              {config.icon}
              {config.label} ({statusRequests.length})
            </h3>

            <div className="space-y-3">
              {statusRequests.map((request) => {
                const requestConfig = statusConfig[request.status]

                return (
                  <Card key={request.id} className="hover:shadow-md transition-shadow">
                    <CardContent className="pt-6">
                      <div className="space-y-3">
                        <div className="flex items-start justify-between gap-4">
                          <div className="flex-1">
                            <div className="flex items-center gap-2">
                              <h4 className="font-semibold text-base">{request.provider}</h4>
                              <Badge
                                variant="outline"
                                className="text-xs capitalize"
                              >
                                {request.provider_type}
                              </Badge>
                            </div>
                            <p className="text-xs text-muted-foreground mt-1">{request.id}</p>
                          </div>
                          <Badge className={`text-xs flex-shrink-0 ${requestConfig.color}`}>
                            <span className="flex items-center gap-1">
                              {requestConfig.icon}
                              {requestConfig.label}
                            </span>
                          </Badge>
                        </div>

                        <div>
                          <p className="text-xs text-muted-foreground mb-1">Requested Data</p>
                          <div className="flex flex-wrap gap-1">
                            {request.data_types.map((type) => (
                              <Badge key={type} variant="secondary" className="text-xs">
                                {type}
                              </Badge>
                            ))}
                          </div>
                        </div>

                        <div className="grid grid-cols-2 gap-3 text-xs">
                          <div>
                            <p className="text-muted-foreground">Legal Basis</p>
                            <p className="font-medium">{request.legal_basis}</p>
                          </div>
                          <div>
                            <p className="text-muted-foreground">Drafted By</p>
                            <p className="font-medium">{request.drafted_by}</p>
                          </div>
                        </div>

                        {request.approved_by && (
                          <div className="text-xs bg-green-50 p-2 rounded border border-green-200">
                            <p className="text-muted-foreground">Approved By</p>
                            <p className="font-medium">{request.approved_by}</p>
                          </div>
                        )}

                        <div className="flex gap-2 mt-4">
                          {request.status === 'PENDING_APPROVAL' && (
                            <>
                              <Button
                                size="sm"
                                onClick={() => handleApprove(request.id)}
                                className="bg-green-600 hover:bg-green-700 text-xs"
                              >
                                <CheckCircle2 className="w-3 h-3 mr-1" />
                                Approve
                              </Button>
                              <Button
                                size="sm"
                                variant="outline"
                                className="text-xs"
                              >
                                Request Changes
                              </Button>
                            </>
                          )}

                          {request.status === 'APPROVED' && (
                            <Button
                              size="sm"
                              onClick={() => handleSend(request.id)}
                              className="bg-blue-600 hover:bg-blue-700 text-xs"
                            >
                              <Send className="w-3 h-3 mr-1" />
                              Send Request
                            </Button>
                          )}

                          {request.status === 'SENT' && (
                            <Button
                              size="sm"
                              variant="outline"
                              disabled
                              className="text-xs"
                            >
                              <Clock className="w-3 h-3 mr-1" />
                              Awaiting Response
                            </Button>
                          )}

                          {request.status === 'RECEIVED' && (
                            <Button
                              size="sm"
                              className="bg-purple-600 hover:bg-purple-700 text-xs"
                            >
                              <Download className="w-3 h-3 mr-1" />
                              View Response
                            </Button>
                          )}

                          {request.status === 'DRAFT' && (
                            <>
                              <Button
                                size="sm"
                                variant="outline"
                                className="text-xs"
                              >
                                Edit & Submit
                              </Button>
                              {onDeleteRequest && (
                                <Button
                                  size="sm"
                                  variant="ghost"
                                  className="text-xs text-red-600 hover:text-red-700"
                                  onClick={() => onDeleteRequest(request.id)}
                                >
                                  Delete
                                </Button>
                              )}
                            </>
                          )}
                        </div>
                      </div>
                    </CardContent>
                  </Card>
                )
              })}
            </div>
          </div>
        )
      })}
    </div>
  )
}
