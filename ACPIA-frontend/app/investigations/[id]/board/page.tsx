'use client'

import { useInvestigation } from '@/components/investigation-provider'
import { BoardContainer } from '@/components/board/board-container'
import { BoardSidebar } from '@/components/board/board-sidebar'

export default function BoardPage() {
  const { id } = useInvestigation()

  return (
    <div className="flex gap-4 h-full">
      <div className="flex-1">
        <BoardContainer investigationId={id} />
      </div>
      <div className="w-80 border-l">
        <BoardSidebar investigationId={id} />
      </div>
    </div>
  )
}
