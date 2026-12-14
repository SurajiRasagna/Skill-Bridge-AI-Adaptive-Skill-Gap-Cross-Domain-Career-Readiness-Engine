import React from 'react'
import { CheckCircle2, Clock3, Gauge, Target, TrendingUp, Zap } from 'lucide-react'

export default function KpiStrip({ analysis, onJumpToDiagnostic }) {
  if (!analysis) return null

  const topRoi = analysis.skill_gaps.find((gap) => gap.gap > 0)
  const readiness = analysis.readiness_percent
  const activeGaps = analysis.skill_gaps.filter((gap) => gap.gap > 0).length
  const metRatio =
    analysis.total_required_skills > 0
      ? Math.round((analysis.skills_at_target / analysis.total_required_skills) * 100)
      : 0

  const readinessStyles =
    readiness >= 80
      ? {
          text: 'text-emerald-300',
          bar: 'progress-fill-emerald',
          pill: 'pill-emerald',
          tile: 'border-emerald-400/20 bg-emerald-500/10 text-emerald-300',
          line: 'from-emerald-500 to-teal-400',
        }
      : readiness >= 60
        ? {
            text: 'text-cyan-300',
            bar: 'progress-fill-primary',
            pill: 'pill-cyan',
            tile: 'border-cyan-400/20 bg-cyan-500/10 text-cyan-300',
            line: 'from-indigo-500 to-cyan-400',
          }
        : readiness >= 40
          ? {
              text: 'text-amber-300',
              bar: 'progress-fill-amber',
              pill: 'pill-amber',
              tile: 'border-amber-400/20 bg-amber-500/10 text-amber-300',
              line: 'from-amber-500 to-orange-400',
            }
          : {
              text: 'text-rose-300',
              bar: 'progress-fill-amber',
              pill: 'pill-rose',
              tile: 'border-rose-400/20 bg-rose-500/10 text-rose-300',
              line: 'from-rose-500 to-orange-400',
            }

  return (
    <section className="grid grid-cols-1 gap-4 sm:grid-cols-2 xl:grid-cols-4">
      {/* Role readiness */}
      <div className="glass-card glass-card-hover overflow-hidden p-5">
        <span className={`absolute inset-x-0 top-0 h-0.5 bg-gradient-to-r ${readinessStyles.line}`} />
        <div className="flex items-center justify-between">
          <span className="text-[10px] font-semibold uppercase tracking-[0.18em] text-slate-500">
            Role readiness
          </span>
          <div className={`flex h-8 w-8 items-center justify-center rounded-lg border ${readinessStyles.tile}`}>
            <Gauge className="h-4 w-4" />
          </div>
        </div>
        <div className="mt-3 flex flex-wrap items-baseline gap-2">
          <span className={`text-4xl font-bold tracking-tight ${readinessStyles.text}`}>
            {readiness}%
          </span>
          <span className={`pill ${readinessStyles.pill}`}>{analysis.readiness_tier}</span>
        </div>
        <div className="progress-track mt-3">
          <div
            className={`progress-fill ${readinessStyles.bar}`}
            style={{ width: `${Math.min(100, readiness)}%` }}
          />
        </div>
        <p className="mt-2 text-[11px] leading-relaxed text-slate-500">
          Weighted completion across {analysis.total_required_skills} role requirements
        </p>
      </div>

      {/* Skills at target */}
      <div className="glass-card glass-card-hover overflow-hidden p-5">
        <span className="absolute inset-x-0 top-0 h-0.5 bg-gradient-to-r from-emerald-500 to-teal-400" />
        <div className="flex items-center justify-between">
          <span className="text-[10px] font-semibold uppercase tracking-[0.18em] text-slate-500">
            Skills at target
          </span>
          <div className="flex h-8 w-8 items-center justify-center rounded-lg border border-emerald-400/20 bg-emerald-500/10 text-emerald-300">
            <CheckCircle2 className="h-4 w-4" />
          </div>
        </div>
        <div className="mt-3 flex items-baseline gap-1.5">
          <span className="text-4xl font-bold tracking-tight text-white">
            {analysis.skills_at_target}
          </span>
          <span className="text-lg font-medium text-slate-500">
            / {analysis.total_required_skills}
          </span>
        </div>
        <div className="progress-track mt-3">
          <div className="progress-fill progress-fill-emerald" style={{ width: `${metRatio}%` }} />
        </div>
        <p className="mt-2 flex items-center gap-1.5 text-[11px] leading-relaxed text-slate-500">
          <Target className="h-3 w-3 text-emerald-400" />
          <span className="truncate">
            Target role: <span className="font-medium text-slate-300">{analysis.target_role.title}</span>
          </span>
        </p>
      </div>

      {/* Gap effort */}
      <div className="glass-card glass-card-hover overflow-hidden p-5">
        <span className="absolute inset-x-0 top-0 h-0.5 bg-gradient-to-r from-amber-500 to-orange-400" />
        <div className="flex items-center justify-between">
          <span className="text-[10px] font-semibold uppercase tracking-[0.18em] text-slate-500">
            Estimated gap effort
          </span>
          <div className="flex h-8 w-8 items-center justify-center rounded-lg border border-amber-400/20 bg-amber-500/10 text-amber-300">
            <Clock3 className="h-4 w-4" />
          </div>
        </div>
        <div className="mt-3 flex items-baseline gap-2">
          <span className="text-4xl font-bold tracking-tight text-white">
            {analysis.total_est_hours}
          </span>
          <span className="text-sm font-medium text-slate-500">hours</span>
        </div>
        <p className="mt-3 text-[11px] leading-relaxed text-slate-500">
          Weighted across {activeGaps} active skill gap{activeGaps === 1 ? '' : 's'}
        </p>
        <div className="mt-2 flex items-center gap-1.5 text-[10px] font-medium text-cyan-300/80">
          <Zap className="h-3 w-3" />
          ROI-optimized sequencing
        </div>
      </div>

      {/* Top ROI */}
      <div className="relative overflow-hidden rounded-2xl border border-indigo-400/30 bg-gradient-to-br from-indigo-950/60 via-slate-900/90 to-slate-900 p-5 shadow-card">
        <div className="pointer-events-none absolute -right-10 -top-10 h-28 w-28 rounded-full bg-cyan-500/10 blur-2xl" />
        <div className="relative flex items-center justify-between">
          <span className="text-[10px] font-semibold uppercase tracking-[0.18em] text-indigo-200/80">
            #1 Highest-ROI leverage
          </span>
          <div className="flex h-8 w-8 items-center justify-center rounded-lg border border-cyan-400/20 bg-cyan-500/10 text-cyan-300">
            <TrendingUp className="h-4 w-4" />
          </div>
        </div>

        {topRoi ? (
          <div className="relative">
            <div className="mt-3 truncate text-lg font-bold tracking-tight text-white">
              {topRoi.skill_name}
            </div>
            <div className="mt-2 flex flex-wrap items-center gap-1.5">
              <span className="pill pill-emerald">+{topRoi.expected_readiness_lift}% lift</span>
              <span className="pill pill-slate">{topRoi.est_hours}h</span>
              <span className="pill pill-cyan">ROI {topRoi.roi_priority}</span>
            </div>
            <button
              type="button"
              onClick={() => onJumpToDiagnostic(topRoi.skill_id)}
              className="btn btn-primary btn-sm mt-3 w-full"
            >
              <Zap className="h-3.5 w-3.5" />
              Diagnose now
            </button>
          </div>
        ) : (
          <div className="relative mt-3">
            <div className="flex items-center gap-2 text-sm font-semibold text-emerald-300">
              <CheckCircle2 className="h-4 w-4" />
              All role targets met
            </div>
            <p className="mt-1 text-[11px] leading-relaxed text-slate-400">
              Try simulating a career pivot to find your next frontier.
            </p>
          </div>
        )}
      </div>
    </section>
  )
}
