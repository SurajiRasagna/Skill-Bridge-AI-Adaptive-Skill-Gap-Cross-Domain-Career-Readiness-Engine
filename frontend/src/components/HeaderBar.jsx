import React, { useEffect, useRef, useState } from 'react'
import {
  Check,
  ChevronDown,
  Cpu,
  Download,
  FileCode2,
  Home,
  Layers,
  LayoutDashboard,
  Loader2,
  LogOut,
  Plus,
  Sparkles,
  UserCog,
  UserPlus,
  Users,
} from 'lucide-react'

export default function HeaderBar({
  health,
  roles = [],
  targetRole,
  onSelectRole,
  onQuickExport,
  isBusy,
  session,
  users = [],
  onSwitchUser,
  onAddUser,
  onManageProfiles,
  onCreateProfile,
  onLogout,
  activeView,
  onViewChange,
}) {
  const engineOnline = health?.status === 'ok'
  const [userMenuOpen, setUserMenuOpen] = useState(false)
  const userMenuRef = useRef(null)

  useEffect(() => {
    if (!userMenuOpen) return undefined
    const handleClick = (event) => {
      if (userMenuRef.current && !userMenuRef.current.contains(event.target)) {
        setUserMenuOpen(false)
      }
    }
    const handleKey = (event) => {
      if (event.key === 'Escape') setUserMenuOpen(false)
    }
    document.addEventListener('mousedown', handleClick)
    document.addEventListener('keydown', handleKey)
    return () => {
      document.removeEventListener('mousedown', handleClick)
      document.removeEventListener('keydown', handleKey)
    }
  }, [userMenuOpen])

  const roleLabel = (roleId) =>
    roles.find((role) => role.role_id === roleId)?.short_title ||
    (roleId || '').replaceAll('_', ' ')

  return (
    <header className="sticky top-0 z-40 border-b border-slate-800/60 bg-[#0B1120]/80 backdrop-blur-xl">
      <div className="mx-auto max-w-7xl px-4 sm:px-6">
        {/* Main row */}
        <div className="flex flex-wrap items-center justify-between gap-3 py-3">
          <div className="flex items-center gap-3">
            <div className="flex h-10 w-10 items-center justify-center rounded-xl bg-brand-gradient shadow-glow-indigo">
              <Sparkles className="h-5 w-5 text-white" />
            </div>
            <div>
              <div className="flex items-center gap-2">
                <h1 className="text-lg font-bold tracking-tight text-white">SkillBridge AI</h1>
                <span
                  className={`pill ${engineOnline ? 'pill-emerald' : 'pill-amber'} hidden sm:inline-flex`}
                >
                  <span
                    className={`h-1.5 w-1.5 rounded-full ${
                      engineOnline ? 'animate-pulse-glow bg-emerald-400' : 'bg-amber-400'
                    }`}
                  />
                  {engineOnline ? 'Engine online' : 'Connecting'}
                </span>
              </div>
              <p className="text-[11px] text-slate-400">Executive Career Readiness Studio</p>
            </div>
          </div>

          {/* View toggle */}
          <nav
            aria-label="Primary"
            className="order-3 flex w-full items-center gap-1 rounded-2xl border border-slate-800/70 bg-slate-950/50 p-1 sm:order-none sm:w-auto"
          >
            <button
              type="button"
              onClick={() => onViewChange('home')}
              className={`nav-tab flex-1 justify-center sm:flex-none ${
                activeView === 'home' ? 'nav-tab-active' : ''
              }`}
              aria-current={activeView === 'home' ? 'page' : undefined}
            >
              <Home className="h-3.5 w-3.5" />
              Home Overview
            </button>
            <button
              type="button"
              onClick={() => onViewChange('studio')}
              className={`nav-tab flex-1 justify-center sm:flex-none ${
                activeView === 'studio' ? 'nav-tab-active' : ''
              }`}
              aria-current={activeView === 'studio' ? 'page' : undefined}
            >
              <LayoutDashboard className="h-3.5 w-3.5" />
              Readiness Studio
            </button>
            <button
              type="button"
              onClick={() => onViewChange('profiles')}
              className={`nav-tab flex-1 justify-center sm:flex-none ${
                activeView === 'profiles' ? 'nav-tab-active' : ''
              }`}
              aria-current={activeView === 'profiles' ? 'page' : undefined}
            >
              <Users className="h-3.5 w-3.5" />
              Profiles
            </button>
          </nav>

          {/* User switcher */}
          <div className="relative flex items-center gap-2" ref={userMenuRef}>
            <button
              type="button"
              onClick={() => setUserMenuOpen((open) => !open)}
              aria-haspopup="menu"
              aria-expanded={userMenuOpen}
              className="flex items-center gap-2 rounded-xl border border-slate-800/80 bg-slate-950/60 px-2 py-1.5 transition-all duration-200 hover:border-cyan-400/40 hover:bg-slate-900/70 focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-cyan-400/60"
            >
              <div
                className="relative flex h-8 w-8 items-center justify-center rounded-lg bg-brand-gradient text-[11px] font-bold text-white shadow-glow-indigo"
                title={session?.name || 'SkillBridge member'}
                aria-label={`Signed in as ${session?.name || 'member'}`}
              >
                {session?.initials || 'SB'}
                <span className="absolute -bottom-0.5 -right-0.5 h-2.5 w-2.5 rounded-full border-2 border-[#0B1120] bg-emerald-400" />
              </div>
              <div className="hidden max-w-[10.5rem] text-left sm:block">
                <p className="truncate text-xs font-semibold text-white">{session?.name || 'Member'}</p>
                <p className="truncate text-[10px] text-slate-400">{session?.email || ''}</p>
                <p className="truncate text-[10px] font-medium text-cyan-300/90">
                  {session?.currentRole ? `${session.currentRole} → ` : 'Target: '}
                  {roleLabel(targetRole)}
                </p>
              </div>
              <ChevronDown
                className={`h-3.5 w-3.5 shrink-0 text-slate-400 transition-transform duration-200 ${
                  userMenuOpen ? 'rotate-180' : ''
                }`}
              />
            </button>

            {userMenuOpen && (
              <div
                role="menu"
                className="absolute right-0 top-full z-50 mt-2 w-80 max-w-[calc(100vw-2rem)] overflow-hidden rounded-2xl border border-slate-700/70 bg-[#0B1120]/95 shadow-2xl backdrop-blur-xl"
              >
                <div className="flex items-center justify-between border-b border-slate-800/70 px-3 py-2.5">
                  <div>
                    <span className="text-[10px] font-semibold uppercase tracking-wider text-slate-500">
                      Switch profile
                    </span>
                    <p className="mt-0.5 text-[10px] text-slate-400">
                      Active: <span className="font-semibold text-cyan-200">{session?.name || '—'}</span>
                    </p>
                  </div>
                  <span className="pill pill-slate px-1.5 py-0 text-[9px]">{users.length} users</span>
                </div>

                <div className="max-h-80 overflow-y-auto p-1.5">
                  {users.map((user) => {
                    const isActive = user.email === session?.email
                    return (
                      <button
                        key={user.email}
                        type="button"
                        role="menuitem"
                        onClick={() => {
                          setUserMenuOpen(false)
                          if (!isActive) onSwitchUser?.(user.email)
                        }}
                        className={`flex w-full items-start gap-2.5 rounded-xl border px-2 py-2 text-left transition-all duration-200 ${
                          isActive
                            ? 'border-cyan-400/30 bg-cyan-400/10'
                            : 'border-transparent hover:bg-slate-800/60'
                        }`}
                      >
                        <div
                          className={`mt-0.5 flex h-8 w-8 shrink-0 items-center justify-center rounded-lg text-[10px] font-bold ${
                            isActive
                              ? 'bg-brand-gradient text-white'
                              : 'border border-slate-700 bg-slate-800 text-slate-200'
                          }`}
                        >
                          {user.initials}
                        </div>
                        <div className="min-w-0 flex-1">
                          <div className="flex flex-wrap items-center gap-1.5">
                            <p className="truncate text-xs font-semibold text-white">{user.name}</p>
                            {user.demo && (
                              <span className="pill pill-cyan px-1 py-0 text-[8px]">Demo</span>
                            )}
                            {isActive && (
                              <span className="pill pill-emerald px-1 py-0 text-[8px]">Active</span>
                            )}
                          </div>
                          <p className="truncate text-[10px] text-slate-400">{user.email}</p>
                          <p className="truncate text-[10px] font-medium text-cyan-300/90">
                            {user.currentRole ? `${user.currentRole} → ` : ''}
                            {roleLabel(user.targetRole)}
                          </p>
                          <p className="truncate text-[9px] text-slate-500">
                            {user.yearsExperience || 0} yrs · {user.careerDomain || 'Domain not set'}
                          </p>
                        </div>
                        {isActive && <Check className="mt-1 h-3.5 w-3.5 shrink-0 text-cyan-300" />}
                      </button>
                    )
                  })}
                </div>

                <div className="space-y-0.5 border-t border-slate-800/70 p-1.5">
                  <button
                    type="button"
                    onClick={() => {
                      setUserMenuOpen(false)
                      onCreateProfile?.()
                    }}
                    className="flex w-full items-center gap-2 rounded-xl px-2.5 py-2 text-xs font-semibold text-cyan-300 transition hover:bg-cyan-400/10"
                  >
                    <Plus className="h-3.5 w-3.5" />
                    Create New Profile
                  </button>
                  <button
                    type="button"
                    onClick={() => {
                      setUserMenuOpen(false)
                      onManageProfiles?.()
                    }}
                    className="flex w-full items-center gap-2 rounded-xl px-2.5 py-2 text-xs font-semibold text-slate-200 transition hover:bg-slate-800/70"
                  >
                    <UserCog className="h-3.5 w-3.5 text-indigo-300" />
                    Manage Profiles
                  </button>
                  <button
                    type="button"
                    onClick={() => {
                      setUserMenuOpen(false)
                      onAddUser?.()
                    }}
                    className="flex w-full items-center gap-2 rounded-xl px-2.5 py-2 text-xs font-semibold text-slate-300 transition hover:bg-slate-800/70"
                  >
                    <UserPlus className="h-3.5 w-3.5" />
                    Add Another User
                  </button>
                  <button
                    type="button"
                    onClick={() => {
                      setUserMenuOpen(false)
                      onLogout?.()
                    }}
                    className="flex w-full items-center gap-2 rounded-xl px-2.5 py-2 text-xs font-semibold text-rose-300 transition hover:bg-rose-500/10"
                  >
                    <LogOut className="h-3.5 w-3.5" />
                    Logout
                  </button>
                </div>
              </div>
            )}
          </div>
        </div>

        {/* Controls row */}
        <div className="flex flex-wrap items-center justify-between gap-2 border-t border-slate-800/50 py-2">
          <div className="flex min-w-0 items-center gap-2 overflow-x-auto">
            <span className="inline-flex shrink-0 items-center gap-1.5 text-[10px] font-semibold uppercase tracking-wider text-slate-500">
              <Layers className="h-3.5 w-3.5 text-indigo-400" />
              Target role
            </span>
            <div className="flex items-center gap-1 rounded-xl border border-slate-800/80 bg-slate-950/60 p-1">
              {roles.length > 0 ? (
                roles.map((role) => {
                  const active = role.role_id === targetRole
                  return (
                    <button
                      key={role.role_id}
                      type="button"
                      disabled={isBusy}
                      onClick={() => onSelectRole(role.role_id)}
                      className={`whitespace-nowrap rounded-lg px-2.5 py-1.5 text-[11px] font-semibold transition-all duration-200 disabled:opacity-60 ${
                        active
                          ? 'bg-brand-gradient text-white shadow-glow-indigo'
                          : 'text-slate-300 hover:bg-slate-800/80 hover:text-white'
                      }`}
                    >
                      {role.short_title}
                    </button>
                  )
                })
              ) : (
                <span className="px-2 py-1 text-[11px] text-slate-500">Loading roles…</span>
              )}
            </div>
          </div>

          <div className="flex items-center gap-2">
            {isBusy && (
              <span className="pill pill-cyan hidden sm:inline-flex">
                <Loader2 className="h-3 w-3 animate-spin" />
                Syncing
              </span>
            )}
            <button
              type="button"
              onClick={() => onQuickExport('md')}
              disabled={isBusy}
              className="btn btn-ghost btn-sm"
            >
              <Download className="h-3.5 w-3.5 text-cyan-300" />
              Export .MD
            </button>
            <button
              type="button"
              onClick={() => onQuickExport('json')}
              disabled={isBusy}
              className="btn btn-ghost btn-sm"
            >
              <FileCode2 className="h-3.5 w-3.5 text-indigo-300" />
              JSON
            </button>
          </div>
        </div>
      </div>

      {/* Engine strip */}
      <div className="border-t border-slate-800/40 bg-slate-950/40">
        <div className="mx-auto flex max-w-7xl flex-wrap items-center justify-between gap-2 px-4 py-1.5 text-[10px] text-slate-500 sm:px-6">
          <span className="inline-flex items-center gap-1.5">
            <Cpu className="h-3.5 w-3.5 text-cyan-400" />
            Offline-safe NLP engine · {health?.skills_count ?? 27} canonical skills ·{' '}
            {health?.roles_count ?? 11} role matrices · {health?.domain_tracks_count ?? 6} tracks
          </span>
          <span>
            {health?.llm_configured
              ? 'Hybrid LLM + local rubric scoring'
              : 'Deterministic TF-IDF + Elo/Bayesian scoring'}
          </span>
        </div>
      </div>
    </header>
  )
}
