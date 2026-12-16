/**
 * Multi-user workspace store for SkillBridge AI.
 *
 * Profiles now live in the FastAPI/SQLite backend. The browser keeps a
 * localStorage cache so the app still works offline and hydrates instantly,
 * but every create/update/delete/switch is mirrored to `/api/users` when the
 * backend is reachable. Each account owns an isolated workspace: skills,
 * evidence, diagnostic mastery, target role, readiness history, and the latest
 * resume screening never leak between users.
 */

import { API_BASE_URL } from './apiUrl.js'

export const USERS_STORAGE_KEY = 'skillbridge.users.v1'
export const ACTIVE_USER_KEY = 'skillbridge.activeUser.v1'
export const LEGACY_SESSION_KEY = 'skillbridge.auth.session.v1'

const API_TIMEOUT_MS = 8000

export const DEMO_USERS = [
  {
    id: 'demo-ravi-vlsi',
    name: 'Ravi Deshmukh',
    email: 'ravi.deshmukh@skillbridge.demo',
    initials: 'RD',
    provider: 'demo',
    demo: true,
    currentRole: 'VLSI Firmware Engineer',
    headline: 'VLSI / Firmware Engineer -> AI / ML Systems Engineer',
    targetRole: 'ai_ml_engineer',
    personaId: 'ravi_vlsi_ai',
    activePersonaId: 'ravi_vlsi_ai',
    yearsExperience: 4,
    careerDomain: 'Hardware -> Software',
  },
  {
    id: 'demo-aisha-civil',
    name: 'Aisha Khan',
    email: 'aisha.khan@skillbridge.demo',
    initials: 'AK',
    provider: 'demo',
    demo: true,
    currentRole: 'Civil Site Engineer',
    headline: 'Civil Site Engineer -> BIM / Construction Tech Developer',
    targetRole: 'bim_construction_tech',
    personaId: 'aisha_civil_bim',
    activePersonaId: 'aisha_civil_bim',
    yearsExperience: 3,
    careerDomain: 'Civil & Construction',
  },
  {
    id: 'demo-diego-mech',
    name: 'Diego Ortega',
    email: 'diego.ortega@skillbridge.demo',
    initials: 'DO',
    provider: 'demo',
    demo: true,
    currentRole: 'Mechanical Design Engineer',
    headline: 'Mechanical Design Engineer -> Simulation / DevOps Engineer',
    targetRole: 'simulation_devops',
    personaId: 'diego_mech_automation',
    activePersonaId: 'diego_mech_automation',
    yearsExperience: 5,
    careerDomain: 'Mechanical & Industrial',
  },
  {
    id: 'demo-arjun-cs',
    name: 'Arjun Mehta',
    email: 'arjun.mehta@skillbridge.demo',
    initials: 'AM',
    provider: 'demo',
    demo: true,
    currentRole: 'CS Graduate / SWE Intern',
    headline: 'CS Graduate -> Cloud & DevOps Engineer',
    targetRole: 'cloud_backend_engineer',
    personaId: 'arjun_cloud_grad',
    activePersonaId: 'arjun_cloud_grad',
    yearsExperience: 1,
    careerDomain: 'Cloud & DevOps',
  },
]

function apiBase() {
  return API_BASE_URL.replace(/\/$/, '')
}

function normalizeEmail(email) {
  return (email || '').trim().toLowerCase()
}

export function deriveInitials(name, email) {
  const cleanName = (name || '').trim()
  if (cleanName) {
    const parts = cleanName.split(/\s+/).filter(Boolean)
    if (parts.length === 1) return parts[0].slice(0, 2).toUpperCase()
    return `${parts[0][0]}${parts[parts.length - 1][0]}`.toUpperCase()
  }
  const localPart = normalizeEmail(email).split('@')[0].replace(/[^a-z0-9]/gi, '')
  return (localPart.slice(0, 2) || 'SB').toUpperCase()
}

