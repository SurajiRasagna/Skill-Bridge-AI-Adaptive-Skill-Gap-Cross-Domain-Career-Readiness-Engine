/**
 * Authentication + multi-user workspace session helpers.
 *
 * The FastAPI backend does not require auth, so the default experience is a
 * local-first account stored in the multi-user localStorage workspace. If an
 * external auth service is added later, set VITE_AUTH_ENDPOINT and the form
 * transparently tries that endpoint before falling back to local mode.
 */

import {
  clearActiveUser,
  getActiveUser,
  getUsers,
  setActiveUser,
  switchUser,
  upsertUser,
} from './userStore'

export const SESSION_STORAGE_KEY = 'skillbridge.auth.session.v1'
export const EMAIL_PATTERN = /^[^\s@]+@[^\s@]+\.[^\s@]{2,}$/
export const MIN_PASSWORD_LENGTH = 8

export function deriveInitials(name, email) {
  return (
    (name || '')
      .trim()
      .split(/\s+/)
      .filter(Boolean)
      .map((part) => part[0])
      .slice(0, 2)
      .join('')
      .toUpperCase() ||
    (email || '').split('@')[0].slice(0, 2).toUpperCase() ||
    'SB'
  )
}

export function deriveNameFromEmail(email) {
  const localPart = (email || '').split('@')[0] || 'SkillBridge Member'
  return localPart
    .replace(/[._-]+/g, ' ')
    .replace(/\b\w/g, (char) => char.toUpperCase())
    .trim()
}

export function isValidEmail(email) {
  return EMAIL_PATTERN.test((email || '').trim())
}

export function isValidPassword(password) {
  return (password || '').length >= MIN_PASSWORD_LENGTH
}

/** Active workspace (the previously stored single-session key is migrated by userStore). */
export function getSession() {
  return getActiveUser()
}

export function saveSession(session) {
  if (!session?.email) return
  upsertUser(session)
  setActiveUser(session.email)
}

export function clearSession() {
  clearActiveUser()
}

/** All saved workspaces, demos first, for the auth quick-continue list. */
export function getSavedUsers() {
  return [...getUsers()].sort((a, b) => Number(b.demo) - Number(a.demo))
}

/** Switch directly between already-authenticated local workspaces. */
export function continueAs(email) {
  return switchUser(email)
}

async function tryBackendAuth(mode, payload) {
  const endpoint = import.meta.env?.VITE_AUTH_ENDPOINT
  if (!endpoint) return null

  const controller = new AbortController()
  const timeout = setTimeout(() => controller.abort(), 4000)
  try {
    const response = await fetch(`${endpoint.replace(/\/$/, '')}/${mode}`, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify(payload),
      signal: controller.signal,
    })
    if (!response.ok) return null
    const data = await response.json()
    return data?.user || data?.session || null
  } catch {
    return null
  } finally {
    clearTimeout(timeout)
  }
}

/**
 * Authenticate locally (or via an optional backend) and persist the profile.
 * Passwords are never stored; only the display profile and workspace are saved.
 * Signing in with an existing email restores that user's full saved state.
 */
export async function authenticate({ mode, name, email, password }) {
  const normalizedEmail = (email || '').trim().toLowerCase()
  const backendUser = await tryBackendAuth(mode, {
    name: (name || '').trim(),
    email: normalizedEmail,
    password,
  })

  const user = upsertUser({
    id: backendUser?.id,
    name: backendUser?.name || (name || '').trim(),
    email: normalizedEmail,
    initials: backendUser?.initials,
    provider: backendUser ? 'backend' : 'local',
  })

  setActiveUser(user.email)
  return user
}
