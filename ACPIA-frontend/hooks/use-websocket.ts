'use client'

import { useCallback, useEffect, useRef, useState } from 'react'
import { API_CONFIG, IS_MOCK } from '@/lib/config'
import { runtime } from '@/lib/runtime'
import type { WSMessage } from '@/types'

export type ConnectionStatus = 'connecting' | 'connected' | 'polling' | 'disconnected'

export interface RealtimeState {
  status: ConnectionStatus
  lastMessage: WSMessage | null
  messages: WSMessage[]
}

export function useWebSocket(
  investigationId: string,
  onMessage?: (msg: WSMessage) => void,
): RealtimeState & { reconnect: () => void; simulateDrop: () => void } {
  const [status, setStatus] = useState<ConnectionStatus>('connecting')
  const [lastMessage, setLastMessage] = useState<WSMessage | null>(null)
  const [messages, setMessages] = useState<WSMessage[]>([])
  const cbRef = useRef(onMessage)
  const socketRef = useRef<WebSocket | null>(null)
  const backoffRef = useRef(0)
  const pollRef = useRef<number | null>(null)
  const activeRef = useRef(true)

  cbRef.current = onMessage

  const emit = useCallback((msg: WSMessage) => {
    setLastMessage(msg)
    setMessages((items) => [...items.slice(-199), msg])
    cbRef.current?.(msg)
  }, [])

  const stopPolling = useCallback(() => {
    if (pollRef.current) {
      window.clearInterval(pollRef.current)
      pollRef.current = null
    }
  }, [])

  const startPolling = useCallback(() => {
    stopPolling()
    setStatus('polling')
    pollRef.current = window.setInterval(async () => {
      try {
        const response = await fetch(`${API_CONFIG.baseUrl}/api/pipeline/${investigationId}/progress`, {
          headers: API_CONFIG.apiKey ? { 'X-API-Key': API_CONFIG.apiKey } : undefined,
          cache: 'no-store',
        })
        if (!response.ok) return
        const progress = await response.json()
        emit({
          type: 'pipeline.progress',
          step: Number(progress.step ?? 0),
          step_name: progress.step_name ?? progress.status ?? 'polling',
          progress: Math.round((Number(progress.step ?? 0) / Math.max(Number(progress.total_steps ?? 7), 1)) * 100),
        })
      } catch {
        // Keep polling until socket reconnect succeeds or component unmounts.
      }
    }, 2000)
  }, [emit, investigationId, stopPolling])

  const connect = useCallback(() => {
    setStatus('connecting')

    if (!IS_MOCK) {
      stopPolling()
      socketRef.current?.close()
      const base = API_CONFIG.wsUrl || API_CONFIG.baseUrl.replace(/^http/, 'ws')
      const socket = new WebSocket(`${base}/ws/${investigationId}`)
      socketRef.current = socket

      socket.onopen = () => {
        backoffRef.current = 0
        setStatus('connected')
        stopPolling()
        socket.send(JSON.stringify({ type: 'request.status' }))
      }

      socket.onmessage = (event) => {
        try {
          emit(JSON.parse(event.data) as WSMessage)
        } catch {
          // Ignore malformed messages without breaking the connection.
        }
      }

      socket.onclose = () => {
        socketRef.current = null
        if (!activeRef.current) return
        startPolling()
        const waitMs = Math.min(1000 * 2 ** backoffRef.current, 10000)
        backoffRef.current += 1
        window.setTimeout(() => connect(), waitMs)
      }

      socket.onerror = () => {
        socket.close()
      }

      return () => {
        socket.close()
      }
    }

    const handle = (msg: WSMessage) => emit(msg)
    const unsub = runtime.subscribe(investigationId, handle)
    const timer = window.setTimeout(() => setStatus('connected'), 250)
    return () => {
      window.clearTimeout(timer)
      unsub()
    }
  }, [emit, investigationId, startPolling, stopPolling])

  useEffect(() => {
    activeRef.current = true
    const cleanup = connect()
    return () => {
      activeRef.current = false
      stopPolling()
      socketRef.current?.close()
      cleanup?.()
    }
  }, [connect, stopPolling])

  const reconnect = useCallback(() => {
    socketRef.current?.close()
    connect()
  }, [connect])

  const simulateDrop = useCallback(() => {
    if (IS_MOCK) {
      setStatus('polling')
      const interval = window.setInterval(() => {
        setLastMessage({ type: 'pipeline.progress', step: 0, step_name: 'polling', progress: 0 })
      }, 2000)
      window.setTimeout(() => {
        window.clearInterval(interval)
        setStatus('connected')
      }, 6000)
      return
    }
    socketRef.current?.close()
  }, [])

  return { status, lastMessage, messages, reconnect, simulateDrop }
}
