import React, { useMemo, useState } from 'react'
import {
  Bar,
  BarChart,
  CartesianGrid,
  Cell,
  ResponsiveContainer,
  Tooltip,
  XAxis,
  YAxis,
} from 'recharts'
import {
  ArrowRightLeft,
  ArrowRight,
  CheckCircle2,
  Clock,
  Compass,
  Sparkles,
  Zap,
} from 'lucide-react'

const TOOLTIP_STYLE = {
  backgroundColor: '#0B1120',
  borderColor: '#334155',
  borderRadius: '0.75rem',
  fontSize: '12px',
  color: '#E2E8F0',
}

const TRACK_ACCENTS = {
  'Hardware → Software': { bar: '#F59E0B', pill: 'pill-amber' },
  'Civil & Core Engineering → Tech': { bar: '#10B981', pill: 'pill-emerald' },
  'Business & Non-Tech → Tech': { bar: '#A855F7', pill: 'pill-indigo' },
  'Data & AI': { bar: '#22D3EE', pill: 'pill-cyan' },
  'Software Engineering': { bar: '#6366F1', pill: 'pill-indigo' },
  'Cloud & DevOps': { bar: '#38BDF8', pill: 'pill-cyan' },
}

const DEFAULT_ACCENT = { bar: '#64748B', pill: 'pill-slate' }

function accentFor(track) {
  return TRACK_ACCENTS[track] || DEFAULT_ACCENT
}