function splitSkills(value) {
  if (Array.isArray(value)) return value.map((item) => String(item).trim()).filter(Boolean)
  if (typeof value !== 'string') return []
  return value
    .split(/[,;\n]+/)
    .map((item) => item.trim())
    .filter(Boolean)
}

function displayHeadline(currentRole, targetRole) {
  if (currentRole && targetRole) {
    return `${currentRole} -> ${targetRole.replaceAll('_', ' ')}`
  }
  return currentRole || (targetRole || '').replaceAll('_', ' ')
}

function makeUser(input = {}) {
  const email = normalizeEmail(input.email)
  const name = (input.name || input.fullName || '').trim() || email.split('@')[0] || 'SkillBridge Member'
  const now = new Date().toISOString()
  const currentRole = input.currentRole || ''
  const targetRole = input.targetRole || 'ai_ml_engineer'
  return {
    // `id` is the canonical backend UUID once the profile exists in SQLite.
    id: input.id || `local-${email}`,
    backendId: input.backendId || (input.id && !String(input.id).startsWith('local-') ? input.id : null),
    name,
    fullName: input.fullName || name,
    email,
    phone: input.phone || '',
    education: input.education || '',
    college: input.college || '',
    initials: input.initials || deriveInitials(name, email),
    provider: input.provider || (input.demo ? 'demo' : 'local'),
    demo: Boolean(input.demo),
    currentRole,
    targetRole,
    yearsExperience:
      input.yearsExperience === null || input.yearsExperience === undefined
        ? 0
        : Number(input.yearsExperience) || 0,
    currentSkills: splitSkills(input.currentSkills),
    careerDomain: input.careerDomain || '',
    transitionDetails: input.transitionDetails || '',
    headline: input.headline || displayHeadline(currentRole, targetRole),
    createdAt: input.createdAt || now,
    loggedInAt: input.loggedInAt || now,
    updatedAt: input.updatedAt || now,
    personaId: input.personaId || null,
    activePersonaId: input.activePersonaId || input.personaId || null,
    profileLabel: input.profileLabel || '',
    rawText: input.rawText || '',
    skills: Array.isArray(input.skills) ? input.skills : [],
    diagnosticHistory: Array.isArray(input.diagnosticHistory) ? input.diagnosticHistory : [],
    readiness: typeof input.readiness === 'number' ? input.readiness : null,
    readinessHistory: Array.isArray(input.readinessHistory) ? input.readinessHistory : [],
    resumeOptimizer:
      input.resumeOptimizer && typeof input.resumeOptimizer === 'object'
        ? input.resumeOptimizer
        : null,
    lastResume: input.lastResume && typeof input.lastResume === 'object' ? input.lastResume : null,
  }
}

/** Map a `/api/users` record into the browser profile shape. */
function fromApiUser(api = {}) {
  const workspace = api.workspace && typeof api.workspace === 'object' ? api.workspace : {}
  const profile = api.profile && typeof api.profile === 'object' ? api.profile : {}
  const targetRole =
    api.target_role || api.targetRole || workspace.targetRole || profile.targetRole || 'ai_ml_engineer'
  const currentRole = api.current_role || api.currentRole || profile.currentRole || ''
  return makeUser({
    id: api.id,
    backendId: api.id,
    name: api.full_name || api.name || profile.name,
    fullName: api.full_name || api.full_name || profile.fullName,
    email: api.email,
    phone: api.phone ?? profile.phone,
    education: api.education ?? profile.education,
    college: api.college ?? profile.college,
    currentRole,
    targetRole,
    yearsExperience: api.years_experience ?? api.yearsExperience ?? profile.yearsExperience,
    currentSkills: api.current_skills || api.currentSkills || profile.currentSkills,
    careerDomain: api.career_domain || api.careerDomain || profile.careerDomain,
    transitionDetails:
      api.transition_details || api.transitionDetails || profile.transitionDetails,
    initials: api.initials || profile.initials,
    demo: api.is_demo ?? api.demo ?? profile.demo,
    createdAt: api.created_at || profile.createdAt,
    updatedAt: api.updated_at || profile.updatedAt,
    personaId: workspace.personaId ?? profile.personaId,
    activePersonaId: workspace.activePersonaId ?? profile.activePersonaId,
    profileLabel: workspace.profileLabel ?? profile.profileLabel,
    rawText: workspace.rawText ?? profile.rawText,
    skills: workspace.skills ?? profile.skills,
    diagnosticHistory: workspace.diagnosticHistory ?? profile.diagnosticHistory,
    readiness: workspace.readiness ?? profile.readiness,
    readinessHistory: workspace.readinessHistory ?? profile.readinessHistory,
    resumeOptimizer: workspace.resumeOptimizer ?? profile.resumeOptimizer,
    lastResume: workspace.lastResume ?? profile.lastResume,
  })
}

