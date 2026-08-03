'use client'

import { useState, useEffect } from 'react'
import { api } from '@/lib/api'
import { BoardZone } from '@/types'
import { BoardZoneColumn } from './board-zone-column'
import type { BoardSuggestion } from '@/types'

interface BoardContainerProps {
  investigationId: string
}

const ZONES: BoardZone[] = [
  'Communication Network',
  'Financial Activity',
  'Location Analysis',
  'Media Evidence',
  'Known Associates',
  'Online Activity',
]

export function BoardContainer({ investigationId }: BoardContainerProps) {
  const [suggestions, setSuggestions] = useState<Map<BoardZone, BoardSuggestion[]>>(new Map())
  const [isLoading, setIsLoading] = useState(true)

  useEffect(() => {
    let active = true
    setIsLoading(true)
    api
      .getBoardSuggestions(investigationId)
      .then((items) => {
        if (!active) return
        const next = new Map<BoardZone, BoardSuggestion[]>()
        ZONES.forEach((zone) => next.set(zone, []))
        items.forEach((suggestion: any) => {
          const zone = (suggestion.zone || 'Online Activity') as BoardZone
          next.set(zone, [...(next.get(zone) || []), suggestion])
        })
        setSuggestions(next)
      })
      .finally(() => {
        if (active) setIsLoading(false)
      })

    return () => {
      active = false
    }
  }, [investigationId])

  if (isLoading) {
    return (
      <div className="flex items-center justify-center h-full">
        <div className="text-center">
          <div className="animate-spin rounded-full h-12 w-12 border-b-2 border-primary mx-auto mb-4"></div>
          <p className="text-sm text-muted-foreground">Loading investigation board...</p>
        </div>
      </div>
    )
  }

  return (
    <div className="space-y-4">
      <div className="mb-6">
        <h1 className="text-2xl font-bold">Investigation Board</h1>
        <p className="text-sm text-muted-foreground">
          Collaborate on findings, suggestions, and reasoning
        </p>
      </div>

      <div className="grid grid-cols-1 lg:grid-cols-3 gap-4">
        {ZONES.map((zone) => (
          <BoardZoneColumn
            key={zone}
            zone={zone}
            suggestions={suggestions.get(zone) || []}
            onUpdateSuggestion={(suggestion) => {
              const zoneSuggestions = suggestions.get(zone) || []
              setSuggestions(
                new Map(suggestions).set(
                  zone,
                  zoneSuggestions.map((s) => (s.id === suggestion.id ? suggestion : s)),
                ),
              )
            }}
          />
        ))}
      </div>
    </div>
  )
}
