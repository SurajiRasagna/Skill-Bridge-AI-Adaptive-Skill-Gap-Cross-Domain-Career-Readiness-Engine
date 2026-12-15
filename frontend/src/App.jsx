import React, { useEffect, useState } from 'react'
import {
  AlertCircle,
  ArrowRightLeft,
  ArrowRight,
  BarChart3,
  BrainCircuit,
  Download,
  FileText,
  Home,
  LayoutDashboard,
  Loader2,
  ScanLine,
  Sparkles,
} from 'lucide-react'
import { extractErrorMessage, skillBridgeApi } from './api/client'
import { clearSession, continueAs, getSavedUsers, getSession } from './lib/auth'
import {
  createUserProfile,
  deleteUserProfile,
  getActiveUser,
  getUserByEmail,
  hydrateUsers,
  setActiveUser,
  updateUserProfile,
  updateUserState,
} from './lib/userStore'
import AuthPage from './components/AuthPage'
import HomePage from './components/HomePage'
import HeaderBar from './components/HeaderBar'
import ProfileIngestPanel from './components/ProfileIngestPanel'
import ProfileManager from './components/ProfileManager'
import KpiStrip from './components/KpiStrip'
import SkillMatrixRoadmap from './components/SkillMatrixRoadmap'
import AdaptiveDiagnosticLab from './components/AdaptiveDiagnosticLab'
import CareerPivotSimulator from './components/CareerPivotSimulator'
import ExportBriefTab from './components/ExportBriefTab'
import ResumeOptimizerPanel from './components/ResumeOptimizerPanel'

const TABS = [
  { id: 'roadmap', label: 'Skill Matrix & ROI Roadmap', shortLabel: 'Roadmap', icon: BarChart3 },
  { id: 'resume', label: 'Resume Upload & Screening', shortLabel: 'Screening', icon: ScanLine },
  { id: 'diagnostic', label: 'Adaptive Diagnostic Lab', shortLabel: 'Diagnostics', icon: BrainCircuit },
  { id: 'pivot', label: 'Career Pivot Simulator', shortLabel: 'Pivot', icon: ArrowRightLeft },
  { id: 'export', label: 'Export Action Plan', shortLabel: 'Export', icon: FileText },
]

function saveBlobFile(filename, content, mimeType) {
  const blob = new Blob([content], { type: mimeType })
  const url = URL.createObjectURL(blob)
  const link = document.createElement('a')
  link.href = url
  link.download = filename
  document.body.appendChild(link)
  link.click()
  link.remove()
  URL.revokeObjectURL(url)
}

function scrollToTop() {
  if (typeof window !== 'undefined') {
    window.scrollTo({ top: 0, behavior: 'smooth' })
  }
}