function workspaceOf(user) {
  return {
    skills: user.skills || [],
    diagnosticHistory: user.diagnosticHistory || [],
    readinessHistory: user.readinessHistory || [],
    resumeOptimizer: user.resumeOptimizer || null,
    rawText: user.rawText || '',
    profileLabel: user.profileLabel || '',
    personaId: user.personaId || null,
    activePersonaId: user.activePersonaId || null,
    readiness: typeof user.readiness === 'number' ? user.readiness : null,
    targetRole: user.targetRole || 'ai_ml_engineer',
    lastResume: user.lastResume || null,
  }
}

function profilePayload(user) {
  return {
    name: user.name,
    fullName: user.fullName || user.name,
    email: user.email,
    phone: user.phone || '',
    education: user.education || '',
    college: user.college || '',
    currentRole: user.currentRole || '',
    targetRole: user.targetRole || 'ai_ml_engineer',
    yearsExperience: Number(user.yearsExperience) || 0,
    currentSkills: user.currentSkills || [],
    careerDomain: user.careerDomain || '',
    transitionDetails: user.transitionDetails || '',
    initials: user.initials,
    demo: Boolean(user.demo),
    updatedAt: user.updatedAt,
    workspace: workspaceOf(user),
  }
}

function toApiPayload(input = {}, { includeWorkspace = false } = {}) {
  const payload = {
    full_name: (input.fullName || input.name || '').trim() || undefined,
    email: input.email ? normalizeEmail(input.email) : undefined,
    phone: input.phone ?? undefined,
    education: input.education ?? undefined,
    college: input.college ?? undefined,
    current_role: input.currentRole ?? undefined,
    target_role: input.targetRole ?? undefined,
    years_experience:
      input.yearsExperience === undefined || input.yearsExperience === null
        ? undefined
        : Number(input.yearsExperience) || 0,
    current_skills: input.currentSkills === undefined ? undefined : splitSkills(input.currentSkills),
    career_domain: input.careerDomain ?? undefined,
    transition_details: input.transitionDetails ?? undefined,
    initials: input.initials ?? undefined,
    is_demo: input.demo === undefined ? undefined : Boolean(input.demo),
  }
  if (includeWorkspace && input.workspace) payload.workspace = input.workspace
  for (const key of Object.keys(payload)) {
    if (payload[key] === undefined) delete payload[key]
  }
  return payload
}

function readUsers() {
  if (typeof window === 'undefined') return []
  try {
    const raw = window.localStorage.getItem(USERS_STORAGE_KEY)
    if (!raw) return []
    const parsed = JSON.parse(raw)
    return Array.isArray(parsed) ? parsed.map(makeUser) : []
  } catch {
    return []
  }
}

function writeUsers(users) {
  if (typeof window === 'undefined') return
  try {
    window.localStorage.setItem(USERS_STORAGE_KEY, JSON.stringify(users))
  } catch {
    /* localStorage can be unavailable in private mode — the in-memory session still works */
  }
}

async function fetchJson(url, options = {}, timeout = API_TIMEOUT_MS) {
  const controller = new AbortController()
  const timer = setTimeout(() => controller.abort(), timeout)
  try {
    return await fetch(url, { ...options, signal: controller.signal })
  } finally {
    clearTimeout(timer)
  }
}

