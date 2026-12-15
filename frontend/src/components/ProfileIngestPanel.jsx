import React, { useState } from 'react'
import {
  ArrowRight,
  CheckCircle2,
  ChevronDown,
  ChevronUp,
  FileText,
  Loader2,
  Plus,
  Quote,
  Sparkles,
  UserCheck,
  UserCog,
  Users,
  Wand2,
} from 'lucide-react'

export default function ProfileIngestPanel({
  personas,
  activePersonaId,
  rawText,
  onChangeRawText,
  onSelectPersona,
  onAnalyzeText,
  extractedSkills,
  extractionNotes,
  engineMode,
  skillCount,
  roleCount,
  isBusy,
  session,
  roles = [],
  onCreateProfile,
  onManageProfiles,
}) {
  const [showAllSkills, setShowAllSkills] = useState(false)
  const [expandedEvidenceId, setExpandedEvidenceId] = useState(null)

  const visibleSkills = showAllSkills ? extractedSkills : extractedSkills.slice(0, 6)
  const targetRoleTitle =
    roles.find((role) => role.role_id === session?.targetRole)?.short_title ||
    (session?.targetRole || '').replaceAll('_', ' ')

  return (
    <section className="glass-card overflow-hidden">
      <div className="flex flex-col gap-3 border-b border-slate-700/40 p-5 sm:flex-row sm:items-center sm:justify-between">
        <div className="flex items-start gap-3">
          <div className="flex h-10 w-10 shrink-0 items-center justify-center rounded-xl border border-cyan-400/25 bg-cyan-400/10 text-sm font-bold text-cyan-300">
            01
          </div>
          <div>
            <h2 className="flex items-center gap-2 text-base font-semibold text-white">
              <UserCheck className="h-4 w-4 text-cyan-300" />
              Profile &amp; Evidence Ingestion
            </h2>
            <p className="mt-0.5 text-xs text-slate-400">
              Load a demo persona, create your own profile, or paste resume/project notes for
              real-time evidence extraction.
            </p>
          </div>
        </div>
        {engineMode && (
          <span className="pill pill-indigo w-fit">
            <Sparkles className="h-3 w-3" />
            {engineMode.replaceAll('_', ' ')}
          </span>
        )}
      </div>

      {/* Active profile strip */}
      <div className="flex flex-col gap-3 border-b border-slate-700/40 bg-slate-950/30 px-5 py-3 sm:flex-row sm:items-center sm:justify-between">
        <div className="flex min-w-0 items-center gap-2.5">
          <div className="flex h-9 w-9 shrink-0 items-center justify-center rounded-lg bg-brand-gradient text-[11px] font-bold text-white shadow-glow-indigo">
            {session?.initials || 'SB'}
          </div>
          <div className="min-w-0">
            <p className="truncate text-xs font-semibold text-white">
              Active profile: {session?.name || '—'}
              {session?.demo && (
                <span className="pill pill-cyan ml-1.5 px-1.5 py-0 text-[9px]">Demo</span>
              )}
            </p>
            <p className="truncate text-[10px] text-slate-400">
              {session?.currentRole || 'Profile'} → {targetRoleTitle || 'Select a target role'}
              {session?.yearsExperience ? ` · ${session.yearsExperience} yrs` : ''}
              {session?.careerDomain ? ` · ${session.careerDomain}` : ''}
            </p>
          </div>
        </div>
        <div className="flex flex-wrap items-center gap-2">
          <button type="button" onClick={onCreateProfile} className="btn btn-primary btn-sm">
            <Plus className="h-3.5 w-3.5" />
            Create New Profile
          </button>
          <button type="button" onClick={onManageProfiles} className="btn btn-ghost btn-sm">
            <UserCog className="h-3.5 w-3.5 text-indigo-300" />
            Manage Profiles
          </button>
        </div>
      </div>

      <div className="space-y-5 p-5">
        {/* Demo personas */}
        <div>
          <div className="mb-2.5 flex items-center justify-between">
            <span className="flex items-center gap-1.5 text-[10px] font-semibold uppercase tracking-[0.18em] text-slate-500">
              <Users className="h-3 w-3 text-indigo-400" />
              1-click demo personas (preserved)
            </span>
            <span className="text-[10px] text-slate-500">{personas.length} profiles</span>
          </div>
          <div className="grid grid-cols-1 gap-2.5 sm:grid-cols-2 xl:grid-cols-4">
            {personas.map((persona) => {
              const active = persona.id === activePersonaId
              return (
                <button
                  key={persona.id}
                  type="button"
                  disabled={isBusy}
                  onClick={() => onSelectPersona(persona)}
                  className={`group relative overflow-hidden rounded-xl border p-3.5 text-left transition-all duration-200 disabled:opacity-60 ${
                    active
                      ? 'border-cyan-400/50 bg-cyan-400/10 shadow-[0_0_0_1px_rgba(34,211,238,0.14),0_16px_34px_-24px_rgba(34,211,238,0.65)]'
                      : 'border-slate-700/50 bg-slate-950/40 hover:-translate-y-0.5 hover:border-slate-600 hover:bg-slate-900/60'
                  }`}
                >
                  {active && <span className="absolute inset-x-0 top-0 h-0.5 bg-brand-gradient" />}
                  <div className="flex items-start justify-between gap-2">
                    <div
                      className={`flex h-8 w-8 items-center justify-center rounded-lg text-[11px] font-bold ${
                        active
                          ? 'bg-brand-gradient text-white shadow-glow-indigo'
                          : 'border border-slate-700/60 bg-slate-800/70 text-slate-300'
                      }`}
                    >
                      {persona.name
                        .split(' ')
                        .map((part) => part[0])
                        .slice(0, 2)
                        .join('')
                        .toUpperCase()}
                    </div>
                    <span className="pill pill-slate">{persona.experience_level}</span>
                  </div>
                  <p className="mt-2 text-sm font-semibold text-white">{persona.name}</p>
                  <p className="text-[11px] font-medium text-cyan-300">{persona.headline}</p>
                  <p className="mt-1 line-clamp-2 text-[11px] leading-relaxed text-slate-400">
                    {persona.bio}
                  </p>
                  <div className="mt-2.5 flex items-center justify-between gap-2">
                    <span className="truncate text-[9px] font-semibold uppercase tracking-wider text-slate-500">
                      {persona.recommended_target_role.replaceAll('_', ' ')}
                    </span>
                    {active ? (
                      <CheckCircle2 className="h-3.5 w-3.5 shrink-0 text-cyan-300" />
                    ) : (
                      <ArrowRight className="h-3.5 w-3.5 shrink-0 text-slate-500 transition group-hover:translate-x-0.5 group-hover:text-cyan-300" />
                    )}
                  </div>
                </button>
              )
            })}
          </div>
        </div>

        {/* Input + evidence */}
        <div className="grid grid-cols-1 gap-5 lg:grid-cols-12">
          <div className="lg:col-span-6">
            <div className="mb-1.5 flex items-center justify-between">
              <label
                htmlFor="profile-raw-text"
                className="flex items-center gap-1.5 text-[11px] font-semibold uppercase tracking-wider text-slate-400"
              >
                <FileText className="h-3.5 w-3.5 text-indigo-300" />
                Resume / project evidence
              </label>
              <span className="font-mono text-[10px] text-slate-500">{rawText.length} chars</span>
            </div>
            <textarea
              id="profile-raw-text"
              rows={7}
              value={rawText}
              onChange={(event) => onChangeRawText(event.target.value)}
              placeholder="Paste resume bullets, GitHub project descriptions, or technical experience..."
              className="input-field font-mono text-xs leading-relaxed"
            />
            <div className="mt-3 flex flex-col gap-2 sm:flex-row sm:items-center sm:justify-between">
              <p className="line-clamp-2 text-[11px] leading-relaxed text-slate-400">
                {extractionNotes ||
                  `Evidence is matched against ${skillCount ?? 27} canonical skills and ${
                    roleCount ?? 11
                  } weighted role matrices across 6 domain tracks.`}
              </p>
              <button
                type="button"
                disabled={isBusy || rawText.trim().length < 20}
                onClick={onAnalyzeText}
                className="btn btn-primary btn-sm shrink-0"
              >
                {isBusy ? (
                  <Loader2 className="h-3.5 w-3.5 animate-spin" />
                ) : (
                  <Wand2 className="h-3.5 w-3.5" />
                )}
                {isBusy ? 'Analyzing...' : 'Extract & Re-Score'}
              </button>
            </div>
          </div>

          <div className="lg:col-span-6">
            <div className="mb-2.5 flex items-center justify-between gap-2">
              <span className="text-[11px] font-semibold uppercase tracking-wider text-slate-400">
                Detected skill evidence
              </span>
              <div className="flex items-center gap-2">
                <span className="pill pill-slate">{extractedSkills.length} skills</span>
                {extractedSkills.length > 6 && (
                  <button
                    type="button"
                    onClick={() => setShowAllSkills((value) => !value)}
                    className="inline-flex items-center gap-1 text-[11px] font-semibold text-cyan-300 transition hover:text-cyan-200"
                  >
                    {showAllSkills ? (
                      <>
                        Top 6 <ChevronUp className="h-3.5 w-3.5" />
                      </>
                    ) : (
                      <>
                        Show all ({extractedSkills.length}) <ChevronDown className="h-3.5 w-3.5" />
                      </>
                    )}
                  </button>
                )}
              </div>
            </div>

            {extractedSkills.length === 0 ? (
              <div className="flex h-44 items-center justify-center rounded-xl border border-dashed border-slate-700/50 bg-slate-950/30 p-4 text-center text-xs text-slate-500">
                No verified skills detected yet. Select a persona or paste project/resume details and
                click Extract.
              </div>
            ) : (
              <div className="grid grid-cols-1 gap-2 sm:grid-cols-2">
                {visibleSkills.map((skill) => {
                  const isExpanded = expandedEvidenceId === skill.skill_id
                  return (
                    <div
                      key={skill.skill_id}
                      className="rounded-xl border border-slate-700/40 bg-slate-950/40 p-3 transition duration-200 hover:border-slate-600/60"
                    >
                      <div className="flex items-center justify-between gap-2">
                        <span className="truncate text-xs font-semibold text-white">
                          {skill.skill_name}
                        </span>
                        <div className="flex shrink-0 items-center gap-1.5">
                          {skill.source === 'diagnostic' && (
                            <span className="pill pill-emerald">Verified</span>
                          )}
                          <span className="font-mono text-xs font-bold text-cyan-300">
                            {Math.round(skill.score)}
                          </span>
                        </div>
                      </div>

                      <div className="progress-track mt-2 h-1.5">
                        <div
                          className="progress-fill progress-fill-primary"
                          style={{ width: `${Math.min(100, Math.max(0, skill.score))}%` }}
                        />
                      </div>

                      <div className="mt-2 flex items-center justify-between text-[10px]">
                        <span className="pill pill-slate">{skill.category}</span>
                        <button
                          type="button"
                          onClick={() =>
                            setExpandedEvidenceId(isExpanded ? null : skill.skill_id)
                          }
                          className="inline-flex items-center gap-1 font-medium text-cyan-300 transition hover:text-cyan-200"
                        >
                          <Quote className="h-2.5 w-2.5" />
                          {isExpanded
                            ? 'Hide evidence'
                            : `${skill.evidence_snippets?.length || 0} snippet(s)`}
                        </button>
                      </div>

                      {isExpanded && skill.evidence_snippets?.length > 0 && (
                        <ul className="mt-2 space-y-1 border-t border-slate-700/40 pt-2">
                          {skill.evidence_snippets.map((snippet, index) => (
                            <li
                              key={index}
                              className="rounded-lg border border-slate-700/30 bg-slate-900/60 px-2 py-1.5 text-[11px] italic leading-relaxed text-slate-300"
                            >
                              &ldquo;{snippet}&rdquo;
                            </li>
                          ))}
                        </ul>
                      )}
                    </div>
                  )
                })}
              </div>
            )}
          </div>
        </div>
      </div>
    </section>
  )
}
