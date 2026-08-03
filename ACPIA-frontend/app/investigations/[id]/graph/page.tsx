'use client'

import { useState } from 'react'
import { useInvestigation } from '@/components/investigation-provider'
import { Tabs, TabsContent, TabsList, TabsTrigger } from '@/components/ui/tabs'
import { EntityGraphView } from '@/components/graph/entity-graph-view'
import { TimelineView } from '@/components/graph/timeline-view'

export default function GraphPage() {
  const { id, findings } = useInvestigation()
  const [activeTab, setActiveTab] = useState('graph')

  return (
    <div className="space-y-4 h-full">
      <div>
        <h1 className="text-2xl font-bold">Entity Graph & Timeline</h1>
        <p className="text-sm text-muted-foreground">
          Visualize entities, relationships, and chronological events
        </p>
      </div>

      <Tabs value={activeTab} onValueChange={setActiveTab} className="w-full flex-1 flex flex-col">
        <TabsList className="grid w-full grid-cols-2">
          <TabsTrigger value="graph">Entity Graph</TabsTrigger>
          <TabsTrigger value="timeline">Timeline</TabsTrigger>
        </TabsList>

        <TabsContent value="graph" className="flex-1">
          <EntityGraphView investigationId={id} findings={findings} />
        </TabsContent>

        <TabsContent value="timeline" className="flex-1">
          <TimelineView investigationId={id} findings={findings} />
        </TabsContent>
      </Tabs>
    </div>
  )
}
