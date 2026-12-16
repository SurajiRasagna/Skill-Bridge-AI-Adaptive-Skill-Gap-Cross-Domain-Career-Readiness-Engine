import React, { useEffect, useMemo, useState } from 'react'
import {
  AlertCircle,
  ArrowRight,
  ArrowRightLeft,
  BrainCircuit,
  Briefcase,
  Building2,
  Check,
  CheckCircle2,
  Clock3,
  Eye,
  FileText,
  Gauge,
  GraduationCap,
  Layers,
  Loader2,
  Mail,
  Pencil,
  Phone,
  Plus,
  ShieldAlert,
  Sparkles,
  Target,
  Trash2,
  UserPlus,
  UserRound,
  X,
} from 'lucide-react'

const EMAIL_PATTERN = /^[^\s@]+@[^\s@]+\.[^\s@]{2,}$/

const CAREER_DOMAINS = [
  'Software Engineering',
  'Data & AI',
  'Cloud & DevOps',
  'Hardware & Embedded',
  'Civil & Construction',
  'Mechanical & Industrial',
  'Business & Operations',
  'Other',
]

function emptyForm(defaultTargetRole = 'ai_ml_engineer') {
  return {
    fullName: '',
    email: '',
    phone: '',
    education: '',
    college: '',
    currentRole: '',
    targetRole: defaultTargetRole,
    yearsExperience: '',
    currentSkills: '',
    careerDomain: '',
    transitionDetails: '',
  }
}

function formFromUser(user) {
  return {
    fullName: user?.fullName || user?.name || '',
    email: user?.email || '',
    phone: user?.phone || '',
    education: user?.education || '',
    college: user?.college || '',
    currentRole: user?.currentRole || '',
    targetRole: user?.targetRole || 'ai_ml_engineer',
    yearsExperience:
      user?.yearsExperience === 0 || user?.yearsExperience
        ? String(user.yearsExperience)
        : '',
    currentSkills: Array.isArray(user?.currentSkills)
      ? user.currentSkills.join(', ')
      : user?.currentSkills || '',
    careerDomain: user?.careerDomain || '',
    transitionDetails: user?.transitionDetails || '',
  }
}

function splitSkills(value) {
  return String(value || '')
    .split(/[,;\n]+/)
    .map((item) => item.trim())
    .filter(Boolean)
}

function roleLabel(roles, roleId) {
  return (
    (roles || []).find((role) => role.role_id === roleId)?.short_title ||
    (roleId || '').replaceAll('_', ' ')
  )
}

function FieldError({ children }) {
  if (!children) return null
  return <p className="mt-1 text-[11px] font-medium text-rose-300">{children}</p>
}

function Stat({ icon: Icon, label, value }) {
  return (
    <div className="glass-inset flex items-center gap-2 px-2.5 py-2">
      <Icon className="h-3.5 w-3.5 shrink-0 text-cyan-300" />
      <div className="min-w-0">
        <p className="truncate text-[9px] font-semibold uppercase tracking-wider text-slate-500">
          {label}
        </p>
        <p className="truncate text-xs font-semibold text-slate-100">{value}</p>
      </div>
    </div>
  )
}

function ProfileAvatar({ user, size = 'md' }) {
  const dimension = size === 'lg' ? 'h-14 w-14 text-base' : 'h-10 w-10 text-xs'
  return (
    <div
      className={`${dimension} flex shrink-0 items-center justify-center rounded-xl bg-brand-gradient font-bold text-white shadow-glow-indigo`}
      title={user?.name}
    >
      {user?.initials || 'SB'}
    </div>
  )
}