async function readError(response) {
  try {
    const data = await response.json()
    if (typeof data?.detail === 'string') return data.detail
    if (Array.isArray(data?.detail)) {
      return data.detail.map((item) => item.msg || JSON.stringify(item)).join('; ')
    }
  } catch {
    /* ignore */
  }
  return `Request failed with status ${response.status}.`
}

function setBackendId(email, id) {
  if (!id) return
  const target = normalizeEmail(email)
  const users = readUsers()
  const index = users.findIndex((user) => user.email === target)
  if (index < 0 || users[index].id === id) return
  users[index] = makeUser({ ...users[index], id, backendId: id })
  writeUsers(users)
}

/** Fire-and-forget mirror so local edits survive a browser reset. */
function mirrorUserProfile(user) {
  if (typeof window === 'undefined' || typeof fetch !== 'function' || !user?.email) return
  fetchJson(`${apiBase()}/users/sync`, {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({ email: user.email, profile: profilePayload(user) }),
  })
    .then(async (response) => {
      if (!response.ok) return
      const data = await response.json()
      setBackendId(user.email, data?.id)
    })
    .catch(() => {})
}

function migrateLegacySession(users) {
  if (typeof window === 'undefined') return users
  try {
    const legacy = window.localStorage.getItem(LEGACY_SESSION_KEY)
    if (!legacy) return users
    const parsed = JSON.parse(legacy)
    if (!parsed?.email) return users
    if (!users.some((user) => user.email === normalizeEmail(parsed.email))) {
      users.push(makeUser({ ...parsed, provider: parsed.provider || 'local' }))
    }
  } catch {
    /* ignore malformed legacy session */
  }
  return users
}

/** Load all users, seeding the demo profiles and migrating the old single-session key. */
export function ensureSeedUsers() {
  let users = migrateLegacySession(readUsers())
  let changed = false
  for (const demo of DEMO_USERS) {
    if (!users.some((user) => user.email === demo.email)) {
      users.push(makeUser(demo))
      changed = true
    }
  }
  if (changed) writeUsers(users)
  return users
}

export function getUsers() {
  return ensureSeedUsers()
}

export function getUserByEmail(email) {
  const target = normalizeEmail(email)
  return getUsers().find((user) => user.email === target) || null
}

export function getActiveEmail() {
  if (typeof window === 'undefined') return ''
  try {
    return normalizeEmail(window.localStorage.getItem(ACTIVE_USER_KEY) || '')
  } catch {
    return ''
  }
}

export function getActiveUser() {
  const email = getActiveEmail()
  if (!email) return null
  return getUserByEmail(email)
}

export function setActiveUser(email) {
  if (typeof window === 'undefined') return
  try {
    window.localStorage.setItem(ACTIVE_USER_KEY, normalizeEmail(email))
  } catch {
    /* ignore */
  }
}

export function clearActiveUser() {
  if (typeof window === 'undefined') return
  try {
    window.localStorage.removeItem(ACTIVE_USER_KEY)
  } catch {
    /* ignore */
  }
}

