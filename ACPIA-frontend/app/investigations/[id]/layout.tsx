import type { ReactNode } from 'react'
import { InvestigationProvider } from '@/components/investigation-provider'
import { Sidebar } from '@/components/shell/sidebar'
import { InvestigationHeader } from '@/components/shell/header'

export default async function InvestigationLayout({
  children,
  params,
}: {
  children: ReactNode
  params: Promise<{ id: string }>
}) {
  const { id } = await params

  return (
    <InvestigationProvider id={id}>
      <div className="flex min-h-screen bg-background text-foreground">
        <Sidebar />
        <div className="flex min-w-0 flex-1 flex-col">
          <InvestigationHeader />
          <main className="flex-1 p-4 md:p-6">{children}</main>
        </div>
      </div>
    </InvestigationProvider>
  )
}
