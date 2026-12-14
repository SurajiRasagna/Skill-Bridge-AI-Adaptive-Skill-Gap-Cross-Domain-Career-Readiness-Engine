import React, { useEffect, useState } from 'react'
import { Check, Copy, Download, FileCode2, FileText, Loader2 } from 'lucide-react'
import { extractErrorMessage, skillBridgeApi } from '../api/client'

export default function ExportBriefTab({ analysis, diagnosticHistory, onTriggerDownload }) {
  const [exportData, setExportData] = useState(null)
  const [loading, setLoading] = useState(false)
  const [copied, setCopied] = useState(false)
  const [error, setError] = useState('')

  useEffect(() => {
    if (!analysis) return
    let cancelled = false
    const loadExport = async () => {
      setLoading(true)
      setError('')
      try {
        const res = await skillBridgeApi.exportPlan({
          profile_label: analysis.profile_label,
          target_role: analysis.target_role.role_id,
          skills: analysis.extracted_skills,
          diagnostic_history: diagnosticHistory,
        })
        if (!cancelled) setExportData(res)
      } catch (err) {
        if (!cancelled) setError(extractErrorMessage(err))
      } finally {
        if (!cancelled) setLoading(false)
      }
    }
    loadExport()
    return () => {
      cancelled = true
    }
  }, [analysis, diagnosticHistory])

  const handleCopy = async () => {
    if (!exportData?.markdown) return
    await navigator.clipboard.writeText(exportData.markdown)
    setCopied(true)
    setTimeout(() => setCopied(false), 2000)
  }

  return (
    <div className="glass-card p-5 sm:p-6">
      <div className="mb-4 flex flex-col gap-3 lg:flex-row lg:items-end lg:justify-between">
        <div>
          <span className="eyebrow">Executive deliverable</span>
          <h3 className="mt-1.5 flex items-center gap-2 text-base font-semibold text-white">
            <FileText className="h-4 w-4 text-cyan-300" />
            Action Plan Export (Markdown &amp; JSON)
          </h3>
          <p className="mt-1 max-w-2xl text-xs leading-relaxed text-slate-400">
            Portable career readiness briefing including ROI gaps, sequenced sprints, pivot
            comparison, and diagnostic log.
          </p>
        </div>

        <div className="flex flex-wrap items-center gap-2">
          <button
            type="button"
            disabled={!exportData || loading}
            onClick={handleCopy}
            className="btn btn-ghost btn-sm"
          >
            {copied ? (
              <Check className="h-3.5 w-3.5 text-emerald-400" />
            ) : (
              <Copy className="h-3.5 w-3.5" />
            )}
            {copied ? 'Copied!' : 'Copy Markdown'}
          </button>
          <button
            type="button"
            disabled={!exportData || loading}
            onClick={() => onTriggerDownload('md', exportData)}
            className="btn btn-primary btn-sm"
          >
            <Download className="h-3.5 w-3.5" />
            Download .MD
          </button>
          <button
            type="button"
            disabled={!exportData || loading}
            onClick={() => onTriggerDownload('json', exportData)}
            className="btn btn-secondary btn-sm"
          >
            <FileCode2 className="h-3.5 w-3.5" />
            Download .JSON
          </button>
        </div>
      </div>

      {error && (
        <div
          role="alert"
          className="mb-3 rounded-xl border border-rose-500/35 bg-rose-500/10 px-3 py-2.5 text-xs text-rose-200"
        >
          {error}
        </div>
      )}

      <div className="relative">
        {loading && (
          <div className="absolute left-3 top-3 z-10 inline-flex items-center gap-2 rounded-full border border-cyan-400/25 bg-slate-950/80 px-3 py-1 text-[11px] font-medium text-cyan-200 backdrop-blur">
            <Loader2 className="h-3 w-3 animate-spin" />
            Generating personalized briefing…
          </div>
        )}
        <pre className="max-h-[32rem] overflow-auto rounded-xl border border-slate-700/40 bg-slate-950/70 p-4 font-mono text-xs leading-relaxed text-slate-200">
          {loading
            ? 'Generating personalized career readiness report...'
            : exportData?.markdown || ''}
        </pre>
      </div>
    </div>
  )
}
