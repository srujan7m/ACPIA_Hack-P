/**
 * Runtime config — Section 9 base config, ported to Next.js `NEXT_PUBLIC_*`
 * env vars. When a real backend URL is provided the client talks to it; with
 * no backend configured the app runs against the in-process mock that mirrors
 * the exact REST + WebSocket contract, so swapping to production is env-only.
 */
export const API_CONFIG = {
  baseUrl: process.env.NEXT_PUBLIC_API_URL ?? '',
  wsUrl: process.env.NEXT_PUBLIC_WS_URL ?? '',
  apiKey: process.env.NEXT_PUBLIC_API_KEY ?? '', // X-API-Key header
} as const

/** Mock mode is on whenever no real API base URL is configured. */
export const IS_MOCK = API_CONFIG.baseUrl.trim() === ''
