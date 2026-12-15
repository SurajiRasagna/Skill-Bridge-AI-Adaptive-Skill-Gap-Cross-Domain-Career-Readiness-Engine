import React from 'react'
import {
  Activity,
  ArrowRight,
  ArrowUpRight,
  BarChart3,
  BrainCircuit,
  CheckCircle2,
  Clock3,
  FileText,
  Gauge,
  Layers,
  Loader2,
  PlayCircle,
  Route,
  ScanText,
  ShieldCheck,
  Sparkles,
  Target,
  TrendingUp,
  Users,
  UserPlus,
  Zap,
} from 'lucide-react'

const DEMO_GAPS = [
  {
    skill_id: 'llm_rag_systems',
    skill_name: 'LLM & RAG Systems',
    current_score: 46,
    target_score: 80,
    est_hours: 18,
    expected_readiness_lift: 12.4,
  },
  {
    skill_id: 'mlops_deployment',
    skill_name: 'MLOps Deployment',
    current_score: 52,
    target_score: 75,
    est_hours: 12,
    expected_readiness_lift: 8.1,
  },
  {
    skill_id: 'system_design_caching',
    skill_name: 'System Design & Caching',
    current_score: 48,
    target_score: 65,
    est_hours: 9,
    expected_readiness_lift: 6.2,
  },
]

const ACCENTS = {
  indigo: {
    tile: 'border-indigo-400/25 bg-indigo-500/10 text-indigo-300',
    bar: 'from-indigo-500 to-cyan-400',
  },
  cyan: {
    tile: 'border-cyan-400/25 bg-cyan-500/10 text-cyan-300',
    bar: 'from-cyan-500 to-sky-400',
  },
  emerald: {
    tile: 'border-emerald-400/25 bg-emerald-500/10 text-emerald-300',
    bar: 'from-emerald-500 to-teal-400',
  },
}

function Metr({ label, value, hint }) {
  return (
    <div className="rounded-xl border border-slate-700/40 bg-slate-950/40 px-3 py-2.5">
      <div className="text-lg font-bold tracking-tight text-white">{value}</div>
      <div className="mt-0.5 text-[10px] font-semibold uppercase tracking-wider text-slate-500">
        {label}
      </div>
      {hint && <div className="mt-0.5 text-[10px] text-slate-500">{hint}</div>}
    </div>
  )
}

function ReadinessRing({ value }) {
  const safeValue = Math.min(100, Math.max(0, Number(value) || 0))
  const radius = 74
  const circumference = 2 * Math.PI * radius
  const offset = circumference - (safeValue / 100) * circumference

  return (
    <div className="relative h-48 w-48 shrink-0 sm:h-52 sm:w-52">
      <div className="absolute inset-6 rounded-full bg-cyan-400/5 blur-2xl" />
      <svg viewBox="0 0 180 180" className="relative h-full w-full -rotate-90">
        <defs>
          <linearGradient id="readiness-ring" x1="0%" y1="0%" x2="100%" y2="100%">
            <stop offset="0%" stopColor="#4F46E5" />
            <stop offset="55%" stopColor="#06B6D4" />
            <stop offset="100%" stopColor="#10B981" />
          </linearGradient>
        </defs>
        <circle cx="90" cy="90" r={radius} fill="none" stroke="rgba(30, 41, 59, 0.9)" strokeWidth="10" />
        <circle
          cx="90"
          cy="90"
          r={radius}
          fill="none"
          stroke="url(#readiness-ring)"
          strokeWidth="10"
          strokeLinecap="round"
          strokeDasharray={circumference}
          strokeDashoffset={offset}
          className="transition-all duration-1000"
        />
      </svg>
      <div className="absolute inset-0 flex flex-col items-center justify-center text-center">
        <span className="text-[10px] font-semibold uppercase tracking-[0.22em] text-slate-400">
          Readiness
        </span>
        <span className="mt-1 text-4xl font-bold tracking-tight text-white">
          {safeValue.toFixed(1)}%
        </span>
        <span className="mt-1.5 pill pill-cyan">Live score</span>
      </div>
    </div>
  )
}

