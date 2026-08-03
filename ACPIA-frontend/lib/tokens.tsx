import type { AgentState, EntityType, RiskLevel, TimelineEventType } from '@/types'
import {
  AlertTriangle,
  Ban,
  Check,
  CircleDashed,
  Clock,
  Loader2,
  MinusCircle,
  RotateCw,
  Skull,
  User,
  Phone,
  Mail,
  AtSign,
  Smartphone,
  AppWindow,
  File,
  Link2,
  MapPin,
  KeyRound,
  Building2,
  Globe,
  CalendarClock,
  CreditCard,
  Radio,
  type LucideIcon,
} from 'lucide-react'

// ---- Confidence (Section 10 item 4 semantics) ----------------------------

export type ConfidenceTier = 'high' | 'medium' | 'low'

export function confidenceTier(v: number): ConfidenceTier {
  if (v >= 0.8) return 'high'
  if (v >= 0.5) return 'medium'
  return 'low'
}

export const CONFIDENCE_META: Record<ConfidenceTier, { label: string; dot: string; text: string; ring: string; bg: string }> = {
  high: { label: 'High', dot: 'bg-confidence-high', text: 'text-confidence-high', ring: 'border-confidence-high/40', bg: 'bg-confidence-high/12' },
  medium: { label: 'Medium', dot: 'bg-confidence-medium', text: 'text-confidence-medium', ring: 'border-confidence-medium/40', bg: 'bg-confidence-medium/12' },
  low: { label: 'Low', dot: 'bg-confidence-low', text: 'text-confidence-low', ring: 'border-confidence-low/40', bg: 'bg-confidence-low/12' },
}

// ---- Risk ramp ------------------------------------------------------------

export const RISK_META: Record<RiskLevel, { label: string; text: string; bg: string; border: string; dot: string }> = {
  none: { label: 'None', text: 'text-risk-none', bg: 'bg-risk-none/15', border: 'border-risk-none/30', dot: 'bg-risk-none' },
  low: { label: 'Low', text: 'text-risk-low', bg: 'bg-risk-low/15', border: 'border-risk-low/30', dot: 'bg-risk-low' },
  medium: { label: 'Medium', text: 'text-risk-medium', bg: 'bg-risk-medium/15', border: 'border-risk-medium/30', dot: 'bg-risk-medium' },
  high: { label: 'High', text: 'text-risk-high', bg: 'bg-risk-high/15', border: 'border-risk-high/30', dot: 'bg-risk-high' },
  critical: { label: 'Critical', text: 'text-risk-critical', bg: 'bg-risk-critical/15', border: 'border-risk-critical/40', dot: 'bg-risk-critical' },
  emergency: { label: 'Emergency', text: 'text-risk-emergency', bg: 'bg-risk-emergency/20', border: 'border-risk-emergency/60', dot: 'bg-risk-emergency' },
}

// ---- Agent state (9 states, distinct from confidence/risk) ---------------

export const AGENT_STATE_META: Record<
  AgentState,
  { label: string; text: string; bg: string; border: string; icon: LucideIcon | null; pulse?: boolean; dashed?: boolean; strike?: boolean }
> = {
  idle: { label: 'Idle', text: 'text-state-idle', bg: 'bg-state-idle/10', border: 'border-state-idle/25', icon: null },
  queued: { label: 'Queued', text: 'text-state-queued', bg: 'bg-state-queued/10', border: 'border-state-queued/25', icon: Clock },
  running: { label: 'Running', text: 'text-state-running', bg: 'bg-state-running/15', border: 'border-state-running/40', icon: Loader2, pulse: true },
  completed: { label: 'Completed', text: 'text-state-completed', bg: 'bg-state-completed/15', border: 'border-state-completed/35', icon: Check },
  failed: { label: 'Failed', text: 'text-state-failed', bg: 'bg-state-failed/15', border: 'border-state-failed/40', icon: AlertTriangle },
  retrying: { label: 'Retrying', text: 'text-state-retrying', bg: 'bg-state-retrying/15', border: 'border-state-retrying/40', icon: RotateCw },
  dead: { label: 'Dead', text: 'text-state-dead', bg: 'bg-state-dead/20', border: 'border-state-dead/50', icon: Skull },
  skipped: { label: 'Skipped', text: 'text-state-skipped', bg: 'bg-state-skipped/10', border: 'border-state-skipped/30', icon: MinusCircle, dashed: true },
  cancelled: { label: 'Cancelled', text: 'text-state-cancelled', bg: 'bg-state-cancelled/10', border: 'border-state-cancelled/25', icon: Ban, strike: true },
}

