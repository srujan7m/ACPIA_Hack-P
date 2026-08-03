'use client'

import { useState, useEffect, useRef } from 'react'
import { api } from '@/lib/api'
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from '@/components/ui/card'
import { Badge } from '@/components/ui/badge'
import { Button } from '@/components/ui/button'
import { ZoomIn, ZoomOut, RotateCcw } from 'lucide-react'
import type { Finding, GraphNode, GraphEdge, EntityType } from '@/types'

interface EntityGraphViewProps {
  investigationId: string
  findings: Finding[]
}

export function EntityGraphView({ investigationId, findings }: EntityGraphViewProps) {
  const canvasRef = useRef<HTMLCanvasElement>(null)
  const [selectedNode, setSelectedNode] = useState<GraphNode | null>(null)
  const [zoom, setZoom] = useState(1)
  const [pan, setPan] = useState({ x: 0, y: 0 })
  const [nodes, setNodes] = useState<GraphNode[]>([])
  const [edges, setEdges] = useState<GraphEdge[]>([])

  useEffect(() => {
    api
      .getGraph(investigationId)
      .then((graph) => {
        setNodes(graph.nodes)
        setEdges(graph.edges)
      })
      .catch(() => {
        setNodes([])
        setEdges([])
      })
  }, [findings, investigationId])

  const typeColors: Record<EntityType, string> = {
    Person: '#ef4444',
    Phone: '#3b82f6',
    Email: '#8b5cf6',
    Username: '#ec4899',
    Device: '#f59e0b',
    App: '#10b981',
    File: '#6366f1',
    URL: '#14b8a6',
    Location: '#f97316',
    Account: '#06b6d4',
    Organization: '#84cc16',
    IP: '#64748b',
    Timestamp: '#94a3b8',
    Transaction: '#d946ef',
    NetworkEvent: '#0ea5e9',
  }

  const handleZoom = (direction: 'in' | 'out') => {
    setZoom((z) => (direction === 'in' ? Math.min(z + 0.2, 3) : Math.max(z - 0.2, 0.5)))
  }

  const handleReset = () => {
    setZoom(1)
    setPan({ x: 0, y: 0 })
    setSelectedNode(null)
  }

  return (
    <div className="space-y-4 h-full flex flex-col">
      <Card className="flex-1 flex flex-col">
        <CardHeader className="pb-3">
          <div className="flex items-center justify-between">
            <div>
              <CardTitle>Entity Relationship Graph</CardTitle>
              <CardDescription>{nodes.length} entities, {edges.length} relationships</CardDescription>
            </div>
            <div className="flex gap-2">
              <Button size="sm" variant="outline" onClick={() => handleZoom('in')}>
                <ZoomIn className="w-4 h-4" />
              </Button>
              <Button size="sm" variant="outline" onClick={() => handleZoom('out')}>
                <ZoomOut className="w-4 h-4" />
              </Button>
              <Button size="sm" variant="outline" onClick={handleReset}>
                <RotateCcw className="w-4 h-4" />
              </Button>
            </div>
          </div>
        </CardHeader>

        <CardContent className="flex-1 relative bg-muted/30 rounded-lg overflow-hidden min-h-96">
          {/* Canvas Background */}
          <svg className="absolute inset-0 w-full h-full">
            <defs>
              <marker
                id="arrowhead"
                markerWidth="10"
                markerHeight="10"
                refX="9"
                refY="3"
                orient="auto"
              >
                <polygon points="0 0, 10 3, 0 6" fill="#9ca3af" />
              </marker>
            </defs>
            {/* Grid background */}
            <defs>
              <pattern id="grid" width="20" height="20" patternUnits="userSpaceOnUse">
                <path d="M 20 0 L 0 0 0 20" fill="none" stroke="#e5e7eb" strokeWidth="0.5" />
              </pattern>
            </defs>
            <rect width="100%" height="100%" fill="url(#grid)" />

            {/* Edges */}
            {edges.map((edge) => {
              const sourceNode = nodes.find((n) => n.id === edge.source)
              const targetNode = nodes.find((n) => n.id === edge.target)

              if (!sourceNode || !targetNode) return null

              const x1 = (sourceNode.x || 0) * zoom + pan.x
              const y1 = (sourceNode.y || 0) * zoom + pan.y
              const x2 = (targetNode.x || 0) * zoom + pan.x
              const y2 = (targetNode.y || 0) * zoom + pan.y

              return (
                <g key={edge.id}>
                  <line
                    x1={x1}
                    y1={y1}
                    x2={x2}
                    y2={y2}
                    stroke={edge.validation ? '#10b981' : '#9ca3af'}
                    strokeWidth={2 * zoom}
                    markerEnd="url(#arrowhead)"
                    opacity={edge.confidence}
                  />
                  {/* Edge label */}
                  <text
                    x={(x1 + x2) / 2}
                    y={(y1 + y2) / 2 - 5}
                    textAnchor="middle"
                    fontSize={12}
                    fill="#6b7280"
                    pointerEvents="none"
                    className="bg-white px-1"
                  >
                    {edge.type}
                  </text>
                </g>
              )
            })}

            {/* Nodes */}
            {nodes.map((node) => {
              const x = (node.x || 0) * zoom + pan.x
              const y = (node.y || 0) * zoom + pan.y
              const isSelected = selectedNode?.id === node.id

              return (
                <g
                  key={node.id}
                  onClick={() => setSelectedNode(node)}
                  style={{ cursor: 'pointer' }}
                >
                  {/* Node circle */}
                  <circle
                    cx={x}
                    cy={y}
                    r={35 * zoom}
                    fill={typeColors[node.type]}
                    opacity={node.confidence}
                    stroke={isSelected ? '#000' : 'none'}
                    strokeWidth={2}
                  />

                  {/* Node label */}
                  <text
                    x={x}
                    y={y}
                    textAnchor="middle"
                    dy="0.3em"
                    fontSize={11}
                    fill="white"
                    fontWeight="bold"
                    pointerEvents="none"
                    className="line-clamp-2"
                  >
                    {node.label.length > 15 ? node.label.substring(0, 12) + '...' : node.label}
                  </text>
                </g>
              )
            })}
          </svg>

          {/* Info Panel */}
          {selectedNode && (
            <div className="absolute bottom-4 left-4 bg-white rounded-lg border shadow-lg p-4 max-w-xs">
              <div className="space-y-2">
                <div className="flex items-center gap-2">
                  <div
                    className="w-3 h-3 rounded-full"
                    style={{ backgroundColor: typeColors[selectedNode.type] }}
                  />
                  <div>
                    <p className="font-medium text-sm">{selectedNode.label}</p>
                    <p className="text-xs text-muted-foreground">{selectedNode.type}</p>
                  </div>
                </div>

                <div className="grid grid-cols-2 gap-2 text-xs">
                  <div>
                    <p className="text-muted-foreground">Confidence</p>
                    <p className="font-semibold">{Math.round(selectedNode.confidence * 100)}%</p>
                  </div>
                  <div>
                    <p className="text-muted-foreground">Evidence</p>
                    <p className="font-semibold">{selectedNode.evidence_count}</p>
                  </div>
                </div>

                <div>
                  <p className="text-xs text-muted-foreground mb-1">Findings</p>
                  <div className="flex flex-wrap gap-1">
                    {selectedNode.finding_ids.slice(0, 3).map((id) => (
                      <Badge key={id} variant="secondary" className="text-xs">
                        {id.substring(0, 8)}...
                      </Badge>
                    ))}
                    {selectedNode.finding_ids.length > 3 && (
                      <Badge variant="secondary" className="text-xs">
                        +{selectedNode.finding_ids.length - 3}
                      </Badge>
                    )}
                  </div>
                </div>
              </div>
            </div>
          )}
        </CardContent>
      </Card>
    </div>
  )
}