/** Create the account if needed, then persist it; existing state is never discarded. */
export function upsertUser(input) {
  const users = getUsers()
  const email = normalizeEmail(input.email)
  const index = users.findIndex((user) => user.email === email)
  let next

  if (index >= 0) {
    const existing = users[index]
    next = makeUser({
      ...existing,
      ...input,
      email,
      id: existing.id,
      backendId: existing.backendId,
      provider: input.provider || existing.provider,
      demo: existing.demo,
      name: (input.name || existing.name || '').trim(),
      loggedInAt: new Date().toISOString(),
      createdAt: existing.createdAt,
      skills: existing.skills,
      diagnosticHistory: existing.diagnosticHistory,
      readinessHistory: existing.readinessHistory,
      readiness: existing.readiness,
      rawText: existing.rawText,
      personaId: existing.personaId,
      activePersonaId: existing.activePersonaId,
      profileLabel: existing.profileLabel,
      targetRole: existing.targetRole || input.targetRole,
      resumeOptimizer: existing.resumeOptimizer,
      lastResume: existing.lastResume,
      // Preserve custom-profile details unless the caller explicitly changes them.
      phone: input.phone ?? existing.phone,
      education: input.education ?? existing.education,
      college: input.college ?? existing.college,
      currentRole: input.currentRole ?? existing.currentRole,
      yearsExperience: input.yearsExperience ?? existing.yearsExperience,
      currentSkills: input.currentSkills ?? existing.currentSkills,
      careerDomain: input.careerDomain ?? existing.careerDomain,
      transitionDetails: input.transitionDetails ?? existing.transitionDetails,
    })
    users[index] = next
  } else {
    next = makeUser({ ...input, email, loggedInAt: new Date().toISOString() })
    users.push(next)
  }

  writeUsers(users)
  mirrorUserProfile(next)
  return next
}

/** Persist per-user analysis state and optionally append a readiness-history point. */
export function updateUserState(email, patch = {}, readinessEntry = null) {
  const users = getUsers()
  const target = normalizeEmail(email)
  const index = users.findIndex((user) => user.email === target)
  if (index < 0) return null

  const current = users[index]
  let readinessHistory = Array.isArray(current.readinessHistory) ? current.readinessHistory : []

  if (readinessEntry && Number.isFinite(Number(readinessEntry.readiness))) {
    const point = {
      readiness: Number(readinessEntry.readiness),
      roleId: readinessEntry.roleId || patch.targetRole || current.targetRole,
      roleTitle: readinessEntry.roleTitle || '',
      at: readinessEntry.at || new Date().toISOString(),
    }
    const last = readinessHistory[readinessHistory.length - 1]
    if (!last || last.readiness !== point.readiness || last.roleId !== point.roleId) {
      readinessHistory = [...readinessHistory, point].slice(-40)
    }
  }

  const next = makeUser({
    ...current,
    ...patch,
    email: target,
    readinessHistory,
    updatedAt: new Date().toISOString(),
  })
  users[index] = next
  writeUsers(users)
  mirrorUserProfile(next)
  return next
}

/** Switch the active workspace without deleting any other user's data. */
export function switchUser(email) {
  const user = getUserByEmail(email)
  if (!user) return null
  setActiveUser(user.email)
  const users = getUsers()
  const index = users.findIndex((entry) => entry.email === user.email)
  if (index >= 0) {
    users[index] = { ...users[index], loggedInAt: new Date().toISOString() }
    writeUsers(users)
  }
  if (user.id && !String(user.id).startsWith('local-')) {
    fetchJson(`${apiBase()}/users/${encodeURIComponent(user.id)}/switch`, { method: 'POST' }).catch(
      () => {},
    )
  }
  return users[index] || user
}

// ---------------------------------------------------------------------------
// Async backend hydration + profile CRUD
// ---------------------------------------------------------------------------

async function apiCreateUser(user) {
  const payload = toApiPayload(user, { includeWorkspace: true })
  payload.workspace = workspaceOf(user)
  try {
    const response = await fetchJson(`${apiBase()}/users`, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify(payload),
    })
    if (response.status === 409) {
      const list = await fetchJson(`${apiBase()}/users`)
      if (list.ok) {
        const data = await list.json()
        const match = (data.users || []).find(
          (entry) => normalizeEmail(entry.email) === normalizeEmail(user.email),
        )
        if (match) return match
      }
      return null
    }
    if (!response.ok) return null
    return await response.json()
  } catch {
    return null
  }
}

function hasWorkspace(user) {
  return Boolean(
    (user.skills && user.skills.length) ||
      (user.diagnosticHistory && user.diagnosticHistory.length) ||
      (user.readinessHistory && user.readinessHistory.length) ||
      user.resumeOptimizer ||
      user.rawText,
  )
}

/**
 * Hydrate the localStorage cache from the backend, creating any missing local
 * profiles (including demos) server-side. Falls back to the local cache when
 * the backend is unreachable.
 */
