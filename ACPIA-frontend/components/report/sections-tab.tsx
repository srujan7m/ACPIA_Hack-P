'use client'

import { useState } from 'react'
import { Button } from '@/components/ui/button'
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from '@/components/ui/card'
import { Textarea } from '@/components/ui/textarea'
import { Input } from '@/components/ui/input'
import { Badge } from '@/components/ui/badge'
import { Trash2, Plus, Save } from 'lucide-react'
import type { Report, ReportSection } from '@/types'

interface SectionsTabProps {
  report: Report | null
  setReport: (report: Report) => void | Promise<void>
}

export function SectionsTab({ report, setReport }: SectionsTabProps) {
  const [editingId, setEditingId] = useState<string | null>(null)
  const [editTitle, setEditTitle] = useState('')
  const [editContent, setEditContent] = useState('')

  if (!report) {
    return (
      <Card>
        <CardContent className="pt-6 text-center text-sm text-muted-foreground">
          Generate a report draft first to manage sections
        </CardContent>
      </Card>
    )
  }

  const handleEditSection = (section: ReportSection) => {
    setEditingId(section.id)
    setEditTitle(section.title)
    setEditContent(section.content)
  }

  const handleSaveSection = () => {
    if (!editingId) return

    const updated = report.sections.map((s) =>
      s.id === editingId
        ? {
            ...s,
            title: editTitle,
            content: editContent,
            authored_by: 'investigator' as const,
          }
        : s,
    )

    void setReport({ ...report, sections: updated })
    setEditingId(null)
  }

  const handleDeleteSection = (id: string) => {
    void setReport({
      ...report,
      sections: report.sections.filter((s) => s.id !== id),
    })
  }

  const handleAddSection = () => {
    const newSection: ReportSection = {
      id: `section-${Date.now()}`,
      title: 'New Section',
      content: 'Enter section content here...',
      finding_ids: [],
      authored_by: 'investigator',
    }

    void setReport({
      ...report,
      sections: [...report.sections, newSection],
    })
  }

  return (
    <div className="space-y-4">
      <div className="flex justify-between items-center">
        <h2 className="font-semibold">Report Sections</h2>
        <Button onClick={handleAddSection} size="sm" variant="outline">
          <Plus className="w-4 h-4 mr-2" />
          Add Section
        </Button>
      </div>

      {editingId ? (
        <Card>
          <CardHeader>
            <CardTitle>Edit Section</CardTitle>
          </CardHeader>
          <CardContent className="space-y-4">
            <div>
              <label className="text-sm font-medium">Title</label>
              <Input
                value={editTitle}
                onChange={(e) => setEditTitle(e.target.value)}
                className="mt-1"
              />
            </div>
            <div>
              <label className="text-sm font-medium">Content</label>
              <Textarea
                value={editContent}
                onChange={(e) => setEditContent(e.target.value)}
                className="mt-1 min-h-48"
              />
            </div>
            <div className="flex gap-2">
              <Button onClick={handleSaveSection}>
                <Save className="w-4 h-4 mr-2" />
                Save Changes
              </Button>
              <Button variant="outline" onClick={() => setEditingId(null)}>
                Cancel
              </Button>
            </div>
          </CardContent>
        </Card>
      ) : (
        <div className="space-y-3">
          {report.sections.map((section) => (
            <Card key={section.id} className="hover:bg-muted/50 transition-colors">
              <CardContent className="pt-6">
                <div className="flex items-start justify-between">
                  <div className="flex-1">
                    <h3 className="font-semibold text-lg">{section.title}</h3>
                    <p className="text-sm text-muted-foreground mt-2 line-clamp-2">
                      {section.content}
                    </p>
                    <div className="flex gap-2 mt-3">
                      <Badge variant="secondary" className="text-xs">
                        {section.finding_ids.length} findings
                      </Badge>
                      <Badge
                        variant="outline"
                        className="text-xs"
                      >
                        {section.authored_by === 'ai' ? 'AI Generated' : 'Investigator Edited'}
                      </Badge>
                    </div>
                  </div>
                  <div className="flex gap-2 ml-4">
                    <Button
                      variant="ghost"
                      size="sm"
                      onClick={() => handleEditSection(section)}
                    >
                      Edit
                    </Button>
                    <Button
                      variant="ghost"
                      size="sm"
                      onClick={() => handleDeleteSection(section.id)}
                    >
                      <Trash2 className="w-4 h-4" />
                    </Button>
                  </div>
                </div>
              </CardContent>
            </Card>
          ))}
        </div>
      )}
    </div>
  )
}