export default function CareerPivotSimulator({ analysis, onPivotToRole, isBusy }) {
  const [trackFilter, setTrackFilter] = useState('all')

  const pivots = analysis?.pivot_comparisons || []
  const activeRoleId = analysis?.target_role?.role_id

  const trackOrder = useMemo(() => {
    const seen = []
    for (const pivot of pivots) {
      const track = pivot.domain_track || 'Software Engineering'
      if (!seen.includes(track)) seen.push(track)
    }
    return seen
  }, [pivots])

  const filtered = useMemo(() => {
    if (trackFilter === 'all') return pivots
    return pivots.filter((pivot) => (pivot.domain_track || 'Software Engineering') === trackFilter)
  }, [pivots, trackFilter])

  if (!analysis?.pivot_comparisons) return null

  const activeBridges = analysis.transferable_strengths || []

  const grouped = useMemo(() => {
    const order = trackFilter === 'all' ? trackOrder : [trackFilter]
    return order
      .map((track) => ({
        track,
        items: filtered.filter((pivot) => (pivot.domain_track || 'Software Engineering') === track),
      }))
      .filter((group) => group.items.length > 0)
  }, [filtered, trackFilter, trackOrder])

  const chartData = filtered.map((p) => ({
    role: p.short_title,
    readiness: p.readiness_percent,
    isCurrent: p.role_id === activeRoleId,
    track: p.domain_track || 'Software Engineering',
  }))
  const chartHeight = Math.max(190, chartData.length * 30 + 20)

  return (
    <div className="space-y-6">
      {activeBridges.length > 0 && (
        <div className="glass-card p-5">
          <div className="mb-3 flex flex-wrap items-center justify-between gap-2">
            <div>
              <span className="eyebrow">Transferable advantage</span>
              <h3 className="mt-1.5 flex items-center gap-2 text-base font-semibold text-white">
                <Zap className="h-4 w-4 text-amber-300" />
                Cross-Domain Strengths Into{' '}
                <span className="text-cyan-200">{analysis.target_role.short_title}</span>
              </h3>
            </div>
            <span className="pill pill-amber">{activeBridges.length} bridges</span>
          </div>
          <div className="grid grid-cols-1 gap-3 md:grid-cols-3">
            {activeBridges.map((bridge) => (
              <div key={bridge.skill_id} className="glass-inset p-3">
                <div className="flex items-start justify-between gap-2">
                  <p className="text-xs font-semibold text-white">{bridge.bridge_label}</p>
                  <span className="pill pill-emerald px-1.5 py-0 text-[10px]">{bridge.current_score}%</span>
                </div>
                <p className="mt-1 text-[11px] font-medium text-amber-200/90">{bridge.skill_name}</p>
                <p className="mt-1 text-[11px] leading-relaxed text-slate-400">{bridge.rationale}</p>
              </div>
            ))}
          </div>
        </div>
      )}

      <div className="glass-card p-5">
        <div className="mb-4 flex flex-col gap-3 sm:flex-row sm:items-end sm:justify-between">
          <div>
            <span className="eyebrow">Pivot intelligence</span>
            <h3 className="mt-1.5 flex items-center gap-2 text-base font-semibold text-white">
              <ArrowRightLeft className="h-4 w-4 text-cyan-300" />
              Side-by-Side Role Readiness Comparison
            </h3>
            <p className="mt-1 max-w-2xl text-xs leading-relaxed text-slate-400">
              Benchmark your current skill profile (including live diagnostic gains) across{' '}
              {pivots.length} target roles grouped by destination domain track.
            </p>
          </div>
          <span className="pill pill-cyan">{pivots.length} roles</span>
        </div>

        <div className="mb-4 flex flex-wrap items-center gap-1.5">
          <button
            type="button"
            onClick={() => setTrackFilter('all')}
            className={`pill transition-all duration-200 ${
              trackFilter === 'all' ? 'pill-cyan' : 'pill-slate opacity-70 hover:opacity-100'
            }`}
          >
            <Compass className="mr-1 h-3 w-3" />
            All tracks
          </button>
          {trackOrder.map((track) => {
            const active = trackFilter === track
            return (
              <button
                key={track}
                type="button"
                onClick={() => setTrackFilter(track)}
                className={`pill transition-all duration-200 ${
                  active ? accentFor(track).pill : 'pill-slate opacity-70 hover:opacity-100'
                }`}
              >
                {track}
              </button>
            )
          })}
        </div>

        <div style={{ height: `${chartHeight}px` }} className="w-full">
          <ResponsiveContainer width="100%" height="100%">
            <BarChart
              data={chartData}
              layout="vertical"
              margin={{ top: 4, right: 28, left: 0, bottom: 4 }}
            >
              <CartesianGrid strokeDasharray="3 3" stroke="#1e293b" horizontal={false} />
              <XAxis
                type="number"
                domain={[0, 100]}
                tick={{ fill: '#94a3b8', fontSize: 11 }}
                unit="%"
              />
              <YAxis
                type="category"
                dataKey="role"
                width={132}
                tick={{ fill: '#e2e8f0', fontSize: 11 }}
              />
              <Tooltip
                contentStyle={TOOLTIP_STYLE}
                cursor={{ fill: 'rgba(148, 163, 184, 0.06)' }}
                formatter={(val) => [`${val}%`, 'Role Readiness']}
              />
              <Bar dataKey="readiness" radius={[0, 6, 6, 0]} barSize={16}>
                {chartData.map((entry, idx) => (
                  <Cell
                    key={idx}
                    fill={entry.isCurrent ? '#06B6D4' : accentFor(entry.track).bar}
                  />
                ))}
              </Bar>
            </BarChart>
          </ResponsiveContainer>
        </div>
      </div>

      <div className="space-y-6">
        {grouped.map((group) => (
          <div key={group.track}>
            <div className="mb-3 flex items-center justify-between gap-2">
              <h4 className="flex items-center gap-2 text-sm font-semibold text-white">
                <span
                  className="h-2 w-2 rounded-full"
                  style={{ backgroundColor: accentFor(group.track).bar }}
                />
                {group.track}
              </h4>
              <span className={`pill ${accentFor(group.track).pill} px-1.5 py-0 text-[10px]`}>
                {group.items.length} roles
              </span>
            </div>

            <div className="grid grid-cols-1 gap-4 md:grid-cols-2">
              {group.items.map((pivot) => {
                const isCurrent = pivot.role_id === activeRoleId
                const bridges = pivot.transferable_strengths || []
                return (
                  <div
                    key={pivot.role_id}
                    className={`glass-card relative flex flex-col justify-between p-5 transition-all duration-200 ${
                      isCurrent
                        ? 'border-cyan-400/40 shadow-glow-cyan'
                        : 'hover:-translate-y-0.5 hover:border-cyan-400/30'
                    }`}
                  >
                    {isCurrent && (
                      <span className="absolute inset-x-0 top-0 h-0.5 bg-brand-gradient" />
                    )}
                    <div>
                      <div className="flex items-start justify-between gap-3">
                        <div>
                          <div className="flex flex-wrap items-center gap-2">
                            <h4 className="text-base font-bold text-white">{pivot.title}</h4>
                            {isCurrent && <span className="pill pill-cyan">Active Target</span>}
                          </div>
                          <p className="mt-1 text-xs leading-relaxed text-slate-400">
                            {pivot.tagline}
                          </p>
                        </div>
                        <div className="shrink-0 text-right">
                          <span className="font-mono text-2xl font-bold text-white">
                            {pivot.readiness_percent}%
                          </span>
                          <p className="text-[11px] text-slate-400">{pivot.readiness_tier}</p>
                        </div>
                      </div>

                      <div className="progress-track mt-3">
                        <div
                          className={`progress-fill ${
                            isCurrent ? 'progress-fill-cyan' : 'progress-fill-primary'
                          }`}
                          style={{ width: `${Math.min(100, pivot.readiness_percent)}%` }}
                        />
                      </div>

                      <div className="mt-4 grid grid-cols-1 gap-3 text-xs sm:grid-cols-2">
                        <div className="glass-inset p-3">
                          <span className="flex items-center gap-1 font-semibold text-emerald-300">
                            <CheckCircle2 className="h-3.5 w-3.5" />
                            Transferable Strengths
                          </span>
                          <ul className="mt-1.5 space-y-1 text-slate-300">
                            {pivot.top_strengths.length > 0 ? (
                              pivot.top_strengths.map((s) => <li key={s}>• {s}</li>)
                            ) : (
                              <li className="text-slate-500">Building baseline skills</li>
                            )}
                          </ul>
                        </div>

                        <div className="glass-inset p-3">
                          <span className="flex items-center gap-1 font-semibold text-amber-300">
                            <Sparkles className="h-3.5 w-3.5" />
                            Top Role Gaps
                          </span>
                          <ul className="mt-1.5 space-y-1 text-slate-300">
                            {pivot.top_gaps.length > 0 ? (
                              pivot.top_gaps.map((g) => <li key={g}>• {g}</li>)
                            ) : (
                              <li className="text-emerald-300">All targets met!</li>
                            )}
                          </ul>
                        </div>
                      </div>

                      {bridges.length > 0 && (
                        <div className="mt-3 rounded-xl border border-amber-400/20 bg-amber-400/5 p-3">
                          <span className="flex items-center gap-1 text-[10px] font-semibold uppercase tracking-wider text-amber-200/90">
                            <Zap className="h-3 w-3" />
                            Cross-domain bridges
                          </span>
                          <ul className="mt-1.5 space-y-1 text-[11px] text-slate-300">
                            {bridges.slice(0, 2).map((bridge) => (
                              <li key={bridge.skill_id}>
                                <span className="font-semibold text-white">{bridge.bridge_label}</span>
                                <span className="text-slate-400"> · {bridge.skill_name} {bridge.current_score}%</span>
                              </li>
                            ))}
                          </ul>
                        </div>
                      )}
                    </div>

                    <div className="mt-4 flex flex-wrap items-center justify-between gap-2 border-t border-slate-700/40 pt-3">
                      <div className="flex items-center gap-3 text-xs text-slate-400">
                        <span className="inline-flex items-center gap-1">
                          <Clock className="h-3.5 w-3.5 text-slate-400" />
                          {pivot.total_est_hours}h gap
                        </span>
                        <span>
                          {pivot.skills_at_target}/{pivot.total_required_skills} met
                        </span>
                      </div>

                      <button
                        type="button"
                        disabled={isCurrent || isBusy}
                        onClick={() => onPivotToRole(pivot.role_id)}
                        className={`btn btn-sm ${
                          isCurrent ? 'btn-ghost cursor-default text-cyan-200' : 'btn-primary'
                        }`}
                      >
                        {isCurrent ? (
                          'Selected'
                        ) : (
                          <>
                            Pivot to Role
                            <ArrowRight className="h-3.5 w-3.5" />
                          </>
                        )}
                      </button>
                    </div>
                  </div>
                )
              })}
            </div>
          </div>
        ))}
      </div>
    </div>
  )
}
