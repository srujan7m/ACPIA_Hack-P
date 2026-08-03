'use client'

import { useEffect, useMemo, useState } from 'react'
import { api } from '@/lib/api'
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from '@/components/ui/card'
import { Badge } from '@/components/ui/badge'
import { Input } from '@/components/ui/input'
import type { Finding, TimelineEvent, TimelineEventType } from '@/types'

interface TimelineViewProps {
  investigationId: string
  findings: Finding[]
}

const eventTypeEmojis: Record<TimelineEventType, string> = {
  message: '💬',
  call: '📞',
  location: '📍',
  photo: '📷',
  video: '🎥',
  browser: '🌐',
  transaction: '💰',
  audio: '🔊',
  app_usage: '📱',
  system: '⚙️',
  network: '🌐',
}

const eventTypeLabels: Record<TimelineEventType, string> = {
  message: 'Message',
  call: 'Call',
  location: 'Location',
  photo: 'Photo',
  video: 'Video',
  browser: 'Browser',
  transaction: 'Transaction',
  audio: 'Audio',
  app_usage: 'App Usage',
  system: 'System',
  network: 'Network',
}

export function TimelineView({ investigationId, findings }: TimelineViewProps) {
  const [selectedEntity, setSelectedEntity] = useState<string | null>(null)
  const [searchQuery, setSearchQuery] = useState('')
  const [events, setEvents] = useState<TimelineEvent[]>([])

  useEffect(() => {
    api.getTimeline(investigationId).then(setEvents).catch(() => setEvents([]))
  }, [findings, investigationId])

  // Group by date and filter
  const groupedEvents = useMemo(() => {
    const filtered = events.filter((e) => {
      const matchesSearch =
        e.title.toLowerCase().includes(searchQuery.toLowerCase()) ||
        eventTypeLabels[e.type].toLowerCase().includes(searchQuery.toLowerCase())
      const matchesEntity = !selectedEntity || e.entity_ids.includes(selectedEntity)
      return matchesSearch && matchesEntity
    })

    const groups = new Map<string, TimelineEvent[]>()
    filtered.forEach((event) => {
      const date = new Date(event.timestamp).toLocaleDateString('en-US', {
        year: 'numeric',
        month: 'short',
        day: 'numeric',
      })
      if (!groups.has(date)) groups.set(date, [])
      groups.get(date)!.push(event)
    })

    return Array.from(groups.entries()).sort((a, b) =>
      new Date(b[1][0].timestamp).getTime() - new Date(a[1][0].timestamp).getTime(),
    )
  }, [events, selectedEntity, searchQuery])

  return (
    <div className="space-y-4 h-full flex flex-col">
      <Card className="flex-1 flex flex-col">
        <CardHeader className="pb-3">
          <CardTitle>Chronological Timeline</CardTitle>
          <CardDescription>{events.length} events spanning investigation period</CardDescription>

          <div className="flex gap-2 mt-3">
            <Input
              placeholder="Search events..."
              value={searchQuery}
              onChange={(e) => setSearchQuery(e.target.value)}
              className="text-sm"
            />
          </div>
        </CardHeader>

        <CardContent className="flex-1 overflow-y-auto">
          <div className="space-y-6">
            {groupedEvents.length === 0 ? (
              <div className="text-center py-12 text-muted-foreground">
                <p className="text-sm">No events matching filters</p>
              </div>
            ) : (
              groupedEvents.map(([date, dateEvents]) => (
                <div key={date}>
                  <h3 className="font-semibold text-sm mb-4 sticky top-0 bg-background py-2 border-b">
                    {date}
                  </h3>

                  <div className="space-y-3 ml-4 pb-4 relative">
                    {/* Timeline line */}
                    <div className="absolute left-[-16px] top-0 bottom-0 w-0.5 bg-border" />

                    {dateEvents.map((event) => (
                      <div
                        key={event.id}
                        className="flex gap-4 cursor-pointer hover:opacity-75 transition-opacity"
                      >
                        {/* Timeline dot */}
                        <div className="flex flex-col items-center">
                          <div className="w-3 h-3 rounded-full bg-primary border-2 border-background absolute -left-5" />
                        </div>

                        {/* Event card */}
                        <Card className="flex-1">
                          <CardContent className="pt-3 pb-3">
                            <div className="space-y-2">
                              <div className="flex items-start justify-between gap-2">
                                <div className="flex items-start gap-2 flex-1">
                                  <span className="text-lg">{eventTypeEmojis[event.type]}</span>
                                  <div>
                                    <p className="font-medium text-sm">{event.title}</p>
                                    <p className="text-xs text-muted-foreground">
                                      {new Date(event.timestamp).toLocaleTimeString('en-US', {
                                        hour: '2-digit',
                                        minute: '2-digit',
                                        second: '2-digit',
                                      })}
                                    </p>
                                  </div>
                                </div>
                                <Badge variant="outline" className="text-xs flex-shrink-0">
                                  {Math.round(event.confidence * 100)}%
                                </Badge>
                              </div>

                              {event.entity_ids.length > 0 && (
                                <div className="flex flex-wrap gap-1">
                                  {event.entity_ids.map((id) => (
                                    <Badge
                                      key={id}
                                      variant="secondary"
                                      className="text-xs cursor-pointer"
                                      onClick={(e) => {
                                        e.stopPropagation()
                                        setSelectedEntity(selectedEntity === id ? null : id)
                                      }}
                                    >
                                      {id}
                                    </Badge>
                                  ))}
                                </div>
                              )}

                              <div className="flex flex-wrap gap-1 text-xs">
                                <span className="text-muted-foreground">
                                  {event.evidence_ids.length} evidence files
                                </span>
                                <span className="text-muted-foreground">•</span>
                                <span className="text-muted-foreground">
                                  {event.finding_ids.length} finding(s)
                                </span>
                              </div>
                            </div>
                          </CardContent>
                        </Card>
                      </div>
                    ))}
                  </div>
                </div>
              ))
            )}
          </div>
        </CardContent>
      </Card>
    </div>
  )
}