export async function hydrateUsers() {
  const local = ensureSeedUsers()
  if (typeof fetch !== 'function') return local

  let apiUsers = null
  try {
    const response = await fetchJson(`${apiBase()}/users`, {}, 6000)
    if (response.ok) {
      const data = await response.json()
      apiUsers = Array.isArray(data.users) ? data.users : []
    }
  } catch {
    apiUsers = null
  }
  if (apiUsers === null) return local

  const byEmail = new Map(apiUsers.map((entry) => [normalizeEmail(entry.email), entry]))
  for (const user of local) {
    if (!byEmail.has(user.email)) {
      const created = await apiCreateUser(user)
      if (created) {
        apiUsers.push(created)
        byEmail.set(user.email, created)
      }
    }
  }

  const merged = []
  const seen = new Set()

  for (const user of local) {
    const api = byEmail.get(user.email)
    if (!api) {
      merged.push(user)
      seen.add(user.email)
      continue
    }
    const fromApi = fromApiUser(api)
    const localTime = Date.parse(user.updatedAt || 0) || 0
    const apiTime = Date.parse(api.updated_at || 0) || 0
    let chosen
    if (localTime > apiTime + 1000 && hasWorkspace(user)) {
      // Local workspace is newer (e.g. an offline edit): keep it and resync.
      chosen = makeUser({ ...fromApi, ...user, id: fromApi.id, backendId: fromApi.id })
      mirrorUserProfile(chosen)
    } else {
      chosen = makeUser({ ...user, ...fromApi, id: fromApi.id, backendId: fromApi.id })
      // Keep local workspace if the server row has no analysis yet.
      if (!hasWorkspace(fromApi) && hasWorkspace(user)) {
        chosen = makeUser({
          ...chosen,
          skills: user.skills,
          diagnosticHistory: user.diagnosticHistory,
          readinessHistory: user.readinessHistory,
          readiness: user.readiness,
          resumeOptimizer: user.resumeOptimizer,
          rawText: user.rawText,
          profileLabel: user.profileLabel,
          personaId: user.personaId,
          activePersonaId: user.activePersonaId,
          lastResume: user.lastResume,
        })
        mirrorUserProfile(chosen)
      }
    }
    merged.push(chosen)
    seen.add(user.email)
  }

  for (const api of apiUsers) {
    const email = normalizeEmail(api.email)
    if (seen.has(email)) continue
    merged.push(fromApiUser(api))
    seen.add(email)
  }

  writeUsers(merged)
  return merged
}

/** Create a brand-new custom profile (persisted to SQLite first). */
export async function createUserProfile(input) {
  const payload = toApiPayload(input, { includeWorkspace: true })
  payload.workspace = input.workspace || {}
  const response = await fetchJson(`${apiBase()}/users`, {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify(payload),
  })
  if (!response.ok) {
    throw new Error(await readError(response))
  }
  const data = await response.json()
  const user = fromApiUser(data)
  if (!user.email) throw new Error('The backend returned an invalid profile.')

  const users = getUsers().filter((entry) => entry.email !== user.email)
  users.push(user)
  writeUsers(users)
  setActiveUser(user.email)
  return user
}

