import React from 'react'
import {
  Bar,
  BarChart,
  CartesianGrid,
  Legend,
  PolarAngleAxis,
  PolarGrid,
  PolarRadiusAxis,
  Radar,
  RadarChart,
  ResponsiveContainer,
  Tooltip,
  XAxis,
  YAxis,
} from 'recharts'
import {
  ArrowUpRight,
  BookOpen,
  BrainCircuit,
  CheckCircle2,
  Compass,
  Sparkles,
  Target,
  TrendingUp,
  Zap,
} from 'lucide-react'

const TIER_STYLES = {
  'High ROI': 'pill pill-cyan',
  'Core Blocker': 'pill pill-amber',
  Polish: 'pill pill-indigo',
  'Target Met': 'pill pill-emerald',
}

const TOOLTIP_STYLE = {
  backgroundColor: '#0B1120',
  borderColor: '#334155',
  borderRadius: '0.75rem',
  fontSize: '12px',
  color: '#E2E8F0',
}

export default function SkillMatrixRoadmap({ analysis, onStartDiagnostic }) {
  if (!analysis) return null

  const radarData = analysis.skill_gaps.map((gap) => ({
    skill: gap.skill_name.length > 16 ? `${gap.skill_name.slice(0, 15)}…` : gap.skill_name,
    fullName: gap.skill_name,
    Current: Math.round(gap.current_score),
    Target: Math.round(gap.target_score),
  }))

  const roiBarData = analysis.skill_gaps
    .filter((gap) => gap.gap > 0)
    .slice(0, 7)
    .map((gap) => ({
      name: gap.skill_name.length > 18 ? `${gap.skill_name.slice(0, 17)}…` : gap.skill_name,
      roi: gap.roi_priority,
      lift: gap.expected_readiness_lift,
      hours: gap.est_hours,
    }))

  return (
    <div className="space-y-6">
      {/* Charts row */}
      <div className="grid grid-cols-1 gap-5 lg:grid-cols-2">
        <div className="glass-card p-5">
          <div className="mb-3 flex items-start justify-between gap-3">
            <div>
              <h3 className="flex items-center gap-2 text-sm font-semibold text-white">
                <Target className="h-4 w-4 text-indigo-300" />
                Role competency radar
              </h3>
              <p className="mt-0.5 text-xs text-slate-400">
                Current extracted mastery vs. {analysis.target_role.title} target threshold
              </p>
            </div>
            <span className="pill pill-indigo">Weighted</span>
          </div>
          <div className="h-72 w-full">
            <ResponsiveContainer width="100%" height="100%">
              <RadarChart cx="50%" cy="50%" outerRadius="72%" data={radarData}>
                <PolarGrid stroke="#334155" />
                <PolarAngleAxis dataKey="skill" tick={{ fill: '#cbd5e1', fontSize: 11 }} />
                <PolarRadiusAxis
                  angle={30}
                  domain={[0, 100]}
                  tick={{ fill: '#64748b', fontSize: 10 }}
                />
                <Radar
                  name="Target score"
                  dataKey="Target"
                  stroke="#4F46E5"
                  fill="#4F46E5"
                  fillOpacity={0.16}
                />
                <Radar
                  name="Current mastery"
                  dataKey="Current"
                  stroke="#06B6D4"
                  fill="#06B6D4"
                  fillOpacity={0.36}
                />
                <Legend wrapperStyle={{ fontSize: '12px', color: '#CBD5E1' }} />
                <Tooltip contentStyle={TOOLTIP_STYLE} />
              </RadarChart>
            </ResponsiveContainer>
          </div>
        </div>

        <div className="glass-card p-5">
          <div className="mb-3 flex items-start justify-between gap-3">
            <div>
              <h3 className="flex items-center gap-2 text-sm font-semibold text-white">
                <Zap className="h-4 w-4 text-cyan-300" />
                ROI priority ranking
              </h3>
              <p className="mt-0.5 text-xs text-slate-400">
                Ranked by{' '}
                <span className="font-mono text-cyan-300">(gap × weight) / est_hours</span>
              </p>
            </div>
            <span className="pill pill-cyan">Top 7</span>
          </div>
          {roiBarData.length === 0 ? (
            <div className="flex h-72 flex-col items-center justify-center gap-2 text-center">
              <CheckCircle2 className="h-6 w-6 text-emerald-400" />
              <p className="text-sm font-semibold text-emerald-300">All targets met</p>
              <p className="text-xs text-slate-400">Every required skill meets its threshold.</p>
            </div>
          ) : (
            <div className="h-72 w-full">
              <ResponsiveContainer width="100%" height="100%">
                <BarChart
                  data={roiBarData}
                  layout="vertical"
                  margin={{ top: 5, right: 20, left: 10, bottom: 5 }}
                >
                  <defs>
                    <linearGradient id="roiBarGradient" x1="0" y1="0" x2="1" y2="0">
                      <stop offset="0%" stopColor="#4F46E5" />
                      <stop offset="100%" stopColor="#06B6D4" />
                    </linearGradient>
                  </defs>
                  <CartesianGrid strokeDasharray="3 3" stroke="#1e293b" horizontal={false} />
                  <XAxis type="number" tick={{ fill: '#94a3b8', fontSize: 11 }} />
                  <YAxis
                    type="category"
                    dataKey="name"
                    width={130}
                    tick={{ fill: '#e2e8f0', fontSize: 11 }}
                  />
                  <Tooltip
                    contentStyle={TOOLTIP_STYLE}
                    formatter={(value, name) => [
                      name === 'roi' ? `${value} ROI` : `${value}% lift`,
                      name === 'roi' ? 'ROI priority' : 'Expected readiness lift',
                    ]}
                  />
                  <Bar dataKey="roi" name="roi" fill="url(#roiBarGradient)" radius={[0, 6, 6, 0]} />
                </BarChart>
              </ResponsiveContainer>
            </div>
          )}
        </div>
      </div>

      {/* Sequenced roadmap */}
      {analysis.roadmap_phases.length > 0 && (
        <div className="space-y-4">
          <div className="flex flex-col gap-2 sm:flex-row sm:items-end sm:justify-between">
            <div>
              <span className="eyebrow">Sequenced learning roadmap</span>
              <h3 className="mt-2 flex items-center gap-2 text-lg font-bold text-white">
                <Compass className="h-4 w-4 text-indigo-300" />
                Fastest readiness gain per study hour
              </h3>
            </div>
            <p className="text-xs text-slate-400 sm:max-w-sm sm:text-right">
              Three sprints ordered by ROI priority — quick wins first, core blockers next, polish last.
            </p>
          </div>

          <div className="grid grid-cols-1 gap-4 lg:grid-cols-3">
            {analysis.roadmap_phases.map((phase) => (
              <div
                key={phase.phase_number}
                className="glass-card glass-card-hover flex flex-col justify-between p-5"
              >
                <div>
                  <div className="flex flex-wrap items-center justify-between gap-2">
                    <span className="pill pill-indigo">Phase {phase.phase_number}</span>
                    <span className="pill pill-slate">{phase.total_hours}h total</span>
                  </div>
                  <h4 className="mt-3 text-sm font-bold leading-snug text-white">{phase.title}</h4>
                  <p className="mt-1 text-xs leading-relaxed text-slate-400">{phase.subtitle}</p>

                  <div className="mt-3 flex items-center gap-1.5 text-xs font-semibold text-emerald-300">
                    <TrendingUp className="h-3.5 w-3.5" />+{phase.expected_readiness_gain}% readiness
                  </div>

                  <div className="mt-3 space-y-2">
                    {phase.skills.map((item) => (
                      <div
                        key={item.skill_id}
                        className="rounded-xl border border-slate-700/40 bg-slate-950/40 p-3"
                      >
                        <div className="flex items-center justify-between gap-2">
                          <span className="truncate text-xs font-semibold text-slate-100">
                            {item.skill_name}
                          </span>
                          <span className="shrink-0 font-mono text-[10px] text-cyan-300">
                            ROI {item.roi_priority}
                          </span>
                        </div>
                        <div className="mt-1.5 flex items-center justify-between gap-2 text-[10px] text-slate-400">
                          <span className="font-mono">
                            {item.current_score} → {item.target_score} ({item.est_hours}h)
                          </span>
                          <button
                            type="button"
                            onClick={() => onStartDiagnostic(item.skill_id)}
                            className="inline-flex shrink-0 items-center gap-0.5 font-semibold text-cyan-300 transition hover:text-cyan-200"
                          >
                            Test skill
                            <ArrowUpRight className="h-3 w-3" />
                          </button>
                        </div>
                      </div>
                    ))}
                  </div>
                </div>
              </div>
            ))}
          </div>
        </div>
      )}

      {/* Detailed matrix */}
      <div className="glass-card p-5">
        <div className="mb-4 flex flex-col gap-2 sm:flex-row sm:items-end sm:justify-between">
          <div>
            <h3 className="flex items-center gap-2 text-base font-semibold text-white">
              <Sparkles className="h-4 w-4 text-cyan-300" />
              Detailed skill matrix &amp; actionable milestones
            </h3>
            <p className="mt-0.5 text-xs text-slate-400">
              Click Diagnose on any skill to verify mastery via an adaptive prompt and lift readiness live.
            </p>
          </div>
          <span className="pill pill-slate">{analysis.skill_gaps.length} skills tracked</span>
        </div>

        <div className="space-y-3">
          {analysis.skill_gaps.map((item) => {
            const pct = Math.min(100, Math.round((item.current_score / item.target_score) * 100))
            return (
              <div
                key={item.skill_id}
                className="rounded-2xl border border-slate-700/40 bg-slate-950/40 p-4 transition duration-200 hover:border-slate-600/60"
              >
                <div className="flex flex-col gap-3 lg:flex-row lg:items-center lg:justify-between">
                  <div className="min-w-0 space-y-1.5">
                    <div className="flex flex-wrap items-center gap-2">
                      <h4 className="text-sm font-semibold text-white">{item.skill_name}</h4>
                      <span className={TIER_STYLES[item.priority_tier] || TIER_STYLES.Polish}>
                        {item.priority_tier}
                      </span>
                      <span className="pill pill-slate">Weight {item.weight.toFixed(2)}</span>
                    </div>

                    <div className="flex flex-wrap items-center gap-x-4 gap-y-1 text-[11px] text-slate-400">
                      <span>
                        Score:{' '}
                        <strong className="font-mono text-slate-200">
                          {item.current_score} / {item.target_score}
                        </strong>
                      </span>
                      <span>
                        Gap: <strong className="font-mono text-amber-300">{item.gap} pts</strong>
                      </span>
                      <span>
                        Effort:{' '}
                        <strong className="font-mono text-slate-200">{item.est_hours}h</strong>
                      </span>
                      <span>
                        Lift:{' '}
                        <strong className="font-mono text-emerald-300">
                          +{item.expected_readiness_lift}%
                        </strong>
                      </span>
                      <span>
                        ROI: <strong className="font-mono text-cyan-300">{item.roi_priority}</strong>
                      </span>
                    </div>
                  </div>

                  <div className="flex shrink-0 items-center gap-3">
                    <div className="w-32">
                      <div className="mb-1 flex justify-between text-[10px] text-slate-500">
                        <span>Target progress</span>
                        <span>{pct}%</span>
                      </div>
                      <div className="progress-track h-1.5">
                        <div
                          className={`progress-fill ${
                            item.gap === 0 ? 'progress-fill-emerald' : 'progress-fill-primary'
                          }`}
                          style={{ width: `${pct}%` }}
                        />
                      </div>
                    </div>

                    <button
                      type="button"
                      onClick={() => onStartDiagnostic(item.skill_id)}
                      className="btn btn-primary btn-sm"
                    >
                      {item.gap === 0 ? (
                        <CheckCircle2 className="h-3.5 w-3.5" />
                      ) : (
                        <BrainCircuit className="h-3.5 w-3.5" />
                      )}
                      Diagnose
                    </button>
                  </div>
                </div>

                {item.gap > 0 && (
                  <div className="mt-3 grid grid-cols-1 gap-2 border-t border-slate-700/40 pt-3 text-xs md:grid-cols-2">
                    <div className="rounded-xl border border-slate-700/30 bg-slate-900/50 p-2.5">
                      <span className="font-semibold text-slate-200">Milestone project: </span>
                      <span className="text-slate-300">{item.milestone_project}</span>
                    </div>
                    <div className="flex flex-wrap items-center gap-1.5 rounded-xl border border-slate-700/30 bg-slate-900/50 p-2.5">
                      <BookOpen className="h-3.5 w-3.5 shrink-0 text-cyan-300" />
                      {item.resources.map((resource, index) => (
                        <a
                          key={index}
                          href={resource.url}
                          target="_blank"
                          rel="noreferrer"
                          className="inline-flex items-center gap-0.5 rounded-md border border-slate-700/60 bg-slate-950/70 px-1.5 py-0.5 text-[10px] font-medium text-cyan-300 transition hover:border-cyan-500/60 hover:text-cyan-200"
                        >
                          {resource.title}
                          <ArrowUpRight className="h-2.5 w-2.5" />
                        </a>
                      ))}
                    </div>
                  </div>
                )}
              </div>
            )
          })}
        </div>
      </div>
    </div>
  )
}