export default function HomePage({
  analysis,
  health,
  personas,
  session,
  diagnosticHistory = [],
  readinessHistory = [],
  isBusy,
  onLaunchStudio,
  onTryDemo,
  onNavigate,
  onCreateProfile,
}) {
  const readiness = analysis?.readiness_percent ?? 78.4
  const tier = analysis?.readiness_tier ?? 'Near-Ready'
  const targetTitle = analysis?.target_role?.title ?? 'AI / ML Engineer'
  const targetTrack = analysis?.target_role?.domain_track ?? 'Data & AI'
  const topGaps = analysis
    ? (analysis.skill_gaps || []).filter((gap) => gap.gap > 0).slice(0, 3)
    : DEMO_GAPS
  const totalHours = analysis?.total_est_hours ?? 39
  const skillsAtTarget = analysis?.skills_at_target ?? 6
  const totalRequired = analysis?.total_required_skills ?? 10
  const engineMode = (analysis?.engine_mode || 'tfidf_hybrid').replaceAll('_', ' ')
  const skillCount = health?.skills_count ?? 27
  const roleCount = health?.roles_count ?? 11
  const personaCount = personas?.length ?? 7
  const diagnosticsCount = health?.diagnostics_count ?? skillCount * 3
  const trackCount = health?.domain_tracks_count ?? 6
  const firstName = (session?.name || 'there').split(' ')[0]
  const recentHistory = (readinessHistory || []).slice(-8)
  const bridges = analysis?.transferable_strengths || []

  const pillars = [
    {
      icon: ScanText,
      accent: 'indigo',
      step: '01',
      title: 'Semantic Skill Evidence Extraction',
      copy: 'Turn resume bullets and project notes into canonical, proof-backed skill scores with verbatim evidence snippets.',
      metric: 'TF-IDF + LLM hybrid',
      tab: 'roadmap',
    },
    {
      icon: Route,
      accent: 'cyan',
      step: '02',
      title: 'ROI-Ranked Gap Roadmap',
      copy: 'Every gap is weighted by role importance and sequenced by readiness lift per study hour so effort goes where it compounds.',
      metric: '(gap × weight) / est. hours',
      tab: 'roadmap',
    },
    {
      icon: BrainCircuit,
      accent: 'emerald',
      step: '03',
      title: 'Live Elo Adaptive Diagnostics',
      copy: 'Rubric-graded answers recalibrate mastery with Elo and Bayesian updates, instantly moving role readiness.',
      metric: 'Rubric + Bayesian update',
      tab: 'diagnostic',
    },
  ]

  return (
    <div className="space-y-12 pb-8">
      {/* Hero */}
      <section className="relative">
        <div className="pointer-events-none absolute -left-24 top-0 h-72 w-72 rounded-full bg-indigo-600/20 blur-[100px]" />
        <div className="pointer-events-none absolute right-0 top-20 h-64 w-64 rounded-full bg-cyan-500/15 blur-[100px]" />

        <div className="relative grid items-center gap-10 lg:grid-cols-[1.08fr_0.92fr]">
          <div className="animate-fade-up">
            <div className="flex flex-wrap items-center gap-2">
              <span className="pill pill-cyan">
                <Sparkles className="h-3 w-3" />
                Executive career intelligence
              </span>
              <span className="pill pill-slate">
                <span
                  className={`h-1.5 w-1.5 rounded-full ${
                    health?.status === 'ok' ? 'animate-pulse-glow bg-emerald-400' : 'bg-amber-400'
                  }`}
                />
                {health?.status === 'ok' ? 'Engine online' : 'Connecting to engine'}
              </span>
            </div>

            <h1 className="mt-5 text-balance text-4xl font-bold leading-[1.05] tracking-tight text-white sm:text-5xl xl:text-6xl">
              Turn unstructured experience into a{' '}
              <span className="gradient-text">verified, ROI-ranked career roadmap.</span>
            </h1>

            <p className="mt-5 max-w-xl text-sm leading-relaxed text-slate-400 sm:text-base">
              SkillBridge AI extracts what you can actually prove, benchmarks it against weighted
              role matrices, and verifies mastery with adaptive diagnostics — so every study hour
              moves you measurably closer to the role you want.
            </p>

            <div className="mt-7 flex flex-col gap-3 sm:flex-row sm:flex-wrap sm:items-center">
              <button type="button" onClick={onLaunchStudio} className="btn btn-primary btn-lg">
                Launch Readiness Studio
                <ArrowRight className="h-4 w-4" />
              </button>
              <button type="button" onClick={onCreateProfile} className="btn btn-secondary btn-lg">
                <UserPlus className="h-4 w-4" />
                Create New Profile
              </button>
              <button
                type="button"
                onClick={onTryDemo}
                disabled={isBusy}
                className="btn btn-ghost btn-lg"
              >
                {isBusy ? (
                  <Loader2 className="h-4 w-4 animate-spin" />
                ) : (
                  <PlayCircle className="h-4 w-4" />
                )}
                Try Demo Persona
              </button>
            </div>

            <div className="mt-8 grid grid-cols-2 gap-3 sm:grid-cols-4">
              <Metr label="Canonical skills" value={skillCount} />
              <Metr label="Role matrices" value={roleCount} />
              <Metr label="Diagnostics" value={diagnosticsCount} />
              <Metr label="Domain tracks" value={trackCount} hint="Cross-domain pivots" />
            </div>
          </div>

          {/* Live preview card */}
          <div className="relative animate-fade-up anim-delay-1">
            <div className="absolute -right-3 -top-3 z-10 hidden animate-float sm:block">
              <div className="rounded-xl border border-emerald-400/30 bg-emerald-500/10 px-3 py-1.5 text-[11px] font-semibold text-emerald-200 shadow-glow-emerald backdrop-blur">
                <span className="inline-flex items-center gap-1.5">
                  <Activity className="h-3 w-3" />
                  Live mastery update
                </span>
              </div>
            </div>

            <div className="glass-card overflow-hidden">
              <div className="h-1 w-full bg-brand-gradient" />
              <div className="p-5 sm:p-6">
                <div className="flex items-center justify-between gap-3">
                  <div>
                    <p className="text-xs font-semibold uppercase tracking-wider text-slate-400">
                      Live readiness preview
                    </p>
                    <p className="mt-1 text-sm font-semibold text-white">{targetTitle}</p>
                  </div>
                  <span className={`pill ${readiness >= 70 ? 'pill-emerald' : 'pill-cyan'}`}>
                    {tier}
                  </span>
                </div>

                <div className="mt-4 flex flex-col items-center gap-5 sm:flex-row sm:items-center sm:justify-between">
                  <ReadinessRing value={readiness} />
                  <div className="w-full space-y-3 sm:max-w-[11rem]">
                    <div className="glass-inset px-3 py-2.5">
                      <div className="flex items-center gap-1.5 text-[10px] font-semibold uppercase tracking-wider text-slate-500">
                        <CheckCircle2 className="h-3 w-3 text-emerald-400" />
                        Skills at target
                      </div>
                      <div className="mt-1 text-lg font-bold text-white">
                        {skillsAtTarget}
                        <span className="text-xs font-medium text-slate-400"> / {totalRequired}</span>
                      </div>
                    </div>
                    <div className="glass-inset px-3 py-2.5">
                      <div className="flex items-center gap-1.5 text-[10px] font-semibold uppercase tracking-wider text-slate-500">
                        <Clock3 className="h-3 w-3 text-amber-400" />
                        Gap effort
                      </div>
                      <div className="mt-1 text-lg font-bold text-white">
                        {totalHours}
                        <span className="text-xs font-medium text-slate-400"> hrs</span>
                      </div>
                    </div>
                  </div>
                </div>

                <div className="mt-5">
                  <div className="mb-2 flex items-center justify-between">
                    <span className="text-[11px] font-semibold uppercase tracking-wider text-slate-400">
                      Highest-ROI gaps
                    </span>
                    <span className="text-[10px] text-slate-500">ranked by lift / hour</span>
                  </div>
                  <div className="space-y-2.5">
                    {topGaps.length > 0 ? (
                      topGaps.map((gap) => {
                        const pct = Math.min(
                          100,
                          Math.round((Number(gap.current_score) / Number(gap.target_score || 1)) * 100),
                        )
                        return (
                          <div key={gap.skill_id} className="rounded-xl border border-slate-700/40 bg-slate-950/45 px-3 py-2">
                            <div className="flex items-center justify-between gap-2">
                              <span className="truncate text-xs font-semibold text-slate-100">
                                {gap.skill_name}
                              </span>
                              <span className="shrink-0 text-[10px] font-semibold text-emerald-300">
                                +{gap.expected_readiness_lift}% lift
                              </span>
                            </div>
                            <div className="mt-1.5 flex items-center gap-2">
                              <div className="progress-track h-1.5 flex-1">
                                <div
                                  className="progress-fill progress-fill-primary"
                                  style={{ width: `${pct}%` }}
                                />
                              </div>
                              <span className="w-16 shrink-0 text-right font-mono text-[10px] text-slate-400">
                                {gap.current_score} → {gap.target_score}
                              </span>
                            </div>
                          </div>
                        )
                      })
                    ) : (
                      <div className="rounded-xl border border-emerald-500/25 bg-emerald-500/10 px-3 py-2 text-xs text-emerald-200">
                        All role targets met. Try a career pivot to find a new frontier.
                      </div>
                    )}
                  </div>
                </div>

                <div className="mt-4 flex flex-wrap items-center justify-between gap-2 border-t border-slate-700/40 pt-3 text-[10px] text-slate-500">
                  <span className="inline-flex items-center gap-1.5">
                    <Zap className="h-3 w-3 text-cyan-400" />
                    {engineMode}
                  </span>
                  <span className="inline-flex items-center gap-1.5">
                    <Users className="h-3 w-3 text-indigo-400" />
                    {personaCount} demo personas
                  </span>
                </div>
              </div>
            </div>
          </div>
        </div>
      </section>

      {/* Pillars */}
      <section>
        <div className="mb-5 flex flex-col gap-2 sm:flex-row sm:items-end sm:justify-between">
          <div>
            <span className="eyebrow">The operating system</span>
            <h2 className="mt-2 text-2xl font-bold tracking-tight text-white sm:text-3xl">
              Three pillars, one compounding loop
            </h2>
          </div>
          <p className="max-w-md text-xs leading-relaxed text-slate-400 sm:text-right">
            Evidence extraction feeds the ROI roadmap. Diagnostics verify mastery. Every verified
            gain recalculates the plan.
          </p>
        </div>

        <div className="grid grid-cols-1 gap-4 md:grid-cols-3">
          {pillars.map((pillar, index) => {
            const Icon = pillar.icon
            const accent = ACCENTS[pillar.accent]
            return (
              <button
                key={pillar.title}
                type="button"
                onClick={() => onNavigate(pillar.tab)}
                className={`glass-card glass-card-hover group animate-fade-up p-6 text-left ${
                  index === 1 ? 'anim-delay-1' : index === 2 ? 'anim-delay-2' : ''
                }`}
              >
                <div className="flex items-start justify-between">
                  <div className={`flex h-11 w-11 items-center justify-center rounded-xl border ${accent.tile}`}>
                    <Icon className="h-5 w-5" />
                  </div>
                  <span className="font-mono text-xs font-semibold text-slate-600">{pillar.step}</span>
                </div>
                <h3 className="mt-5 text-base font-bold leading-snug text-white">{pillar.title}</h3>
                <p className="mt-2 text-xs leading-relaxed text-slate-400">{pillar.copy}</p>
                <div className="mt-5 flex items-center justify-between border-t border-slate-700/40 pt-4">
                  <span className="text-[10px] font-semibold uppercase tracking-wider text-slate-500">
                    {pillar.metric}
                  </span>
                  <span className="inline-flex items-center gap-1 text-xs font-semibold text-cyan-300 transition group-hover:text-cyan-200">
                    Explore
                    <ArrowUpRight className="h-3.5 w-3.5 transition group-hover:translate-x-0.5 group-hover:-translate-y-0.5" />
                  </span>
                </div>
              </button>
            )
          })}
        </div>
      </section>

      {/* Workspace snapshot */}
      <section className="glass-card overflow-hidden animate-fade-up anim-delay-2">
        <div className="grid gap-6 p-6 sm:p-7 lg:grid-cols-[1.15fr_0.85fr] lg:items-center">
          <div>
            <span className="eyebrow">Your workspace</span>
            <h2 className="mt-2 text-2xl font-bold tracking-tight text-white">
              Welcome back, {firstName}.
            </h2>
            <p className="mt-2 max-w-xl text-sm leading-relaxed text-slate-400">
              Your active profile is benchmarked against the{' '}
              <span className="font-medium text-slate-200">{targetTitle}</span> matrix in the{' '}
              <span className="font-medium text-cyan-200">{targetTrack}</span> track. Open the
              studio to refine evidence, run diagnostics, simulate pivots, or export an executive
              brief.
            </p>

            <div className="mt-3 flex flex-wrap items-center gap-1.5">
              <span className="pill pill-indigo">{session?.email || 'local workspace'}</span>
              <span className="pill pill-cyan">{targetTrack}</span>
              {session?.demo && <span className="pill pill-amber">Demo profile</span>}
              {health?.domain_tracks_count ? (
                <span className="pill pill-slate">{health.domain_tracks_count} tracks live</span>
              ) : null}
            </div>

            <div className="mt-5 grid grid-cols-2 gap-3 sm:grid-cols-4">
              <Metr label="Readiness" value={`${readiness}%`} />
              <Metr label="Skills met" value={`${skillsAtTarget}/${totalRequired}`} />
              <Metr label="Gap hours" value={totalHours} />
              <Metr label="Diagnostics run" value={diagnosticHistory.length} />
            </div>

            {recentHistory.length > 1 && (
              <div className="mt-4 rounded-xl border border-slate-700/40 bg-slate-950/40 p-3">
                <div className="mb-2 flex items-center justify-between">
                  <span className="text-[10px] font-semibold uppercase tracking-wider text-slate-500">
                    Readiness history
                  </span>
                  <span className="text-[10px] text-slate-500">
                    {recentHistory.length} snapshots
                  </span>
                </div>
                <div className="flex h-14 items-end gap-1.5">
                  {recentHistory.map((point, idx) => {
                    const height = Math.max(8, Math.min(100, Number(point.readiness) || 0))
                    return (
                      <div
                        key={`${point.at || idx}-${idx}`}
                        className="flex-1 rounded-t bg-gradient-to-t from-indigo-600/70 to-cyan-400/90"
                        style={{ height: `${height}%` }}
                        title={`${point.roleTitle || point.roleId || 'Role'} · ${
                          point.readiness
                        }%`}
                      />
                    )
                  })}
                </div>
              </div>
            )}

            {bridges.length > 0 && (
              <div className="mt-4 rounded-xl border border-amber-400/20 bg-amber-400/5 p-3">
                <span className="flex items-center gap-1 text-[10px] font-semibold uppercase tracking-wider text-amber-200/90">
                  <Zap className="h-3 w-3" />
                  Transferable strengths feeding this pivot
                </span>
                <div className="mt-1.5 flex flex-wrap gap-1.5">
                  {bridges.map((bridge) => (
                    <span key={bridge.skill_id} className="pill pill-amber px-2 py-0.5 text-[10px]">
                      {bridge.skill_name} {bridge.current_score}%
                    </span>
                  ))}
                </div>
              </div>
            )}
          </div>

          <div className="flex flex-col gap-2.5">
            <button type="button" onClick={onLaunchStudio} className="btn btn-primary w-full justify-between">
              <span className="inline-flex items-center gap-2">
                <BarChart3 className="h-4 w-4" />
                Open Readiness Studio
              </span>
              <ArrowRight className="h-4 w-4" />
            </button>
            <button
              type="button"
              onClick={() => onNavigate('diagnostic')}
              className="btn btn-ghost w-full justify-between"
            >
              <span className="inline-flex items-center gap-2">
                <BrainCircuit className="h-4 w-4 text-cyan-300" />
                Run Adaptive Diagnostic
              </span>
              <ArrowRight className="h-4 w-4" />
            </button>
            <button
              type="button"
              onClick={() => onNavigate('export')}
              className="btn btn-ghost w-full justify-between"
            >
              <span className="inline-flex items-center gap-2">
                <FileText className="h-4 w-4 text-indigo-300" />
                Export Career Brief
              </span>
              <ArrowRight className="h-4 w-4" />
            </button>
          </div>
        </div>

        <div className="flex flex-wrap items-center gap-x-5 gap-y-2 border-t border-slate-700/40 bg-slate-950/30 px-6 py-3 text-[10px] text-slate-500 sm:px-7">
          <span className="inline-flex items-center gap-1.5">
            <ShieldCheck className="h-3.5 w-3.5 text-emerald-400" />
            FastAPI connected · 11 routes
          </span>
          <span className="inline-flex items-center gap-1.5">
            <Layers className="h-3.5 w-3.5 text-indigo-400" />
            Deterministic fallback ready
          </span>
          <span className="inline-flex items-center gap-1.5">
            <TrendingUp className="h-3.5 w-3.5 text-cyan-400" />
            Live Elo + Bayesian recalibration
          </span>
          <span className="ml-auto inline-flex items-center gap-1.5">
            <Gauge className="h-3.5 w-3.5 text-slate-400" />
            {engineMode}
          </span>
        </div>
      </section>
    </div>
  )
}
