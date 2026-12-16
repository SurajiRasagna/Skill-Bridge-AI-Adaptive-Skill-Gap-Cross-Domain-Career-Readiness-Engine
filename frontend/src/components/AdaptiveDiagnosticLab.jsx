import React, { useEffect, useState } from 'react'
import {
  ArrowRight,
  Award,
  BrainCircuit,
  CheckCircle2,
  HelpCircle,
  RefreshCw,
  Send,
  Sparkles,
  XCircle,
} from 'lucide-react'
import { extractErrorMessage, skillBridgeApi } from '../api/client'

export default function AdaptiveDiagnosticLab({
  analysis,
  selectedSkillId,
  onSelectSkillId,
  onEvaluationApplied,
  diagnosticHistory,
}) {
  const [question, setQuestion] = useState(null)
  const [answerText, setAnswerText] = useState('')
  const [showHints, setShowHints] = useState(false)
  const [askedIds, setAskedIds] = useState([])
  const [loadingQuestion, setLoadingQuestion] = useState(false)
  const [submitting, setSubmitting] = useState(false)
  const [evalResult, setEvalResult] = useState(null)
  const [error, setError] = useState('')

  const roleSkills = analysis?.skill_gaps || []
  const activeSkill =
    roleSkills.find((s) => s.skill_id === selectedSkillId) ||
    roleSkills.find((s) => s.gap > 0) ||
    roleSkills[0]

  const fetchQuestion = async (skillObj, excludeList = [], { keepResult = false } = {}) => {
    if (!skillObj) return
    setLoadingQuestion(true)
    setError('')
    if (!keepResult) setEvalResult(null)
    setAnswerText('')
    try {
      const q = await skillBridgeApi.getDiagnosticQuestion({
        skill_id: skillObj.skill_id,
        current_score: skillObj.current_score,
        exclude_question_ids: excludeList,
      })
      setQuestion(q)
      setAskedIds((prev) => (prev.includes(q.question_id) ? prev : [...prev, q.question_id]))
    } catch (err) {
      setError(extractErrorMessage(err))
    } finally {
      setLoadingQuestion(false)
    }
  }

  useEffect(() => {
    if (activeSkill && (!question || question.skill_id !== activeSkill.skill_id)) {
      fetchQuestion(activeSkill, [])
    }
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [activeSkill?.skill_id])

  const handleSubmit = async (e) => {
    e.preventDefault()
    if (!question || !activeSkill || answerText.trim().length < 5) return
    setSubmitting(true)
    setError('')
    try {
      const result = await skillBridgeApi.evaluateDiagnostic({
        skill_id: activeSkill.skill_id,
        question_id: question.question_id,
        answer_text: answerText,
        current_skills: analysis.extracted_skills,
        target_role: analysis.target_role.role_id,
        profile_label: analysis.profile_label,
        persona_id: analysis.persona_id,
      })
      setEvalResult(result)
      onEvaluationApplied(result)
      const updatedSkill =
        result.updated_analysis?.skill_gaps?.find(
          (entry) => entry.skill_id === result.skill_id,
        ) ||
        result.updated_analysis?.extracted_skills?.find(
          (entry) => entry.skill_id === result.skill_id,
        ) || { ...activeSkill, current_score: result.new_score }
      await fetchQuestion(
        updatedSkill,
        [...askedIds, question.question_id],
        { keepResult: true },
      )
    } catch (err) {
      setError(extractErrorMessage(err))
    } finally {
      setSubmitting(false)
    }
  }

  if (!analysis) return null

  return (
    <div className="grid grid-cols-1 gap-6 lg:grid-cols-12">
      {/* Left column: skill picker + question + submission */}
      <div className="space-y-4 lg:col-span-7">
        <div className="glass-card p-5 sm:p-6">
          <div className="flex flex-col gap-3 sm:flex-row sm:items-start sm:justify-between">
            <div>
              <span className="eyebrow">Adaptive verification</span>
              <h3 className="mt-1.5 flex items-center gap-2 text-base font-semibold text-white">
                <BrainCircuit className="h-4 w-4 text-cyan-300" />
                Adaptive Diagnostic Prompt
              </h3>
              <p className="mt-1 text-xs leading-relaxed text-slate-400">
                Questions calibrate automatically to your current proficiency and update Role
                Readiness live.
              </p>
            </div>
            <button
              type="button"
              disabled={loadingQuestion || !activeSkill}
              onClick={() => fetchQuestion(activeSkill, askedIds)}
              className="btn btn-ghost btn-sm shrink-0"
            >
              <RefreshCw className={`h-3.5 w-3.5 ${loadingQuestion ? 'animate-spin' : ''}`} />
              Rotate Question
            </button>
          </div>

          <div className="mt-5">
            <label htmlFor="diag-skill-select" className="label">
              Target Skill to Diagnose
            </label>
            <select
              id="diag-skill-select"
              value={activeSkill?.skill_id || ''}
              onChange={(e) => onSelectSkillId(e.target.value)}
              className="input-field"
            >
              {roleSkills.map((s) => (
                <option key={s.skill_id} value={s.skill_id}>
                  {s.skill_name} — Current {s.current_score} / Target {s.target_score} (Gap{' '}
                  {s.gap})
                </option>
              ))}
            </select>
          </div>

          {error && (
            <div
              role="alert"
              className="mt-4 rounded-xl border border-rose-500/35 bg-rose-500/10 px-3 py-2.5 text-xs text-rose-200"
            >
              {error}
            </div>
          )}

          {question && (
            <div className="glass-inset mt-4 p-4">
              <div className="mb-2.5 flex flex-wrap items-center justify-between gap-2">
                <div className="flex items-center gap-2">
                  <span className="pill pill-indigo capitalize">
                    {question.difficulty} · Rating {question.difficulty_rating}
                  </span>
                  <span className="text-[11px] text-slate-400">{question.skill_name}</span>
                </div>
                <button
                  type="button"
                  onClick={() => setShowHints((v) => !v)}
                  className="inline-flex items-center gap-1 text-[11px] font-medium text-cyan-300 transition hover:text-cyan-200"
                >
                  <HelpCircle className="h-3.5 w-3.5" />
                  {showHints ? 'Hide rubric hints' : 'Show rubric hints'}
                </button>
              </div>

              <p className="text-sm leading-relaxed text-slate-100">{question.prompt}</p>

              {showHints && (
                <div className="mt-3 rounded-lg border border-slate-700/40 bg-slate-900/80 p-3">
                  <p className="mb-1 text-[11px] font-semibold uppercase tracking-wider text-slate-400">
                    Evaluation Focus Concepts
                  </p>
                  <ul className="list-disc space-y-1 pl-4 text-xs text-slate-300">
                    {question.rubric_hints.map((hint, idx) => (
                      <li key={idx}>{hint}</li>
                    ))}
                  </ul>
                </div>
              )}
            </div>
          )}

          <form onSubmit={handleSubmit} className="mt-4 space-y-3">
            <div>
              <label htmlFor="diag-answer" className="label">
                Your Technical Explanation
              </label>
              <textarea
                id="diag-answer"
                rows={5}
                value={answerText}
                onChange={(e) => setAnswerText(e.target.value)}
                placeholder="Explain the architecture, mechanisms, failure modes, and tradeoffs clearly..."
                className="input-field leading-relaxed"
              />
            </div>
            <div className="flex flex-col gap-3 sm:flex-row sm:items-center sm:justify-between">
              <span className="text-[11px] text-slate-500">
                Scored on 0.00–1.00 rubric · Elo + Bayesian mastery update
              </span>
              <button
                type="submit"
                disabled={submitting || loadingQuestion || answerText.trim().length < 5}
                className="btn btn-primary btn-sm shrink-0"
              >
                <Send className="h-3.5 w-3.5" />
                {submitting ? 'Evaluating...' : 'Submit & Update Mastery'}
              </button>
            </div>
          </form>
        </div>
      </div>

      {/* Right column: before/after mastery delta & history */}
      <div className="space-y-4 lg:col-span-5">
        {evalResult ? (
          <div className="glass-card overflow-hidden p-5">
            <span className="absolute inset-x-0 top-0 h-0.5 bg-gradient-to-r from-emerald-500 to-teal-400" />
            <div className="flex flex-wrap items-center justify-between gap-2">
              <span className="inline-flex items-center gap-1.5 text-sm font-semibold text-emerald-300">
                <Award className="h-4 w-4" />
                Mastery Recalculated
              </span>
              <span className="pill pill-slate font-mono text-[11px] text-white">
                Answer Score: {evalResult.answer_score.toFixed(2)} / 1.00
              </span>
            </div>

            {/* Before / After Deltas */}
            <div className="mt-4 grid grid-cols-2 gap-3">
              <div className="glass-inset p-3">
                <span className="text-[11px] text-slate-400">{evalResult.skill_name}</span>
                <div className="mt-1 flex items-center gap-1.5 font-mono text-sm font-bold text-white">
                  <span className="text-slate-400">{evalResult.previous_score}</span>
                  <ArrowRight className="h-3.5 w-3.5 text-cyan-400" />
                  <span className="text-cyan-300">{evalResult.new_score}</span>
                </div>
                <span
                  className={`mt-1 inline-block text-xs font-semibold ${
                    evalResult.skill_delta >= 0 ? 'text-emerald-400' : 'text-rose-400'
                  }`}
                >
                  {evalResult.skill_delta >= 0 ? '+' : ''}
                  {evalResult.skill_delta} pts
                </span>
              </div>

              <div className="glass-inset p-3">
                <span className="text-[11px] text-slate-400">Role Readiness %</span>
                <div className="mt-1 flex items-center gap-1.5 font-mono text-sm font-bold text-white">
                  <span className="text-slate-400">{evalResult.previous_readiness}%</span>
                  <ArrowRight className="h-3.5 w-3.5 text-emerald-400" />
                  <span className="text-emerald-300">{evalResult.new_readiness}%</span>
                </div>
                <span
                  className={`mt-1 inline-block text-xs font-semibold ${
                    evalResult.readiness_delta >= 0 ? 'text-emerald-400' : 'text-rose-400'
                  }`}
                >
                  {evalResult.readiness_delta >= 0 ? '+' : ''}
                  {evalResult.readiness_delta}% readiness
                </span>
              </div>
            </div>

            <p className="glass-inset mt-3 p-3 text-xs leading-relaxed text-slate-200">
              {evalResult.feedback}
            </p>

            {/* Rubric breakdown */}
            <div className="mt-4 space-y-2.5">
              {evalResult.rubric_breakdown.map((metric) => (
                <div key={metric.name}>
                  <div className="flex justify-between text-xs">
                    <span className="font-medium text-slate-200">{metric.name}</span>
                    <span className="font-mono text-cyan-300">
                      {Math.round(metric.score * 100)}%
                    </span>
                  </div>
                  <div className="progress-track mt-1 h-1.5">
                    <div
                      className="progress-fill bg-gradient-to-r from-indigo-500 to-emerald-400"
                      style={{ width: `${Math.round(metric.score * 100)}%` }}
                    />
                  </div>
                </div>
              ))}
            </div>

            {/* Matched / Missed */}
            <div className="mt-4 space-y-2">
              {evalResult.matched_concepts.length > 0 && (
                <div className="flex flex-wrap gap-1.5">
                  {evalResult.matched_concepts.map((c) => (
                    <span key={c} className="pill pill-emerald">
                      <CheckCircle2 className="h-3 w-3" />
                      {c}
                    </span>
                  ))}
                </div>
              )}
              {evalResult.missed_concepts.length > 0 && (
                <div className="flex flex-wrap gap-1.5">
                  {evalResult.missed_concepts.map((c) => (
                    <span key={c} className="pill pill-amber">
                      <XCircle className="h-3 w-3" />
                      Missed: {c}
                    </span>
                  ))}
                </div>
              )}
            </div>
          </div>
        ) : (
          <div className="glass-card flex flex-col items-center justify-center border-dashed px-6 py-10 text-center">
            <div className="flex h-11 w-11 items-center justify-center rounded-xl border border-indigo-400/20 bg-indigo-500/10">
              <Sparkles className="h-5 w-5 text-indigo-300" />
            </div>
            <h4 className="mt-3 text-sm font-semibold text-white">Live Mastery Feedback</h4>
            <p className="mt-1 max-w-xs text-xs leading-relaxed text-slate-400">
              Submit your answer to see rubric breakdown, concept coverage, Elo/Bayesian score
              shift, and Role Readiness % delta.
            </p>
          </div>
        )}

        {/* Session Log */}
        <div className="glass-card p-4 sm:p-5">
          <h4 className="flex items-center justify-between text-[11px] font-semibold uppercase tracking-wider text-slate-400">
            <span>Session Diagnostic History</span>
            <span className="pill pill-slate">{diagnosticHistory.length}</span>
          </h4>
          {diagnosticHistory.length === 0 ? (
            <p className="mt-2 text-xs text-slate-500">
              No completed diagnostics yet in this session.
            </p>
          ) : (
            <div className="mt-3 space-y-2">
              {diagnosticHistory.map((item, idx) => (
                <div
                  key={`${item.question_id}-${idx}`}
                  className="flex items-center justify-between rounded-xl border border-slate-700/40 bg-slate-950/50 px-3 py-2 text-xs"
                >
                  <div className="min-w-0">
                    <p className="truncate font-medium text-slate-200">{item.skill_name}</p>
                    <p className="text-[11px] text-slate-400">
                      Score {item.answer_score.toFixed(2)} · {item.previous_score} → {item.new_score}
                    </p>
                  </div>
                  <span className="shrink-0 font-mono text-xs font-semibold text-emerald-300">
                    {item.readiness_delta >= 0 ? '+' : ''}
                    {item.readiness_delta}%
                  </span>
                </div>
              ))}
            </div>
          )}
        </div>
      </div>
    </div>
  )
}
