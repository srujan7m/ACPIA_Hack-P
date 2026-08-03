'use client'

import { useEffect, useState } from 'react'
import { api } from '@/lib/api'
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from '@/components/ui/card'
import { Textarea } from '@/components/ui/textarea'
import { Button } from '@/components/ui/button'
import { Tabs, TabsContent, TabsList, TabsTrigger } from '@/components/ui/tabs'
import { Badge } from '@/components/ui/badge'
import { Clock } from 'lucide-react'
import type { BoardNote, BoardHistoryEntry } from '@/types'

interface BoardSidebarProps {
  investigationId: string
}

export function BoardSidebar({ investigationId }: BoardSidebarProps) {
  const [notes, setNotes] = useState<BoardNote[]>([])
  const [history, setHistory] = useState<BoardHistoryEntry[]>([])

  const [newNote, setNewNote] = useState('')
  const [noteKind, setNoteKind] = useState<'observation' | 'question' | 'assumption' | 'follow_up'>(
    'observation',
  )

  useEffect(() => {
    api.getBoardNotes(investigationId).then(setNotes).catch(() => setNotes([]))
    api.getBoardHistory(investigationId).then(setHistory).catch(() => setHistory([]))
  }, [investigationId])

  const handleAddNote = () => {
    if (!newNote.trim()) return

    api
      .addBoardNote(investigationId, {
        author: 'Insp. R. Mehra',
        text: newNote,
        kind: noteKind,
      })
      .then((note) => {
        setNotes((previous) => [note, ...previous])
        return api.getBoardHistory(investigationId).then(setHistory)
      })
      .finally(() => {
        setNewNote('')
      })
  }

  const kindColors: Record<string, string> = {
    observation: 'bg-blue-100 text-blue-800',
    question: 'bg-yellow-100 text-yellow-800',
    assumption: 'bg-purple-100 text-purple-800',
    follow_up: 'bg-orange-100 text-orange-800',
  }

  const formatTime = (timestamp: string) => {
    const date = new Date(timestamp)
    const now = new Date()
    const diff = now.getTime() - date.getTime()
    const hours = Math.floor(diff / 3600000)

    if (hours < 1) return 'Just now'
    if (hours < 24) return `${hours}h ago`
    return date.toLocaleDateString()
  }

  return (
    <div className="h-full overflow-y-auto">
      <Tabs defaultValue="notes" className="w-full">
        <TabsList className="w-full grid grid-cols-2">
          <TabsTrigger value="notes">Notes</TabsTrigger>
          <TabsTrigger value="history">History</TabsTrigger>
        </TabsList>

        <TabsContent value="notes" className="space-y-4">
          <Card>
            <CardHeader className="pb-3">
              <CardTitle className="text-sm">Add Note</CardTitle>
            </CardHeader>
            <CardContent className="space-y-2">
              <Textarea
                value={newNote}
                onChange={(e) => setNewNote(e.target.value)}
                placeholder="Document your reasoning or observations..."
                className="min-h-20 text-xs resize-none"
              />
              <div className="flex gap-2">
                <select
                  value={noteKind}
                  onChange={(e) => setNoteKind(e.target.value as any)}
                  className="text-xs px-2 py-1 border rounded"
                >
                  <option value="observation">Observation</option>
                  <option value="question">Question</option>
                  <option value="assumption">Assumption</option>
                  <option value="follow_up">Follow-up</option>
                </select>
                <Button
                  onClick={handleAddNote}
                  disabled={!newNote.trim()}
                  size="sm"
                  className="text-xs flex-1"
                >
                  Add
                </Button>
              </div>
            </CardContent>
          </Card>

          <div className="space-y-2">
            {notes.map((note) => (
              <Card key={note.id} className="p-3">
                <div className="flex items-start justify-between gap-2 mb-2">
                  <div>
                    <p className="text-xs font-medium">{note.author}</p>
                    <p className="text-xs text-muted-foreground">{formatTime(note.timestamp)}</p>
                  </div>
                  <Badge
                    className={`text-xs ${kindColors[note.kind]}`}
                    variant="secondary"
                  >
                    {note.kind}
                  </Badge>
                </div>
                <p className="text-xs">{note.text}</p>
              </Card>
            ))}
          </div>
        </TabsContent>

        <TabsContent value="history" className="space-y-2">
          {history.map((entry) => (
            <Card key={entry.id} className="p-3">
              <div className="flex items-start gap-3">
                <Clock className="w-4 h-4 text-muted-foreground flex-shrink-0 mt-0.5" />
                <div className="flex-1 min-w-0">
                  <p className="text-xs font-medium">{entry.action}</p>
                  <p className="text-xs text-muted-foreground truncate">{entry.target}</p>
                  <div className="flex items-center gap-2 mt-1">
                    <span className="text-xs text-muted-foreground">{entry.investigator}</span>
                    <span className="text-xs text-muted-foreground">
                      {formatTime(entry.timestamp)}
                    </span>
                  </div>
                </div>
              </div>
            </Card>
          ))}
        </TabsContent>
      </Tabs>
    </div>
  )
}