export default function ProfileManager({
  users = [],
  session,
  roles = [],
  onCreateProfile,
  onUpdateProfile,
  onDeleteProfile,
  onSwitchUser,
  onOpenStudio,
  initialMode = 'list',
  onInitialModeConsumed,
}) {
  const [mode, setMode] = useState('list')
  const [selectedUser, setSelectedUser] = useState(null)
  const [form, setForm] = useState(() => emptyForm())
  const [error, setError] = useState('')
  const [busy, setBusy] = useState(false)
  const [confirmUser, setConfirmUser] = useState(null)

  const activeEmail = session?.email || ''
  const sortedUsers = useMemo(
    () => [...users].sort((a, b) => Number(b.demo) - Number(a.demo)),
    [users],
  )

  useEffect(() => {
    if (mode === 'edit' && selectedUser) setForm(formFromUser(selectedUser))
  }, [mode, selectedUser])

  const openCreate = () => {
    setSelectedUser(null)
    setForm(emptyForm(roles[0]?.role_id || 'ai_ml_engineer'))
    setError('')
    setMode('create')
  }

  useEffect(() => {
    if (initialMode === 'create') {
      openCreate()
      onInitialModeConsumed?.()
    }
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [initialMode])

  const openEdit = (user) => {
    setSelectedUser(user)
    setForm(formFromUser(user))
    setError('')
    setMode('edit')
  }

  const openView = (user) => {
    setSelectedUser(user)
    setError('')
    setMode('view')
  }

  const close = () => {
    setMode('list')
    setSelectedUser(null)
    setError('')
    setBusy(false)
  }

  const validate = () => {
    if (!form.fullName.trim()) return 'Please enter the full name.'
    if (!EMAIL_PATTERN.test(form.email.trim())) return 'Please enter a valid email address.'
    if (!form.currentRole.trim()) return 'Please enter the current role.'
    if (!form.targetRole) return 'Please choose a target career role.'
    const years = Number(form.yearsExperience || 0)
    if (Number.isNaN(years) || years < 0 || years > 60) {
      return 'Years of experience must be between 0 and 60.'
    }
    return ''
  }

  const handleSubmit = async (event) => {
    event.preventDefault()
    const message = validate()
    if (message) {
      setError(message)
      return
    }
    const payload = {
      fullName: form.fullName.trim(),
      email: form.email.trim().toLowerCase(),
      phone: form.phone.trim(),
      education: form.education.trim(),
      college: form.college.trim(),
      currentRole: form.currentRole.trim(),
      targetRole: form.targetRole,
      yearsExperience: Number(form.yearsExperience || 0),
      currentSkills: splitSkills(form.currentSkills),
      careerDomain: form.careerDomain.trim(),
      transitionDetails: form.transitionDetails.trim(),
    }

    setBusy(true)
    setError('')
    try {
      if (mode === 'create') {
        await onCreateProfile?.(payload)
      } else if (selectedUser) {
        await onUpdateProfile?.(selectedUser, payload)
      }
      close()
    } catch (err) {
      setError(err?.message || 'Unable to save this profile. Please try again.')
    } finally {
      setBusy(false)
    }
  }

  const handleDelete = async () => {
    if (!confirmUser) return
    setBusy(true)
    setError('')
    try {
      await onDeleteProfile?.(confirmUser)
      setConfirmUser(null)
      close()
    } catch (err) {
      setError(err?.message || 'Unable to delete this profile.')
    } finally {
      setBusy(false)
    }
  }

  return (
    <div className="space-y-6 pb-8">
      {/* Header */}
      <section className="glass-card overflow-hidden">
        <div className="h-1 w-full bg-brand-gradient" />
        <div className="flex flex-col gap-4 p-5 sm:flex-row sm:items-center sm:justify-between sm:p-6">
          <div>
            <span className="eyebrow">Profile Management</span>
            <h2 className="mt-2 text-2xl font-bold tracking-tight text-white sm:text-3xl">
              Multi-user career workspaces
            </h2>
            <p className="mt-1 max-w-2xl text-sm text-slate-400">
              Create your own profile, add your resume, and receive an independent readiness
              analysis. Each profile keeps its own skills, diagnostics, roadmap, and exports.
            </p>
            <div className="mt-3 flex flex-wrap items-center gap-1.5">
              <span className="pill pill-cyan">
                <UserRound className="h-3 w-3" />
                {sortedUsers.length} profiles
              </span>
              <span className="pill pill-slate">
                Active: {session?.name || 'none'}
              </span>
              <span className="pill pill-indigo">Database-backed</span>
            </div>
          </div>
          <div className="flex flex-wrap items-center gap-2">
            {onOpenStudio && (
              <button type="button" onClick={onOpenStudio} className="btn btn-ghost btn-sm">
                <ArrowRight className="h-3.5 w-3.5" />
                Open Studio
              </button>
            )}
            <button type="button" onClick={openCreate} className="btn btn-primary btn-sm">
              <Plus className="h-3.5 w-3.5" />
              Create New Profile
            </button>
          </div>
        </div>
      </section>

      {/* Profile cards */}
      <section className="grid grid-cols-1 gap-4 sm:grid-cols-2 xl:grid-cols-3">
        {sortedUsers.map((user) => {
          const isActive = user.email === activeEmail
          const readiness =
            typeof user.readiness === 'number' ? `${user.readiness.toFixed(1)}%` : '—'
          return (
            <article
              key={user.id || user.email}
              className={`glass-card relative flex flex-col overflow-hidden transition-all duration-200 ${
                isActive
                  ? 'border-cyan-400/45 shadow-[0_0_0_1px_rgba(34,211,238,0.16),0_24px_60px_-36px_rgba(34,211,238,0.55)]'
                  : 'glass-card-hover'
              }`}
            >
              {isActive && <span className="absolute inset-x-0 top-0 h-0.5 bg-brand-gradient" />}
              <div className="flex items-start gap-3 p-4">
                <ProfileAvatar user={user} />
                <div className="min-w-0 flex-1">
                  <div className="flex items-center gap-1.5">
                    <h3 className="truncate text-sm font-bold text-white">{user.name}</h3>
                    {user.demo && <span className="pill pill-cyan px-1.5 py-0 text-[9px]">Demo</span>}
                    {isActive && (
                      <span className="pill pill-emerald px-1.5 py-0 text-[9px]">
                        <Check className="h-2.5 w-2.5" />
                        Active
                      </span>
                    )}
                  </div>
                  <p className="truncate text-[11px] text-slate-400">{user.email}</p>
                  <div className="mt-1.5 flex items-center gap-1 text-[11px]">
                    <Briefcase className="h-3 w-3 shrink-0 text-indigo-300" />
                    <span className="truncate text-slate-300">
                      {user.currentRole || 'Current role not set'}
                    </span>
                  </div>
                  <div className="mt-0.5 flex items-center gap-1 text-[11px]">
                    <Target className="h-3 w-3 shrink-0 text-cyan-300" />
                    <span className="truncate text-cyan-200">
                      {roleLabel(roles, user.targetRole)}
                    </span>
                  </div>
                </div>
              </div>

              <div className="grid grid-cols-2 gap-2 px-4">
                <Stat
                  icon={Clock3}
                  label="Experience"
                  value={`${user.yearsExperience || 0} yr${Number(user.yearsExperience) === 1 ? '' : 's'}`}
                />
                <Stat icon={Layers} label="Domain" value={user.careerDomain || 'Not set'} />
              </div>

              <div className="mt-3 flex items-center justify-between gap-2 px-4 pb-3 text-[10px] text-slate-500">
                <span className="inline-flex items-center gap-1">
                  <Gauge className="h-3 w-3 text-emerald-400" />
                  Readiness {readiness}
                </span>
                <span className="inline-flex items-center gap-1">
                  <Sparkles className="h-3 w-3 text-indigo-400" />
                  {(user.skills || []).length} skills
                </span>
              </div>

              <div className="mt-auto flex items-center gap-1.5 border-t border-slate-700/40 px-3 py-2.5">
                <button
                  type="button"
                  onClick={() => openView(user)}
                  className="btn btn-ghost btn-sm flex-1 justify-center"
                  title="View profile"
                >
                  <Eye className="h-3.5 w-3.5" />
                  View
                </button>
                <button
                  type="button"
                  onClick={() => openEdit(user)}
                  className="btn btn-ghost btn-sm flex-1 justify-center"
                  title="Edit profile"
                >
                  <Pencil className="h-3.5 w-3.5" />
                  Edit
                </button>
                <button
                  type="button"
                  disabled={isActive}
                  onClick={() => onSwitchUser?.(user.email)}
                  className="btn btn-ghost btn-sm flex-1 justify-center disabled:opacity-40"
                  title={isActive ? 'Already active' : 'Switch to this user'}
                >
                  <ArrowRightLeft className="h-3.5 w-3.5" />
                  Switch
                </button>
                <button
                  type="button"
                  disabled={user.demo}
                  onClick={() => setConfirmUser(user)}
                  className="btn btn-danger btn-sm px-2.5"
                  title={user.demo ? 'Demo profiles are preserved' : 'Delete profile'}
                >
                  <Trash2 className="h-3.5 w-3.5" />
                </button>
              </div>
            </article>
          )
        })}

        <button
          type="button"
          onClick={openCreate}
          className="group flex min-h-[13rem] flex-col items-center justify-center gap-3 rounded-2xl border border-dashed border-slate-700/70 bg-slate-950/30 p-6 text-center transition-all duration-200 hover:-translate-y-0.5 hover:border-cyan-400/50 hover:bg-slate-900/50"
        >
          <div className="flex h-12 w-12 items-center justify-center rounded-2xl border border-cyan-400/25 bg-cyan-400/10 text-cyan-300 transition group-hover:scale-105">
            <UserPlus className="h-5 w-5" />
          </div>
          <div>
            <p className="text-sm font-semibold text-white">+ Create New Profile</p>
            <p className="mt-1 max-w-[16rem] text-[11px] leading-relaxed text-slate-400">
              Add your own name, career transition, target role, and skills.
            </p>
          </div>
        </button>
      </section>

      {/* Create / Edit modal */}
      {(mode === 'create' || mode === 'edit') && (
        <div
          className="fixed inset-0 z-[70] flex items-start justify-center overflow-y-auto bg-slate-950/80 p-4 backdrop-blur-sm sm:items-center"
          role="dialog"
          aria-modal="true"
          aria-label={mode === 'create' ? 'Create new profile' : 'Edit profile'}
        >
          <form
            onSubmit={handleSubmit}
            className="glass-card my-6 w-full max-w-3xl overflow-hidden"
            noValidate
          >
            <div className="flex items-start justify-between gap-3 border-b border-slate-700/50 p-5">
              <div>
                <h3 className="text-lg font-bold text-white">
                  {mode === 'create' ? 'Create New Profile' : 'Edit Profile'}
                </h3>
                <p className="mt-1 text-xs text-slate-400">
                  Personal information is stored in the SkillBridge database and scoped to this user only.
                </p>
              </div>
              <button
                type="button"
                onClick={close}
                className="rounded-lg p-1.5 text-slate-400 transition hover:bg-slate-800/70 hover:text-white"
                aria-label="Close"
              >
                <X className="h-4 w-4" />
              </button>
            </div>

            <div className="max-h-[70vh] space-y-4 overflow-y-auto p-5">
              <div className="grid grid-cols-1 gap-4 sm:grid-cols-2">
                <div>
                  <label htmlFor="profile-full-name" className="label">
                    Full Name <span className="text-rose-400">*</span>
                  </label>
                  <div className="relative">
                    <UserRound className="pointer-events-none absolute left-3 top-1/2 h-4 w-4 -translate-y-1/2 text-slate-500" />
                    <input
                      id="profile-full-name"
                      value={form.fullName}
                      onChange={(event) => setForm({ ...form, fullName: event.target.value })}
                      placeholder="Anugna Reddy"
                      autoComplete="name"
                      className="input-field pl-9"
                      required
                    />
                  </div>
                </div>
                <div>
                  <label htmlFor="profile-email" className="label">
                    Email Address <span className="text-rose-400">*</span>
                  </label>
                  <div className="relative">
                    <Mail className="pointer-events-none absolute left-3 top-1/2 h-4 w-4 -translate-y-1/2 text-slate-500" />
                    <input
                      id="profile-email"
                      type="email"
                      value={form.email}
                      onChange={(event) => setForm({ ...form, email: event.target.value })}
                      placeholder="anugna@gmail.com"
                      autoComplete="email"
                      className="input-field pl-9"
                      required
                    />
                  </div>
                  <FieldError>
                    {form.email && !EMAIL_PATTERN.test(form.email)
                      ? 'Enter a valid email such as you@gmail.com.'
                      : ''}
                  </FieldError>
                </div>
                <div>
                  <label htmlFor="profile-phone" className="label">
                    Phone Number <span className="text-slate-500">(optional)</span>
                  </label>
                  <div className="relative">
                    <Phone className="pointer-events-none absolute left-3 top-1/2 h-4 w-4 -translate-y-1/2 text-slate-500" />
                    <input
                      id="profile-phone"
                      value={form.phone}
                      onChange={(event) => setForm({ ...form, phone: event.target.value })}
                      placeholder="+91 90000 00000"
                      autoComplete="tel"
                      className="input-field pl-9"
                    />
                  </div>
                </div>
                <div>
                  <label htmlFor="profile-education" className="label">
                    Education / Qualification
                  </label>
                  <div className="relative">
                    <GraduationCap className="pointer-events-none absolute left-3 top-1/2 h-4 w-4 -translate-y-1/2 text-slate-500" />
                    <input
                      id="profile-education"
                      value={form.education}
                      onChange={(event) => setForm({ ...form, education: event.target.value })}
                      placeholder="B.Tech in Computer Science"
                      className="input-field pl-9"
                    />
                  </div>
                </div>
                <div>
                  <label htmlFor="profile-college" className="label">
                    College / University
                  </label>
                  <div className="relative">
                    <Building2 className="pointer-events-none absolute left-3 top-1/2 h-4 w-4 -translate-y-1/2 text-slate-500" />
                    <input
                      id="profile-college"
                      value={form.college}
                      onChange={(event) => setForm({ ...form, college: event.target.value })}
                      placeholder="JNTU Hyderabad"
                      className="input-field pl-9"
                    />
                  </div>
                </div>
                <div>
                  <label htmlFor="profile-current-role" className="label">
                    Current Role <span className="text-rose-400">*</span>
                  </label>
                  <div className="relative">
                    <Briefcase className="pointer-events-none absolute left-3 top-1/2 h-4 w-4 -translate-y-1/2 text-slate-500" />
                    <input
                      id="profile-current-role"
                      value={form.currentRole}
                      onChange={(event) => setForm({ ...form, currentRole: event.target.value })}
                      placeholder="Student / Frontend Developer"
                      className="input-field pl-9"
                      required
                    />
                  </div>
                </div>
                <div>
                  <label htmlFor="profile-target-role" className="label">
                    Target Career Role <span className="text-rose-400">*</span>
                  </label>
                  <div className="relative">
                    <Target className="pointer-events-none absolute left-3 top-1/2 h-4 w-4 -translate-y-1/2 text-slate-500" />
                    <select
                      id="profile-target-role"
                      value={form.targetRole}
                      onChange={(event) => setForm({ ...form, targetRole: event.target.value })}
                      className="input-field appearance-none pl-9"
                      required
                    >
                      {roles.length === 0 && <option value="ai_ml_engineer">AI / ML Engineer</option>}
                      {roles.map((role) => (
                        <option key={role.role_id} value={role.role_id}>
                          {role.title}
                        </option>
                      ))}
                    </select>
                  </div>
                </div>
                <div>
                  <label htmlFor="profile-experience" className="label">
                    Years of Experience
                  </label>
                  <div className="relative">
                    <Clock3 className="pointer-events-none absolute left-3 top-1/2 h-4 w-4 -translate-y-1/2 text-slate-500" />
                    <input
                      id="profile-experience"
                      type="number"
                      min="0"
                      max="60"
                      step="0.5"
                      value={form.yearsExperience}
                      onChange={(event) =>
                        setForm({ ...form, yearsExperience: event.target.value })
                      }
                      placeholder="0"
                      className="input-field pl-9"
                    />
                  </div>
                </div>
                <div>
                  <label htmlFor="profile-domain" className="label">
                    Career Domain
                  </label>
                  <div className="relative">
                    <Layers className="pointer-events-none absolute left-3 top-1/2 h-4 w-4 -translate-y-1/2 text-slate-500" />
                    <input
                      id="profile-domain"
                      list="profile-domain-options"
                      value={form.careerDomain}
                      onChange={(event) => setForm({ ...form, careerDomain: event.target.value })}
                      placeholder="Data & AI"
                      className="input-field pl-9"
                    />
                    <datalist id="profile-domain-options">
                      {CAREER_DOMAINS.map((domain) => (
                        <option key={domain} value={domain} />
                      ))}
                    </datalist>
                  </div>
                </div>
              </div>

              <div>
                <label htmlFor="profile-skills" className="label">
                  Current Technical Skills{' '}
                  <span className="normal-case tracking-normal text-slate-500">
                    (comma separated)
                  </span>
                </label>
                <input
                  id="profile-skills"
                  value={form.currentSkills}
                  onChange={(event) => setForm({ ...form, currentSkills: event.target.value })}
                  placeholder="Python, SQL, React, Docker, Git"
                  className="input-field"
                />
              </div>

              <div>
                <label htmlFor="profile-transition" className="label">
                  Career Transition Details
                </label>
                <textarea
                  id="profile-transition"
                  rows={3}
                  value={form.transitionDetails}
                  onChange={(event) =>
                    setForm({ ...form, transitionDetails: event.target.value })
                  }
                  placeholder="Describe the transition you are targeting, constraints, timeline, and the projects or experience you already have."
                  className="input-field text-xs leading-relaxed"
                />
              </div>

              {error && (
                <div
                  role="alert"
                  className="flex items-start gap-2 rounded-xl border border-rose-500/35 bg-rose-500/10 px-3 py-2.5 text-xs text-rose-200"
                >
                  <AlertCircle className="mt-0.5 h-3.5 w-3.5 shrink-0" />
                  <span>{error}</span>
                </div>
              )}
            </div>

            <div className="flex flex-wrap items-center justify-end gap-2 border-t border-slate-700/50 bg-slate-950/40 px-5 py-3">
              <button type="button" onClick={close} className="btn btn-ghost btn-sm" disabled={busy}>
                Cancel
              </button>
              <button type="submit" className="btn btn-primary btn-sm" disabled={busy}>
                {busy ? (
                  <>
                    <Loader2 className="h-3.5 w-3.5 animate-spin" />
                    Saving…
                  </>
                ) : (
                  <>
                    <CheckCircle2 className="h-3.5 w-3.5" />
                    {mode === 'create' ? 'Create Profile' : 'Save Changes'}
                  </>
                )}
              </button>
            </div>
          </form>
        </div>
      )}

      {/* View modal */}
      {mode === 'view' && selectedUser && (
        <div
          className="fixed inset-0 z-[70] flex items-start justify-center overflow-y-auto bg-slate-950/80 p-4 backdrop-blur-sm sm:items-center"
          role="dialog"
          aria-modal="true"
          aria-label="Profile details"
        >
          <div className="glass-card my-6 w-full max-w-2xl overflow-hidden">
            <div className="flex items-start justify-between gap-3 border-b border-slate-700/50 p-5">
              <div className="flex items-center gap-3">
                <ProfileAvatar user={selectedUser} size="lg" />
                <div>
                  <div className="flex flex-wrap items-center gap-1.5">
                    <h3 className="text-lg font-bold text-white">{selectedUser.name}</h3>
                    {selectedUser.demo && (
                      <span className="pill pill-cyan px-1.5 py-0 text-[9px]">Demo</span>
                    )}
                    {selectedUser.email === activeEmail && (
                      <span className="pill pill-emerald px-1.5 py-0 text-[9px]">Active</span>
                    )}
                  </div>
                  <p className="mt-0.5 text-xs text-slate-400">{selectedUser.email}</p>
                </div>
              </div>
              <button
                type="button"
                onClick={close}
                className="rounded-lg p-1.5 text-slate-400 transition hover:bg-slate-800/70 hover:text-white"
                aria-label="Close"
              >
                <X className="h-4 w-4" />
              </button>
            </div>

            <div className="max-h-[70vh] space-y-5 overflow-y-auto p-5">
              <div className="grid grid-cols-1 gap-3 sm:grid-cols-2">
                {[
                  { icon: Briefcase, label: 'Current role', value: selectedUser.currentRole || '—' },
                  {
                    icon: Target,
                    label: 'Target role',
                    value: roleLabel(roles, selectedUser.targetRole),
                  },
                  {
                    icon: Clock3,
                    label: 'Years of experience',
                    value: `${selectedUser.yearsExperience || 0} years`,
                  },
                  { icon: Layers, label: 'Career domain', value: selectedUser.careerDomain || '—' },
                  { icon: GraduationCap, label: 'Education', value: selectedUser.education || '—' },
                  { icon: Building2, label: 'College / University', value: selectedUser.college || '—' },
                  { icon: Phone, label: 'Phone', value: selectedUser.phone || '—' },
                  { icon: Mail, label: 'Email', value: selectedUser.email },
                ].map((item) => {
                  const Icon = item.icon
                  return (
                    <div key={item.label} className="glass-inset px-3 py-2.5">
                      <p className="flex items-center gap-1 text-[9px] font-semibold uppercase tracking-wider text-slate-500">
                        <Icon className="h-3 w-3 text-cyan-300" />
                        {item.label}
                      </p>
                      <p className="mt-1 truncate text-xs font-semibold text-slate-100">
                        {item.value}
                      </p>
                    </div>
                  )
                })}
              </div>

              {selectedUser.transitionDetails && (
                <div className="rounded-xl border border-amber-400/20 bg-amber-400/5 p-3">
                  <p className="text-[10px] font-semibold uppercase tracking-wider text-amber-200/90">
                    Career transition details
                  </p>
                  <p className="mt-1.5 text-xs leading-relaxed text-slate-300">
                    {selectedUser.transitionDetails}
                  </p>
                </div>
              )}

              <div>
                <p className="mb-2 text-[10px] font-semibold uppercase tracking-wider text-slate-500">
                  Current technical skills
                </p>
                {(selectedUser.currentSkills || []).length > 0 ? (
                  <div className="flex flex-wrap gap-1.5">
                    {selectedUser.currentSkills.map((skill) => (
                      <span key={skill} className="pill pill-indigo px-2 py-0.5 text-[10px]">
                        {skill}
                      </span>
                    ))}
                  </div>
                ) : (
                  <p className="text-xs text-slate-500">No skills listed yet.</p>
                )}
              </div>

              <div>
                <p className="mb-2 text-[10px] font-semibold uppercase tracking-wider text-slate-500">
                  Workspace snapshot
                </p>
                <div className="grid grid-cols-2 gap-2 sm:grid-cols-4">
                  <Stat
                    icon={Gauge}
                    label="Readiness"
                    value={
                      typeof selectedUser.readiness === 'number'
                        ? `${selectedUser.readiness.toFixed(1)}%`
                        : '—'
                    }
                  />
                  <Stat
                    icon={Sparkles}
                    label="Extracted skills"
                    value={`${(selectedUser.skills || []).length}`}
                  />
                  <Stat
                    icon={BrainCircuit}
                    label="Diagnostics"
                    value={`${(selectedUser.diagnosticHistory || []).length}`}
                  />
                  <Stat
                    icon={FileText}
                    label="Resume"
                    value={
                      selectedUser.resumeOptimizer?.fileName ||
                      selectedUser.lastResume?.filename ||
                      'None'
                    }
                  />
                </div>
              </div>
            </div>

            <div className="flex flex-wrap items-center justify-end gap-2 border-t border-slate-700/50 bg-slate-950/40 px-5 py-3">
              <button type="button" onClick={close} className="btn btn-ghost btn-sm">
                Close
              </button>
              <button type="button" onClick={() => openEdit(selectedUser)} className="btn btn-ghost btn-sm">
                <Pencil className="h-3.5 w-3.5" />
                Edit
              </button>
              <button
                type="button"
                disabled={selectedUser.email === activeEmail}
                onClick={() => {
                  onSwitchUser?.(selectedUser.email)
                  close()
                }}
                className="btn btn-primary btn-sm"
              >
                <ArrowRightLeft className="h-3.5 w-3.5" />
                Switch to this profile
              </button>
            </div>
          </div>
        </div>
      )}

      {/* Delete confirmation */}
      {confirmUser && (
        <div
          className="fixed inset-0 z-[80] flex items-center justify-center bg-slate-950/85 p-4 backdrop-blur-sm"
          role="dialog"
          aria-modal="true"
          aria-label="Confirm profile deletion"
        >
          <div className="glass-card w-full max-w-md overflow-hidden">
            <div className="flex items-start gap-3 p-5">
              <div className="flex h-10 w-10 shrink-0 items-center justify-center rounded-xl border border-rose-500/30 bg-rose-500/10">
                <ShieldAlert className="h-5 w-5 text-rose-300" />
              </div>
              <div>
                <h3 className="text-base font-bold text-white">Delete profile?</h3>
                <p className="mt-1 text-xs leading-relaxed text-slate-400">
                  <span className="font-semibold text-slate-200">{confirmUser.name}</span> and all
                  associated skills, diagnostics, readiness history, and resumes will be permanently
                  removed. This cannot be undone.
                </p>
              </div>
            </div>
            {error && (
              <div className="mx-5 mb-3 flex items-start gap-2 rounded-xl border border-rose-500/35 bg-rose-500/10 px-3 py-2 text-xs text-rose-200">
                <AlertCircle className="mt-0.5 h-3.5 w-3.5 shrink-0" />
                <span>{error}</span>
              </div>
            )}
            <div className="flex items-center justify-end gap-2 border-t border-slate-700/50 bg-slate-950/40 px-5 py-3">
              <button
                type="button"
                onClick={() => setConfirmUser(null)}
                className="btn btn-ghost btn-sm"
                disabled={busy}
              >
                Cancel
              </button>
              <button
                type="button"
                onClick={handleDelete}
                className="btn btn-danger btn-sm"
                disabled={busy}
              >
                {busy ? (
                  <>
                    <Loader2 className="h-3.5 w-3.5 animate-spin" />
                    Deleting…
                  </>
                ) : (
                  <>
                    <Trash2 className="h-3.5 w-3.5" />
                    Delete permanently
                  </>
                )}
              </button>
            </div>
          </div>
        </div>
      )}
    </div>
  )
}