export default function App() {
  const [session, setSession] = useState(() => getSession())
  const [showAuth, setShowAuth] = useState(false)
  const [users, setUsers] = useState(() => getSavedUsers())
  const [health, setHealth] = useState(null)
  const [personas, setPersonas] = useState([])
  const [roles, setRoles] = useState([])
  const [activePersonaId, setActivePersonaId] = useState('maya_ml_pivot')
  const [rawText, setRawText] = useState('')
  const [targetRole, setTargetRole] = useState('ai_ml_engineer')
  const [analysis, setAnalysis] = useState(null)
  const [activeView, setActiveView] = useState('home')
  const [activeTab, setActiveTab] = useState('roadmap')
  const [profileIntent, setProfileIntent] = useState(null)
  const [diagSkillId, setDiagSkillId] = useState('')
  const [diagnosticHistory, setDiagnosticHistory] = useState([])
  const [readinessHistory, setReadinessHistory] = useState([])
  const [resumeOptimizer, setResumeOptimizer] = useState(null)
  const [isBusy, setIsBusy] = useState(false)
  const [errorBanner, setErrorBanner] = useState('')

  /** Persist a fresh analysis snapshot + readiness point under the active user. */
  const saveSnapshot = (res, extra = {}) => {
    if (!session?.email || !res) return
    const saved = updateUserState(
      session.email,
      {
        targetRole: res.target_role.role_id,
        personaId: res.persona_id ?? null,
        profileLabel: session.name || res.profile_label,
        skills: res.extracted_skills,
        readiness: res.readiness_percent,
        ...extra,
      },
      {
        readiness: res.readiness_percent,
        roleId: res.target_role.role_id,
        roleTitle: res.target_role.short_title,
        at: new Date().toISOString(),
      },
    )
    if (!saved) return
    setUsers(getSavedUsers())
    setReadinessHistory(saved.readinessHistory || [])
    setSession((prev) =>
      prev
        ? {
            ...prev,
            name: saved.name,
            initials: saved.initials,
            targetRole: res.target_role.role_id,
          }
        : prev,
    )
  }

  // Pull server-side profiles into the login list even before a session exists.
  useEffect(() => {
    let cancelled = false
    hydrateUsers()
      .then(() => {
        if (!cancelled) setUsers(getSavedUsers())
      })
      .catch(() => {})
    return () => {
      cancelled = true
    }
  }, [])

  useEffect(() => {
    if (!session?.email) return undefined

    let cancelled = false
    const email = session.email

    const bootstrap = async () => {
      setIsBusy(true)
      setErrorBanner('')
      // Never carry another profile's dashboard state into this workspace.
      setAnalysis(null)
      setResumeOptimizer(null)
      setDiagSkillId('')
      setDiagnosticHistory([])
      setReadinessHistory([])
      setRawText('')
      try {
        const [hydrated, healthRes, personasRes, rolesRes] = await Promise.all([
          hydrateUsers(),
          skillBridgeApi.getHealth(),
          skillBridgeApi.getPersonas(),
          skillBridgeApi.getRoles(),
        ])
        if (cancelled) return

        setUsers(getSavedUsers())
        setHealth(healthRes)
        setPersonas(personasRes)
        setRoles(rolesRes)

        const stored =
          hydrated.find((entry) => entry.email === email) ||
          getUserByEmail(email) ||
          getSession()
        if (stored) {
          setSession((prev) =>
            prev
              ? {
                  ...prev,
                  ...stored,
                  name: stored.name || prev.name,
                  initials: stored.initials || prev.initials,
                  email: stored.email || prev.email,
                }
              : prev,
          )
        }

        const storedTarget = stored?.targetRole || 'ai_ml_engineer'
        const storedHistory = stored?.diagnosticHistory || []
        setTargetRole(storedTarget)
        setDiagnosticHistory(storedHistory)
        setReadinessHistory(stored?.readinessHistory || [])
        setResumeOptimizer(stored?.resumeOptimizer || null)
        setRawText(stored?.rawText || '')
        setActivePersonaId(stored?.activePersonaId || stored?.personaId || null)

        let result = null
        let nextRawText = stored?.rawText || ''

        if (stored?.skills?.length) {
          // Rebuild the saved workspace from its authoritative skill state so diagnostic gains survive switches.
          result = await skillBridgeApi.recalculateRoadmap({
            skills: stored.skills,
            target_role: storedTarget,
            profile_label: stored.profileLabel || stored.name || 'Active Profile',
            persona_id: stored.personaId || null,
          })
        } else if (stored?.personaId) {
          const persona = personasRes.find((entry) => entry.id === stored.personaId)
          if (persona) {
            nextRawText = persona.raw_text
            result = await skillBridgeApi.ingestProfile({
              persona_id: persona.id,
              target_role: storedTarget,
            })
          }
        } else if (stored && !stored.demo) {
          // Seed a genuine baseline from this user's own profile — never a fake persona.
          const seedParts = [
            stored.currentSkills?.length ? `Skills: ${stored.currentSkills.join(', ')}` : '',
            stored.transitionDetails ? `Career transition: ${stored.transitionDetails}` : '',
            stored.education
              ? `Education: ${stored.education}${stored.college ? `, ${stored.college}` : ''}`
              : '',
          ].filter(Boolean)
          if (seedParts.join('\n').length >= 20) {
            nextRawText = seedParts.join('\n')
            result = await skillBridgeApi.ingestProfile({
              raw_text: nextRawText,
              target_role: storedTarget,
            })
          }
        }

        // Demo profiles keep their persona preset as a showcase fallback.
        if (!result && stored?.demo) {
          const fallbackPersona =
            personasRes.find((entry) => entry.id === stored.personaId) || personasRes[0]
          if (fallbackPersona) {
            nextRawText = fallbackPersona.raw_text
            result = await skillBridgeApi.ingestProfile({
              persona_id: fallbackPersona.id,
              target_role: storedTarget || fallbackPersona.recommended_target_role,
            })
          }
        }

        if (cancelled) return
        if (!result) {
          setIsBusy(false)
          return
        }

        setAnalysis(result)
        setTargetRole(result.target_role.role_id)
        setRawText(nextRawText)
        setActivePersonaId(result.persona_id || stored?.personaId || null)
        const topGap = result.skill_gaps.find((gap) => gap.gap > 0)
        setDiagSkillId(topGap?.skill_id || result.skill_gaps[0]?.skill_id || '')

        const saved = updateUserState(
          email,
          {
            targetRole: result.target_role.role_id,
            personaId: result.persona_id || stored?.personaId || null,
            activePersonaId: result.persona_id || stored?.personaId || null,
            profileLabel: stored?.name || result.profile_label,
            skills: result.extracted_skills,
            readiness: result.readiness_percent,
            rawText: nextRawText,
            diagnosticHistory: storedHistory,
          },
          {
            readiness: result.readiness_percent,
            roleId: result.target_role.role_id,
            roleTitle: result.target_role.short_title,
            at: new Date().toISOString(),
          },
        )
        if (saved && !cancelled) {
          setUsers(getSavedUsers())
          setReadinessHistory(saved.readinessHistory || [])
          setSession((prev) =>
            prev
              ? {
                  ...prev,
                  ...saved,
                  name: saved.name || prev.name,
                  initials: saved.initials || prev.initials,
                  targetRole: result.target_role.role_id,
                }
              : prev,
          )
        }
      } catch (err) {
        if (!cancelled) setErrorBanner(extractErrorMessage(err))
      } finally {
        if (!cancelled) setIsBusy(false)
      }
    }

    bootstrap()
    return () => {
      cancelled = true
    }
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [session?.email])

  const resetWorkspaceState = () => {
    setHealth(null)
    setPersonas([])
    setRoles([])
    setAnalysis(null)
    setRawText('')
    setActivePersonaId('maya_ml_pivot')
    setTargetRole('ai_ml_engineer')
    setActiveTab('roadmap')
    setDiagSkillId('')
    setDiagnosticHistory([])
    setReadinessHistory([])
    setResumeOptimizer(null)
    setReadinessHistory([])
    setIsBusy(false)
    setErrorBanner('')
    setActiveView('home')
  }

  const handleAuthenticated = (nextSession) => {
    clearDashboardState()
    setSession(nextSession)
    setShowAuth(false)
    setUsers(getSavedUsers())
    setActiveView('home')
    setErrorBanner('')
    scrollToTop()
  }

  const handleLogout = () => {
    clearSession()
    setSession(null)
    setShowAuth(false)
    resetWorkspaceState()
    scrollToTop()
  }

  const handleAddUser = () => {
    setErrorBanner('')
    setShowAuth(true)
  }

  const handleCancelAuth = () => {
    setShowAuth(false)
  }

  const clearDashboardState = () => {
    setAnalysis(null)
    setResumeOptimizer(null)
    setDiagSkillId('')
    setDiagnosticHistory([])
    setReadinessHistory([])
    setRawText('')
    setActiveTab('roadmap')
  }

  const handleSwitchUser = (email) => {
    const nextUser = continueAs(email)
    if (!nextUser) return
    clearDashboardState()
    setSession(nextUser)
    setShowAuth(false)
    setUsers(getSavedUsers())
    setActiveView('home')
    setErrorBanner('')
    scrollToTop()
  }

  const handleManageProfiles = () => {
    setProfileIntent(null)
    setActiveView('profiles')
    scrollToTop()
  }

  const handleCreateProfileClick = () => {
    setErrorBanner('')
    setProfileIntent('create')
    setActiveView('profiles')
    scrollToTop()
  }

  const handleCreateProfile = async (payload) => {
    setErrorBanner('')
    const created = await createUserProfile(payload)
    setUsers(getSavedUsers())
    clearDashboardState()
    setSession(created)
    setShowAuth(false)
    setActiveView('studio')
    setActiveTab('roadmap')
    scrollToTop()
    return created
  }

  const handleUpdateProfile = async (user, patch) => {
    setErrorBanner('')
    const updated = await updateUserProfile(user, patch)
    setUsers(getSavedUsers())
    const isActive =
      session?.email === user?.email || session?.email === updated?.email
    if (isActive) {
      setActiveUser(updated.email)
      const emailChanged = updated.email !== session?.email
      setSession((prev) => (prev ? { ...prev, ...updated, email: updated.email } : prev))
      if (!emailChanged && patch.targetRole && patch.targetRole !== targetRole) {
        setTargetRole(patch.targetRole)
        if (analysis) await handleRoleSwitch(patch.targetRole)
      }
    }
    return updated
  }

  const handleDeleteProfile = async (user) => {
    setErrorBanner('')
    await deleteUserProfile(user)
    const remaining = getSavedUsers()
    setUsers(remaining)
    if (session?.email === user?.email) {
      const nextUser = remaining.find((entry) => entry.email !== user.email)
      if (nextUser) handleSwitchUser(nextUser.email)
      else handleLogout()
    }
    return true
  }

  const handleSelectPersona = async (persona) => {
    setIsBusy(true)
    setErrorBanner('')
    setActivePersonaId(persona.id)
    setRawText(persona.raw_text)
    setTargetRole(persona.recommended_target_role)
    setDiagnosticHistory([])
    try {
      const res = await skillBridgeApi.ingestProfile({
        persona_id: persona.id,
        target_role: persona.recommended_target_role,
      })
      setAnalysis(res)
      const topGap = res.skill_gaps.find((gap) => gap.gap > 0)
      if (topGap) setDiagSkillId(topGap.skill_id)
      saveSnapshot(res, {
        personaId: persona.id,
        activePersonaId: persona.id,
        rawText: persona.raw_text,
        diagnosticHistory: [],
      })
    } catch (err) {
      setErrorBanner(extractErrorMessage(err))
    } finally {
      setIsBusy(false)
    }
  }

  const handleAnalyzeCustomText = async () => {
    setIsBusy(true)
    setErrorBanner('')
    setActivePersonaId(null)
    setDiagnosticHistory([])
    try {
      const res = await skillBridgeApi.ingestProfile({
        raw_text: rawText,
        target_role: targetRole,
      })
      setAnalysis(res)
      const topGap = res.skill_gaps.find((gap) => gap.gap > 0)
      if (topGap) setDiagSkillId(topGap.skill_id)
      saveSnapshot(res, {
        personaId: null,
        activePersonaId: null,
        rawText,
        diagnosticHistory: [],
      })
    } catch (err) {
      setErrorBanner(extractErrorMessage(err))
    } finally {
      setIsBusy(false)
    }
  }

  const handleRoleSwitch = async (nextRoleId) => {
    if (nextRoleId === targetRole) return
    setTargetRole(nextRoleId)
    if (!analysis) return
    setIsBusy(true)
    setErrorBanner('')
    try {
      const res = await skillBridgeApi.recalculateRoadmap({
        skills: analysis.extracted_skills,
        target_role: nextRoleId,
        profile_label: analysis.profile_label,
        persona_id: analysis.persona_id,
      })
      setAnalysis(res)
      const topGap = res.skill_gaps.find((gap) => gap.gap > 0)
      if (topGap) setDiagSkillId(topGap.skill_id)
      saveSnapshot(res, { diagnosticHistory })
    } catch (err) {
      setErrorBanner(extractErrorMessage(err))
    } finally {
      setIsBusy(false)
    }
  }

  const handleJumpToDiagnostic = (skillId) => {
    setDiagSkillId(skillId)
    setActiveView('studio')
    setActiveTab('diagnostic')
  }

  /** Persist the latest resume screening + accepted rewrites under the active user. */
  const handlePersistResume = (payload) => {
    setResumeOptimizer(payload)
    if (!session?.email) return
    updateUserState(session.email, {
      resumeOptimizer: payload,
      lastResume: payload
        ? {
            id: payload.resumeId || null,
            filename: payload.fileName || '',
            targetRole: payload.targetRole || targetRole,
            uploadedAt: payload.updatedAt || new Date().toISOString(),
          }
        : null,
    })
    setUsers(getSavedUsers())
  }

  const handleRemoveResume = async () => {
    if (!session?.email) return
    try {
      if (session.id && !String(session.id).startsWith('local-')) {
        await skillBridgeApi.deleteAllUserResumes(session.id)
      }
    } catch (err) {
      setErrorBanner(extractErrorMessage(err))
    }
    setResumeOptimizer(null)
    const saved = updateUserState(session.email, {
      resumeOptimizer: null,
      lastResume: null,
    })
    if (saved) {
      setSession((prev) => (prev ? { ...prev, resumeOptimizer: null, lastResume: null } : prev))
    }
    setUsers(getSavedUsers())
  }

  const handleEvaluationApplied = (evalRes) => {
    const nextHistory = [
      {
        question_id: evalRes.question_id,
        skill_id: evalRes.skill_id,
        skill_name: evalRes.skill_name,
        answer_score: evalRes.answer_score,
        previous_score: evalRes.previous_score,
        new_score: evalRes.new_score,
        previous_readiness: evalRes.previous_readiness,
        new_readiness: evalRes.new_readiness,
        readiness_delta: evalRes.readiness_delta,
      },
      ...diagnosticHistory,
    ]
    setAnalysis(evalRes.updated_analysis)
    setDiagnosticHistory(nextHistory)
    setDiagSkillId(evalRes.skill_id)
    saveSnapshot(evalRes.updated_analysis, { diagnosticHistory: nextHistory })
  }

  const triggerExportDownload = async (format, preloaded = null) => {
    if (!analysis) return
    try {
      const payload =
        preloaded ||
        (await skillBridgeApi.exportPlan({
          profile_label: session?.name || analysis.profile_label,
          target_role: analysis.target_role.role_id,
          skills: analysis.extracted_skills,
          diagnostic_history: diagnosticHistory,
        }))

      if (format === 'md') {
        saveBlobFile(`${payload.filename_base}.md`, payload.markdown, 'text/markdown;charset=utf-8')
      } else {
        saveBlobFile(
          `${payload.filename_base}.json`,
          JSON.stringify(payload.json_payload, null, 2),
          'application/json;charset=utf-8',
        )
      }
    } catch (err) {
      setErrorBanner(extractErrorMessage(err))
    }
  }

  const handleViewChange = (view) => {
    setActiveView(view)
    scrollToTop()
  }

  const handleLaunchStudio = () => {
    setActiveView('studio')
    setActiveTab('roadmap')
    scrollToTop()
  }

  const handleNavigate = (tabId) => {
    setActiveView('studio')
    setActiveTab(tabId)
    scrollToTop()
  }

  const handleTryDemo = () => {
    // Custom profiles never inherit demo evidence: switch to a preserved demo account instead.
    if (!session?.demo) {
      const demoUser = users.find((entry) => entry.demo)
      if (demoUser) {
        handleSwitchUser(demoUser.email)
        setActiveView('studio')
        setActiveTab('roadmap')
        return
      }
    }
    if (!personas.length) {
      handleLaunchStudio()
      return
    }
    const currentIndex = personas.findIndex((persona) => persona.id === activePersonaId)
    const nextPersona = personas[(currentIndex + 1) % personas.length] || personas[0]
    setActiveView('studio')
    setActiveTab('roadmap')
    scrollToTop()
    handleSelectPersona(nextPersona)
  }

  if (!session || showAuth) {
    return (
      <AuthPage
        onAuthenticated={handleAuthenticated}
        savedUsers={users}
        onQuickContinue={handleSwitchUser}
        onCancel={session ? handleCancelAuth : undefined}
      />
    )
  }

  const activeRole = roles.find((role) => role.role_id === targetRole)

  return (
    <div className="min-h-screen pb-14">
      <HeaderBar
        health={health}
        roles={roles}
        targetRole={targetRole}
        onSelectRole={handleRoleSwitch}
        onQuickExport={(fmt) => triggerExportDownload(fmt)}
        isBusy={isBusy}
        session={session}
        users={users}
        onSwitchUser={handleSwitchUser}
        onAddUser={handleAddUser}
        onManageProfiles={handleManageProfiles}
        onCreateProfile={handleCreateProfileClick}
        onLogout={handleLogout}
        activeView={activeView}
        onViewChange={handleViewChange}
      />

      <main className="mx-auto max-w-7xl px-4 pt-6 sm:px-6">
        {errorBanner && (
          <div
            role="alert"
            className="mb-6 flex items-start gap-2 rounded-2xl border border-rose-500/35 bg-rose-500/10 px-4 py-3 text-xs text-rose-200"
          >
            <AlertCircle className="mt-0.5 h-3.5 w-3.5 shrink-0" />
            <span>
              <strong className="font-semibold">Error:</strong> {errorBanner}
            </span>
          </div>
        )}

        {activeView === 'profiles' ? (
          <ProfileManager
            users={users}
            session={session}
            roles={roles}
            onCreateProfile={handleCreateProfile}
            onUpdateProfile={handleUpdateProfile}
            onDeleteProfile={handleDeleteProfile}
            onSwitchUser={handleSwitchUser}
            onOpenStudio={handleLaunchStudio}
            initialMode={profileIntent || 'list'}
            onInitialModeConsumed={() => setProfileIntent(null)}
          />
        ) : activeView === 'home' ? (
          <HomePage
            analysis={analysis}
            health={health}
            personas={personas}
            session={session}
            diagnosticHistory={diagnosticHistory}
            readinessHistory={readinessHistory}
            isBusy={isBusy}
            onLaunchStudio={handleLaunchStudio}
            onTryDemo={handleTryDemo}
            onNavigate={handleNavigate}
            onCreateProfile={handleCreateProfileClick}
          />
        ) : (
          <div className="space-y-6">
            {/* Studio header */}
            <div className="flex flex-col gap-4 sm:flex-row sm:items-end sm:justify-between">
              <div>
                <span className="eyebrow">Readiness Studio</span>
                <h2 className="mt-2 text-2xl font-bold tracking-tight text-white sm:text-3xl">
                  Career Readiness Command Center
                </h2>
                <p className="mt-1 max-w-2xl text-sm text-slate-400">
                  Welcome back, <span className="font-medium text-slate-200">{session.name}</span>.
                  Active target:{' '}
                  <span className="font-medium text-cyan-200">
                    {activeRole?.title || 'Select a role'}
                  </span>
                  {activeRole?.domain_track ? (
                    <span className="text-slate-500"> · {activeRole.domain_track}</span>
                  ) : null}
                </p>
              </div>
              <div className="flex flex-wrap items-center gap-2">
                <button
                  type="button"
                  onClick={() => handleViewChange('home')}
                  className="btn btn-ghost btn-sm"
                >
                  <Home className="h-3.5 w-3.5" />
                  Home Overview
                </button>
                <button
                  type="button"
                  onClick={() => triggerExportDownload('md')}
                  disabled={!analysis || isBusy}
                  className="btn btn-secondary btn-sm"
                >
                  <Download className="h-3.5 w-3.5" />
                  Download Brief
                </button>
              </div>
            </div>

            <ProfileIngestPanel
              personas={personas}
              activePersonaId={activePersonaId}
              rawText={rawText}
              onChangeRawText={setRawText}
              onSelectPersona={handleSelectPersona}
              onAnalyzeText={handleAnalyzeCustomText}
              extractedSkills={analysis?.extracted_skills || []}
              extractionNotes={analysis?.extraction_notes || ''}
              engineMode={analysis?.engine_mode || ''}
              skillCount={health?.skills_count}
              roleCount={health?.roles_count}
              isBusy={isBusy}
              session={session}
              roles={roles}
              onCreateProfile={handleCreateProfileClick}
              onManageProfiles={handleManageProfiles}
            />

            <KpiStrip analysis={analysis} onJumpToDiagnostic={handleJumpToDiagnostic} />

            {/* Studio navigation */}
            <div className="flex flex-wrap items-center gap-2 rounded-2xl border border-slate-800/70 bg-slate-950/40 p-2">
              {TABS.map((tab) => {
                const Icon = tab.icon
                const active = activeTab === tab.id
                return (
                  <button
                    key={tab.id}
                    type="button"
                    onClick={() => setActiveTab(tab.id)}
                    className={`nav-tab flex-1 justify-center sm:flex-none ${
                      active ? 'nav-tab-active' : ''
                    }`}
                    aria-current={active ? 'page' : undefined}
                  >
                    <Icon className="h-3.5 w-3.5" />
                    <span className="hidden sm:inline">{tab.label}</span>
                    <span className="sm:hidden">{tab.shortLabel}</span>
                    {tab.id === 'diagnostic' && diagnosticHistory.length > 0 && (
                      <span className="pill pill-emerald ml-0.5 px-1.5 py-0 text-[10px]">
                        {diagnosticHistory.length}
                      </span>
                    )}
                  </button>
                )
              })}
            </div>

            {!analysis ? (
              <div className="glass-card flex flex-col items-center justify-center px-6 py-16 text-center">
                <div className="flex h-12 w-12 items-center justify-center rounded-2xl border border-cyan-400/20 bg-cyan-400/10">
                  {isBusy ? (
                    <Loader2 className="h-5 w-5 animate-spin text-cyan-300" />
                  ) : (
                    <Sparkles className="h-5 w-5 text-cyan-300" />
                  )}
                </div>
                <h3 className="mt-4 text-lg font-semibold text-white">
                  {isBusy
                    ? 'Building your readiness profile…'
                    : session?.demo
                      ? 'Your demo workspace is ready'
                      : 'Add your evidence to begin'}
                </h3>
                <p className="mt-1 max-w-md text-sm text-slate-400">
                  {session?.demo
                    ? 'Select a demo persona or paste resume/project evidence above, then run extraction to generate your ROI roadmap.'
                    : 'Upload your resume or paste project evidence above. Your skills, diagnostics, roadmap, and exports stay private to this profile.'}
                </p>
                {!isBusy && (
                  <div className="mt-5 flex flex-wrap items-center justify-center gap-2">
                    <button
                      type="button"
                      onClick={() => setActiveTab('resume')}
                      className="btn btn-primary"
                    >
                      <ScanLine className="h-4 w-4" />
                      Upload My Resume
                      <ArrowRight className="h-4 w-4" />
                    </button>
                    {session?.demo ? (
                      <button type="button" onClick={handleTryDemo} className="btn btn-ghost">
                        <LayoutDashboard className="h-4 w-4" />
                        Load a demo persona
                      </button>
                    ) : (
                      <button
                        type="button"
                        onClick={handleManageProfiles}
                        className="btn btn-ghost"
                      >
                        <LayoutDashboard className="h-4 w-4" />
                        Manage Profiles
                      </button>
                    )}
                  </div>
                )}
              </div>
            ) : (
              <>
                {activeTab === 'roadmap' && (
                  <SkillMatrixRoadmap analysis={analysis} onStartDiagnostic={handleJumpToDiagnostic} />
                )}

                {activeTab === 'resume' && (
                  <ResumeOptimizerPanel
                    roles={roles}
                    targetRole={targetRole}
                    onSelectRole={handleRoleSwitch}
                    saved={resumeOptimizer}
                    onPersist={handlePersistResume}
                    onSendToDiagnostic={handleJumpToDiagnostic}
                    userId={
                      session.id && !String(session.id).startsWith('local-')
                        ? session.id
                        : null
                    }
                    onRemoveResume={handleRemoveResume}
                  />
                )}

                {activeTab === 'diagnostic' && (
                  <AdaptiveDiagnosticLab
                    analysis={analysis}
                    selectedSkillId={diagSkillId}
                    onSelectSkillId={setDiagSkillId}
                    onEvaluationApplied={handleEvaluationApplied}
                    diagnosticHistory={diagnosticHistory}
                  />
                )}

                {activeTab === 'pivot' && (
                  <CareerPivotSimulator
                    analysis={analysis}
                    onPivotToRole={(roleId) => {
                      handleRoleSwitch(roleId)
                      setActiveTab('roadmap')
                    }}
                    isBusy={isBusy}
                  />
                )}

                {activeTab === 'export' && (
                  <ExportBriefTab
                    analysis={analysis}
                    diagnosticHistory={diagnosticHistory}
                    onTriggerDownload={triggerExportDownload}
                  />
                )}
              </>
            )}
          </div>
        )}
      </main>
    </div>
  )
}
