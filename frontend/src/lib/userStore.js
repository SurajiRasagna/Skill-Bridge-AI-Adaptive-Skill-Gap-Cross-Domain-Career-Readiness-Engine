/**
 * Multi-user workspace store for SkillBridge AI.
 *
 * Every account keeps its own extracted skills, evidence, diagnostic mastery,
 * target role, and readiness history in localStorage. The browser is the source
 * of truth; profiles are also mirrored best-effort to the FastAPI backend at
 * /api/users/sync so they can survive a browser reset.
 */

export const USERS_STORAGE_KEY = 'skillbridge.users.v1'
export const ACTIVE_USER_KEY = 'skillbridge.activeUser.v1'
export const LEGACY_SESSION_KEY = 'skillbridge.auth.session.v1'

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
  },
]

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

function makeUser(input = {}) {
  const email = normalizeEmail(input.email)
  const name = (input.name || '').trim() || email.split('@')[0] || 'SkillBridge Member'
  const now = new Date().toISOString()
  return {
    id: input.id || `local-${email}`,
    name,
    email,
    initials: input.initials || deriveInitials(name, email),
    provider: input.provider || 'local',
    demo: Boolean(input.demo),
    currentRole: input.currentRole || '',
    headline: input.headline || '',
    createdAt: input.createdAt || now,
    loggedInAt: input.loggedInAt || now,
    updatedAt: input.updatedAt || now,
    targetRole: input.targetRole || 'ai_ml_engineer',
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
  }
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

function mirrorUserProfile(user) {
  if (typeof window === 'undefined' || typeof fetch !== 'function' || !user?.email) return
  const env = import.meta.env || {}
  const base = (env.VITE_API_URL || '/api').replace(/\/$/, '')
  const controller = new AbortController()
  const timer = setTimeout(() => controller.abort(), 3500)
  fetch(`${base}/users/sync`, {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({
      email: user.email,
      profile: {
        name: user.name,
        targetRole: user.targetRole,
        personaId: user.personaId,
        profileLabel: user.profileLabel,
        readiness: user.readiness,
        skills: user.skills,
        diagnosticHistory: user.diagnosticHistory,
        readinessHistory: user.readinessHistory,
        resumeOptimizer: user.resumeOptimizer,
        updatedAt: user.updatedAt,
      },
    }),
    signal: controller.signal,
  })
    .catch(() => {})
    .finally(() => clearTimeout(timer))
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

/** Insert or merge an account without ever discarding its saved workspace state. */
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
      provider: input.provider || existing.provider,
      demo: existing.demo,
      // Sign-in cannot blank out a previously captured display name.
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
  return users[index] || user
}