export const IDLE_ICON = CircleDashed

// ---- Timeline event colors -----------------------------------------------

export const EVENT_META: Record<TimelineEventType, { label: string; dot: string; text: string }> = {
  message: { label: 'Message', dot: 'bg-ev-message', text: 'text-ev-message' },
  call: { label: 'Call', dot: 'bg-ev-call', text: 'text-ev-call' },
  location: { label: 'Location', dot: 'bg-ev-location', text: 'text-ev-location' },
  photo: { label: 'Photo', dot: 'bg-ev-photo', text: 'text-ev-photo' },
  video: { label: 'Video', dot: 'bg-ev-video', text: 'text-ev-video' },
  browser: { label: 'Browser', dot: 'bg-ev-browser', text: 'text-ev-browser' },
  transaction: { label: 'Transaction', dot: 'bg-ev-transaction', text: 'text-ev-transaction' },
  audio: { label: 'Audio', dot: 'bg-ev-audio', text: 'text-ev-audio' },
  app_usage: { label: 'App usage', dot: 'bg-ev-app_usage', text: 'text-ev-app_usage' },
  system: { label: 'System', dot: 'bg-ev-system', text: 'text-ev-system' },
  network: { label: 'Network', dot: 'bg-ev-network', text: 'text-ev-network' },
}

export const ENTITY_META: Record<EntityType, { text: string; dot: string; icon: LucideIcon | null }> = {
  Person: { text: 'text-risk-critical', dot: 'bg-risk-critical', icon: User },
  Phone: { text: 'text-ev-call', dot: 'bg-ev-call', icon: Phone },
  Email: { text: 'text-confidence-medium', dot: 'bg-confidence-medium', icon: Mail },
  Username: { text: 'text-confidence-low', dot: 'bg-confidence-low', icon: AtSign },
  Device: { text: 'text-ev-app_usage', dot: 'bg-ev-app_usage', icon: Smartphone },
  App: { text: 'text-ev-browser', dot: 'bg-ev-browser', icon: AppWindow },
  File: { text: 'text-muted-foreground', dot: 'bg-muted-foreground', icon: File },
  URL: { text: 'text-ev-network', dot: 'bg-ev-network', icon: Link2 },
  Location: { text: 'text-ev-location', dot: 'bg-ev-location', icon: MapPin },
  Account: { text: 'text-confidence-high', dot: 'bg-confidence-high', icon: KeyRound },
  Organization: { text: 'text-ev-system', dot: 'bg-ev-system', icon: Building2 },
  IP: { text: 'text-ev-network', dot: 'bg-ev-network', icon: Globe },
  Timestamp: { text: 'text-muted-foreground', dot: 'bg-muted-foreground', icon: CalendarClock },
  Transaction: { text: 'text-ev-transaction', dot: 'bg-ev-transaction', icon: CreditCard },
  NetworkEvent: { text: 'text-ev-network', dot: 'bg-ev-network', icon: Radio },
}

// ---- Cross-reference semantics -------------------------------------------

export const CROSSREF_META: Record<
  string,
  { label: string; text: string; bg: string; critical?: boolean }
> = {
  supports: { label: 'Supports', text: 'text-confidence-high', bg: 'bg-confidence-high/10' },
  extends: { label: 'Extends', text: 'text-ev-message', bg: 'bg-ev-message/10' },
  correlates: { label: 'Correlates', text: 'text-ev-browser', bg: 'bg-ev-browser/10' },
  derives_from: { label: 'Derives from', text: 'text-muted-foreground', bg: 'bg-muted' },
  references: { label: 'References', text: 'text-muted-foreground', bg: 'bg-muted' },
  contradicts: { label: 'Contradicts', text: 'text-risk-critical', bg: 'bg-risk-critical/15', critical: true },
}
