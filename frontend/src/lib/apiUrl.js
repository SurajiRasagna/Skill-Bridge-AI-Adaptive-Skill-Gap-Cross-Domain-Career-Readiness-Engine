/**
 * Normalize the backend API base URL.
 *
 * Local development uses "/api" (Vite proxies it to the local backend).
 * Production sets VITE_API_URL to the public Render backend URL, with or
 * without a trailing "/api".
 */
export function normalizeApiBaseUrl(value) {
  const raw = typeof value === 'string' ? value.trim().replace(/\/+$/, '') : ''
  if (!raw) return '/api'
  return /\/api$/i.test(raw) ? raw : `${raw}/api`
}

export const API_BASE_URL = normalizeApiBaseUrl(import.meta.env?.VITE_API_URL)
