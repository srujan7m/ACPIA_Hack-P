'use client'

import { useState } from 'react'
import { Button } from '@/components/ui/button'
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from '@/components/ui/card'
import { Input } from '@/components/ui/input'
import { Textarea } from '@/components/ui/textarea'
import { Badge } from '@/components/ui/badge'
import type { ExternalRequest } from '@/types'

interface RequestFormProps {
  onSubmit: (request: Omit<ExternalRequest, 'id' | 'created_at'>) => void | Promise<void>
}

const COMMON_PROVIDERS = [
  { name: 'Instagram', type: 'platform' },
  { name: 'WhatsApp', type: 'platform' },
  { name: 'Telegram', type: 'platform' },
  { name: 'Airtel', type: 'telecom' },
  { name: 'Jio', type: 'telecom' },
  { name: 'ICICI Bank', type: 'bank' },
  { name: 'PayTM', type: 'bank' },
] as const

const DATA_TYPE_OPTIONS = [
  'Account metadata',
  'Message history',
  'Call logs',
  'Location data',
  'Contact list',
  'Media files',
  'Transaction history',
  'Subscriber info',
  'CDR records',
  'KYC data',
]

export function RequestForm({ onSubmit }: RequestFormProps) {
  const [provider, setProvider] = useState('')
  const [providerType, setProviderType] = useState<'platform' | 'telecom' | 'bank' | 'other'>(
    'platform',
  )
  const [selectedDataTypes, setSelectedDataTypes] = useState<Set<string>>(new Set())
  const [legalBasis, setLegalBasis] = useState('Section 91 CrPC')
  const [isSubmitting, setIsSubmitting] = useState(false)

  const handleToggleDataType = (type: string) => {
    const newSelected = new Set(selectedDataTypes)
    if (newSelected.has(type)) {
      newSelected.delete(type)
    } else {
      newSelected.add(type)
    }
    setSelectedDataTypes(newSelected)
  }

  const handleSubmit = async () => {
    if (!provider.trim() || selectedDataTypes.size === 0) return

    setIsSubmitting(true)
    await new Promise((resolve) => setTimeout(resolve, 1000))

    await onSubmit({
      provider,
      provider_type: providerType,
      data_types: Array.from(selectedDataTypes),
      legal_basis: legalBasis,
      status: 'DRAFT',
      drafted_by: 'Insp. R. Mehra',
    })

    setProvider('')
    setProviderType('platform')
    setSelectedDataTypes(new Set())
    setLegalBasis('Section 91 CrPC')
    setIsSubmitting(false)
  }

  const handleSelectProvider = (name: string, type: string) => {
    setProvider(name)
    setProviderType(type as any)
  }

  return (
    <div className="space-y-4 max-w-2xl">
      <Card>
        <CardHeader>
          <CardTitle>Create New External Request</CardTitle>
          <CardDescription>
            Draft a data request to an external provider (platform, telecom, or bank)
          </CardDescription>
        </CardHeader>
        <CardContent className="space-y-6">
          {/* Quick Select */}
          <div>
            <label className="text-sm font-medium">Quick Select Common Providers</label>
            <div className="grid grid-cols-2 gap-2 mt-2">
              {COMMON_PROVIDERS.map((p) => (
                <Button
                  key={p.name}
                  onClick={() => handleSelectProvider(p.name, p.type)}
                  variant={provider === p.name ? 'default' : 'outline'}
                  size="sm"
                  className="text-xs"
                >
                  {p.name}
                </Button>
              ))}
            </div>
          </div>

          {/* Provider Name */}
          <div>
            <label className="text-sm font-medium">Provider Name</label>
            <Input
              value={provider}
              onChange={(e) => setProvider(e.target.value)}
              placeholder="Enter provider name..."
              className="mt-1"
            />
          </div>

          {/* Provider Type */}
          <div>
            <label className="text-sm font-medium">Provider Type</label>
            <div className="flex gap-2 mt-2">
              {(['platform', 'telecom', 'bank', 'other'] as const).map((type) => (
                <Button
                  key={type}
                  onClick={() => setProviderType(type)}
                  variant={providerType === type ? 'default' : 'outline'}
                  size="sm"
                  className="capitalize text-xs"
                >
                  {type}
                </Button>
              ))}
            </div>
          </div>

          {/* Data Types */}
          <div>
            <label className="text-sm font-medium mb-2 block">Requested Data Types</label>
            <div className="grid grid-cols-2 gap-2">
              {DATA_TYPE_OPTIONS.map((type) => (
                <div key={type} className="flex items-center gap-2">
                  <input
                    type="checkbox"
                    id={type}
                    checked={selectedDataTypes.has(type)}
                    onChange={() => handleToggleDataType(type)}
                    className="w-4 h-4"
                  />
                  <label htmlFor={type} className="text-sm cursor-pointer">
                    {type}
                  </label>
                </div>
              ))}
            </div>

            {selectedDataTypes.size > 0 && (
              <div className="flex flex-wrap gap-1 mt-3">
                {Array.from(selectedDataTypes).map((type) => (
                  <Badge key={type} variant="secondary" className="text-xs">
                    {type}
                    <button
                      onClick={() => handleToggleDataType(type)}
                      className="ml-1 hover:font-bold"
                    >
                      ×
                    </button>
                  </Badge>
                ))}
              </div>
            )}
          </div>

          {/* Legal Basis */}
          <div>
            <label className="text-sm font-medium">Legal Basis</label>
            <select
              value={legalBasis}
              onChange={(e) => setLegalBasis(e.target.value)}
              className="w-full mt-1 px-3 py-2 border rounded-md text-sm"
            >
              <option>Section 91 CrPC</option>
              <option>Section 92 CrPC</option>
              <option>GDPR Article 6</option>
              <option>Data Protection Act 2018</option>
              <option>Court Order</option>
              <option>Other</option>
            </select>
          </div>

          {/* Submit */}
          <div className="flex gap-2">
            <Button
              onClick={handleSubmit}
              disabled={!provider.trim() || selectedDataTypes.size === 0 || isSubmitting}
              className="w-full"
            >
              {isSubmitting ? 'Creating...' : 'Create Draft Request'}
            </Button>
          </div>
        </CardContent>
      </Card>

      <Card className="bg-blue-50 border-blue-200">
        <CardContent className="pt-6">
          <p className="text-sm text-blue-900">
            <strong>Note:</strong> Draft requests must be approved by an Assistant Commissioner
            before being sent to external providers. All requests follow Section 91 CrPC legal
            procedures.
          </p>
        </CardContent>
      </Card>
    </div>
  )
}
