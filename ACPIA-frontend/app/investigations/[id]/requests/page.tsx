'use client'

import { useEffect, useState } from 'react'
import { useInvestigation } from '@/components/investigation-provider'
import { Tabs, TabsContent, TabsList, TabsTrigger } from '@/components/ui/tabs'
import { ExternalRequestsList } from '@/components/requests/external-requests-list'
import { RequestForm } from '@/components/requests/request-form'
import { api } from '@/lib/api'
import type { ExternalRequest } from '@/types'

export default function RequestsPage() {
  const { id } = useInvestigation()
  const [requests, setRequests] = useState<ExternalRequest[]>([])

  useEffect(() => {
    api.getExternalRequests(id).then(setRequests).catch(() => setRequests([]))
  }, [id])

  const handleAddRequest = async (newRequest: Omit<ExternalRequest, 'id' | 'created_at'>) => {
    const request = await api.createExternalRequest(id, newRequest)
    setRequests((previous) => [request, ...previous])
  }

  const handleUpdateRequest = (requestId: string, updates: Partial<ExternalRequest>) => {
    api
      .updateExternalRequest(id, requestId, updates)
      .then((updated) => {
        setRequests((previous) => previous.map((request) => (request.id === requestId ? updated : request)))
      })
      .catch(() => {
        setRequests((previous) => previous.map((request) => (request.id === requestId ? { ...request, ...updates } : request)))
      })
  }

  const handleDeleteRequest = (requestId: string) => {
    api
      .deleteExternalRequest(id, requestId)
      .then(() => {
        setRequests((previous) => previous.filter((request) => request.id !== requestId))
      })
      .catch(() => {
        setRequests((previous) => previous.filter((request) => request.id !== requestId))
      })
  }

  return (
    <div className="space-y-4">
      <div>
        <h1 className="text-2xl font-bold">External Data Requests</h1>
        <p className="text-sm text-muted-foreground">
          Manage requests to external providers (platforms, telecom, banks)
        </p>
      </div>

      <Tabs defaultValue="list" className="w-full">
        <TabsList className="grid w-full grid-cols-2">
          <TabsTrigger value="list">All Requests ({requests.length})</TabsTrigger>
          <TabsTrigger value="create">New Request</TabsTrigger>
        </TabsList>

        <TabsContent value="list" className="space-y-4">
          <ExternalRequestsList
            requests={requests}
            onUpdateRequest={handleUpdateRequest}
            onDeleteRequest={handleDeleteRequest}
          />
        </TabsContent>

        <TabsContent value="create" className="space-y-4">
          <RequestForm onSubmit={handleAddRequest} />
        </TabsContent>
      </Tabs>
    </div>
  )
}
