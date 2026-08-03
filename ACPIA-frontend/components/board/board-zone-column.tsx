'use client'

import { Card, CardContent, CardDescription, CardHeader, CardTitle } from '@/components/ui/card'
import { Badge } from '@/components/ui/badge'
import { Button } from '@/components/ui/button'
import { BoardZone, BoardSuggestion } from '@/types'
import { Check, X, MessageSquare } from 'lucide-react'

interface BoardZoneColumnProps {
  zone: BoardZone
  suggestions: BoardSuggestion[]
  onUpdateSuggestion: (suggestion: BoardSuggestion) => void
}

const zoneEmojis: Record<BoardZone, string> = {
  'Communication Network': '💬',
  'Financial Activity': '💰',
  'Location Analysis': '📍',
  'Media Evidence': '🖼️',
  'Known Associates': '👥',
  'Online Activity': '🌐',
}

const typeLabels: Record<string, string> = {
  possible_duplicate: 'Possible Duplicate',
  shared_location: 'Shared Location',
  repeated_communication: 'Repeated Communication',
  hidden_relationship: 'Hidden Relationship',
  timeline_conflict: 'Timeline Conflict',
  behavior_anomaly: 'Behavior Anomaly',
  suggested_merge: 'Merge Suggested',
  suggested_split: 'Split Suggested',
}

export function BoardZoneColumn({ zone, suggestions, onUpdateSuggestion }: BoardZoneColumnProps) {
  const handleAccept = (suggestion: BoardSuggestion) => {
    onUpdateSuggestion({
      ...suggestion,
      status: 'accept',
    })
  }

  const handleReject = (suggestion: BoardSuggestion) => {
    onUpdateSuggestion({
      ...suggestion,
      status: 'reject',
    })
  }

  const openCount = suggestions.filter((s) => s.status === 'open').length
  const resolvedCount = suggestions.length - openCount

  return (
    <Card className="flex flex-col h-full">
      <CardHeader className="pb-3">
        <div className="flex items-start justify-between">
          <div>
            <CardTitle className="flex items-center gap-2">
              <span>{zoneEmojis[zone]}</span>
              {zone}
            </CardTitle>
            <CardDescription>{openCount} open items</CardDescription>
          </div>
          {resolvedCount > 0 && (
            <Badge variant="secondary" className="text-xs">
              {resolvedCount} resolved
            </Badge>
          )}
        </div>
      </CardHeader>

      <CardContent className="flex-1 space-y-3 overflow-y-auto">
        {suggestions.length === 0 ? (
          <div className="text-center py-8 text-muted-foreground">
            <p className="text-sm">No suggestions for this zone</p>
          </div>
        ) : (
          suggestions.map((suggestion) => (
            <div
              key={suggestion.id}
              className={`border rounded-lg p-3 transition-colors ${
                suggestion.status === 'open'
                  ? 'bg-white border-border hover:bg-muted'
                  : suggestion.status === 'accept'
                    ? 'bg-green-50 border-green-200'
                    : 'bg-red-50 border-red-200'
              }`}
            >
              <div className="space-y-2">
                <div className="flex items-start justify-between gap-2">
                  <div className="flex-1">
                    <p className="font-medium text-sm">{typeLabels[suggestion.type]}</p>
                    <p className="text-xs text-muted-foreground mt-1">{suggestion.what_changed}</p>
                  </div>
                  <Badge
                    variant="outline"
                    className="text-xs flex-shrink-0"
                  >
                    {Math.round(suggestion.confidence * 100)}%
                  </Badge>
                </div>

                <p className="text-xs text-muted-foreground italic">
                  "{suggestion.why_it_matters}"
                </p>

                <div className="flex flex-wrap gap-1">
                  {suggestion.evidence_ids.map((id) => (
                    <Badge key={id} variant="secondary" className="text-xs">
                      {id}
                    </Badge>
                  ))}
                </div>

                {suggestion.status === 'open' && (
                  <div className="flex gap-2 mt-2 pt-2 border-t">
                    <Button
                      size="sm"
                      variant="default"
                      className="flex-1 h-8 text-xs"
                      onClick={() => handleAccept(suggestion)}
                    >
                      <Check className="w-3 h-3 mr-1" />
                      Accept
                    </Button>
                    <Button
                      size="sm"
                      variant="outline"
                      className="flex-1 h-8 text-xs"
                      onClick={() => handleReject(suggestion)}
                    >
                      <X className="w-3 h-3 mr-1" />
                      Reject
                    </Button>
                  </div>
                )}
              </div>
            </div>
          ))
        )}
      </CardContent>
    </Card>
  )
}