/** Update personal information and/or the isolated workspace. */
export async function updateUserProfile(userOrId, patch = {}) {
  const existing =
    typeof userOrId === 'string'
      ? getUsers().find(
          (entry) =>
            entry.id === userOrId || entry.email === normalizeEmail(userOrId),
        )
      : userOrId
  const id = existing?.id || (typeof userOrId === 'string' ? userOrId : '')
  const payload = toApiPayload(patch, { includeWorkspace: Boolean(patch.workspace) })
  if (patch.workspace) payload.workspace = patch.workspace

  let response
  if (id && !String(id).startsWith('local-')) {
    response = await fetchJson(`${apiBase()}/users/${encodeURIComponent(id)}`, {
      method: 'PUT',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify(payload),
    })
  } else if (existing) {
    // Not yet in the database — upsert through the mirror endpoint.
    const profile = { ...profilePayload({ ...existing, ...patch }), ...patch }
    response = await fetchJson(`${apiBase()}/users/sync`, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ email: existing.email, profile }),
    })
  }

  if (!response || !response.ok) {
    throw new Error(response ? await readError(response) : 'Backend is unreachable.')
  }
  const data = await response.json()
  const mapped = data?.user ? fromApiUser(data.user) : fromApiUser(data)
  const oldEmail = normalizeEmail(existing?.email || (typeof userOrId === 'string' ? userOrId : ''))
  const targetEmail = normalizeEmail(mapped.email || oldEmail)
  const lookupId = existing?.id || existing?.backendId || (typeof userOrId === 'string' ? userOrId : '')
  const users = getUsers()
  const index = users.findIndex(
    (entry) =>
      entry.email === targetEmail ||
      (oldEmail && entry.email === oldEmail) ||
      (lookupId && (entry.id === lookupId || entry.backendId === lookupId)),
  )
  const mergedLocal = makeUser({
    ...(existing || {}),
    ...mapped,
    id: mapped.id || existing?.id,
    backendId: mapped.id || existing?.backendId,
  })
  mergedLocal.email = targetEmail
  // Never let an empty server workspace erase local analysis that is still mirroring.
  if (existing && !hasWorkspace(mapped) && hasWorkspace(existing)) {
    Object.assign(mergedLocal, {
      skills: existing.skills,
      diagnosticHistory: existing.diagnosticHistory,
      readinessHistory: existing.readinessHistory,
      readiness: existing.readiness,
      resumeOptimizer: existing.resumeOptimizer,
      rawText: existing.rawText,
      profileLabel: existing.profileLabel,
      personaId: existing.personaId,
      activePersonaId: existing.activePersonaId,
      lastResume: existing.lastResume,
    })
    mirrorUserProfile(mergedLocal)
  }
  let nextUsers
  if (index >= 0) {
    nextUsers = users.map((entry, idx) => (idx === index ? mergedLocal : entry))
  } else {
    nextUsers = [...users, mergedLocal]
  }
  // Collapse any stale duplicates left behind by an email change.
  nextUsers = nextUsers.filter(
    (entry, idx) =>
      (index >= 0 && idx === index) ||
      (entry.email !== targetEmail && (!oldEmail || entry.email !== oldEmail)),
  )
  writeUsers(nextUsers)
  return mergedLocal
}

/** Delete a profile and all of its server-side records. Demo profiles are protected. */
export async function deleteUserProfile(userOrId) {
  const user =
    typeof userOrId === 'string'
      ? getUsers().find(
          (entry) => entry.id === userOrId || entry.email === normalizeEmail(userOrId),
        )
      : userOrId
  if (user?.demo) {
    throw new Error('Demo profiles are preserved as showcase accounts and cannot be deleted.')
  }
  const key = user?.id || (typeof userOrId === 'string' ? userOrId : '')
  if (!key) throw new Error('A valid profile is required for deletion.')

  const response = await fetchJson(`${apiBase()}/users/${encodeURIComponent(key)}`, {
    method: 'DELETE',
  })
  if (!response.ok && response.status !== 404) {
    throw new Error(await readError(response))
  }
  const users = getUsers().filter(
    (entry) =>
      entry.id !== key &&
      entry.email !== (user?.email || normalizeEmail(key)),
  )
  writeUsers(users)
  if (getActiveEmail() === (user?.email || normalizeEmail(key))) clearActiveUser()
  return true
}

/** Explicitly push a workspace snapshot to the backend. */
export async function syncWorkspace(user) {
  if (!user?.id || String(user.id).startsWith('local-')) return false
  try {
    const response = await fetchJson(`${apiBase()}/users/${encodeURIComponent(user.id)}/workspace`, {
      method: 'PUT',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ workspace: workspaceOf(user) }),
    })
    return response.ok
  } catch {
    return false
  }
}
