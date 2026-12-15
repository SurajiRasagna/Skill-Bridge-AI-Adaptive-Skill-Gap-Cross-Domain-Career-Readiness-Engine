import React, { useEffect, useMemo, useRef, useState } from 'react'
import {
  AlertCircle,
  ArrowRight,
  BrainCircuit,
  Check,
  CheckCircle2,
  ChevronDown,
  ChevronRight,
  Circle,
  ClipboardPaste,
  Clock,
  Copy,
  Cpu,
  FileSearch,
  FileText,
  Image as ImageIcon,
  Layers,
  Loader2,
  Quote,
  RefreshCw,
  ScanLine,
  ShieldAlert,
  Sparkles,
  Target,
  TrendingUp,
  Upload,
  Wand2,
  X,
  Zap,
} from 'lucide-react'
import { extractErrorMessage, skillBridgeApi } from '../api/client'

const MAX_FILE_BYTES = 25 * 1024 * 1024
const MAX_FILE_MB = 25
const ALLOWED_EXTENSIONS = ['pdf', 'jpg', 'jpeg', 'png', 'webp', 'bmp', 'wps', 'doc', 'docx', 'txt', 'md', 'rtf']
const IMAGE_EXTENSIONS = ['jpg', 'jpeg', 'png', 'webp', 'bmp']
const WPS_EXTENSIONS = ['wps', 'doc', 'docx']
const ACCEPT_ATTR =
  '.pdf,.jpg,.jpeg,.png,.webp,.bmp,.wps,.doc,.docx,.txt,.md,.rtf,application/pdf,image/png,image/jpeg,image/webp,image/bmp,application/msword,application/vnd.openxmlformats-officedocument.wordprocessingml.document'

const DOMAIN_OPTIONS = [
  { id: 'auto', label: 'Auto-detect from resume / role' },
  { id: 'hardware', label: 'Hardware / Embedded / VLSI' },
  { id: 'civil', label: 'Civil / Construction / BIM' },
  { id: 'mechanical', label: 'Mechanical / Industrial' },
  { id: 'business', label: 'Business / Operations / QA' },
  { id: 'software', label: 'Software / Data' },
]

const MODE_BADGES = {
  gemini_vision: { label: 'Gemini AI', className: 'pill-cyan' },
  gemini_text: { label: 'Gemini AI', className: 'pill-cyan' },
  pdf_text: { label: 'PDF Text', className: 'pill-indigo' },
  document_text: { label: 'Document Text', className: 'pill-indigo' },
  local_ocr: { label: 'Local OCR', className: 'pill-indigo' },
  offline_fallback: { label: 'Offline Fallback', className: 'pill-amber' },
  live_text: { label: 'Live Data', className: 'pill-emerald' },
  user_override: { label: 'Edited Text', className: 'pill-emerald' },
  combined: { label: 'Combined Input', className: 'pill-cyan' },
}

const IMPORTANCE_STYLES = {
  Critical: 'pill-rose',
  High: 'pill-amber',
  Medium: 'pill-cyan',
  Low: 'pill-slate',
}

const INPUT_MODE_LABELS = {
  file: 'File upload',
  live_text: 'Live data',
  combined: 'File + live data',
  override: 'Edited preview',
}

const SAMPLE_LIVE_TEXT = `Alex Morgan — Software & Data Analyst
SUMMARY
Software analyst with 2 years supporting internal dashboards and release testing.
EXPERIENCE
- Wrote basic scripts for data cleanup and ad-hoc reporting.
- Manual testing of web features before release.
- Helped the team troubleshoot bugs and document fixes.
- Worked on REST endpoints and SQL queries for internal dashboards.
SKILLS
Python, SQL, Git, REST APIs, pytest, React, Docker`

function badgeFor(mode) {
  return MODE_BADGES[mode] || { label: mode || 'Unknown', className: 'pill-slate' }
}

function extensionOf(name) {
  const match = /\.([a-z0-9]+)$/i.exec(name || '')
  return match ? match[1].toLowerCase() : ''
}

function formatBytes(bytes) {
  if (!bytes && bytes !== 0) return ''
  if (bytes >= 1024 * 1024) return `${(bytes / (1024 * 1024)).toFixed(2)} MB`
  if (bytes >= 1024) return `${Math.round(bytes / 1024)} KB`
  return `${bytes} B`
}

function escapeRegExp(value) {
  return value.replace(/[.*+?^${}()|[\]\\]/g, '\\$&')
}

function buildOptimizedText(text, changes, accepted) {
  let output = text || ''
  for (const change of changes || []) {
    if (!accepted.has(change.change_id)) continue
    const pattern = new RegExp(escapeRegExp(change.original_phrase), 'i')
    if (pattern.test(output)) {
      output = output.replace(pattern, change.suggested_phrase)
    }
  }
  return output
}

function ScoreRing({ value, label, tone = 'cyan' }) {
  const pct = Math.max(0, Math.min(100, Number(value) || 0))
  const radius = 42
  const circumference = 2 * Math.PI * radius
  const stroke = tone === 'emerald' ? '#34d399' : tone === 'amber' ? '#fbbf24' : '#22d3ee'
  return (
    <div className="relative flex h-32 w-32 shrink-0 items-center justify-center">
      <svg className="h-32 w-32 -rotate-90" viewBox="0 0 100 100" aria-hidden="true">
        <circle cx="50" cy="50" r={radius} fill="none" stroke="rgba(148,163,184,0.18)" strokeWidth="9" />
        <circle
          cx="50"
          cy="50"
          r={radius}
          fill="none"
          stroke={stroke}
          strokeWidth="9"
          strokeLinecap="round"
          strokeDasharray={circumference}
          strokeDashoffset={circumference * (1 - pct / 100)}
          className="transition-all duration-700"
        />
      </svg>
      <div className="absolute text-center">
        <p className="text-2xl font-bold text-white">{pct.toFixed(1)}%</p>
        <p className="text-[10px] font-semibold uppercase tracking-wider text-slate-400">{label}</p>
      </div>
    </div>
  )
}

export default function ResumeOptimizerPanel({
  roles,
  targetRole,
  onSelectRole,
  saved,
  onPersist,
  onSendToDiagnostic,
  userId,
  onRemoveResume,
}) {
  const savedResult = saved?.result || null
  const [inputTab, setInputTab] = useState(saved?.inputMode === 'live_text' ? 'live' : 'file')
  const [file, setFile] = useState(null)
  const [previewUrl, setPreviewUrl] = useState('')
  const [fileName, setFileName] = useState(saved?.fileName || '')
  const [domain, setDomain] = useState('auto')
  const [selectedRole, setSelectedRole] = useState(saved?.targetRole || targetRole || 'ai_ml_engineer')
  const [liveText, setLiveText] = useState(saved?.liveText || '')
  const [jobDescription, setJobDescription] = useState(saved?.jobDescription || '')
  const [text, setText] = useState(saved?.editedText || savedResult?.extracted_text || '')
  const [result, setResult] = useState(savedResult)
  const [accepted, setAccepted] = useState(
    () => new Set(saved?.acceptedChangeIds || savedResult?.word_changes?.map((c) => c.change_id) || []),
  )
  const [busy, setBusy] = useState('')
  const [uploadProgress, setUploadProgress] = useState(0)
  const [error, setError] = useState('')
  const [dragging, setDragging] = useState(false)
  const [copied, setCopied] = useState(false)
  const [copiedChangeId, setCopiedChangeId] = useState('')
  const [openPhases, setOpenPhases] = useState(() => new Set([1, 2, 3]))
  const [openWeeks, setOpenWeeks] = useState(() => new Set())

  const fileInputRef = useRef(null)
  const copyTimerRef = useRef(null)
  const changeCopyTimerRef = useRef(null)

  useEffect(() => {
    setSelectedRole(targetRole || 'ai_ml_engineer')
  }, [targetRole])

  useEffect(
    () => () => {
      if (copyTimerRef.current) clearTimeout(copyTimerRef.current)
      if (changeCopyTimerRef.current) clearTimeout(changeCopyTimerRef.current)
    },
    [],
  )

  useEffect(() => {
    if (!file) {
      setPreviewUrl('')
      return undefined
    }
    const url = URL.createObjectURL(file)
    setPreviewUrl(url)
    return () => URL.revokeObjectURL(url)
  }, [file])

  const trackGroups = useMemo(() => {
    const groups = new Map()
    for (const role of roles || []) {
      const track = role.domain_track || 'Software Engineering'
      if (!groups.has(track)) groups.set(track, [])
      groups.get(track).push(role)
    }
    return [...groups.entries()]
  }, [roles])

  const activeRole = (roles || []).find((role) => role.role_id === selectedRole)
  const changes = result?.word_changes || []
  const matchedStrengths = result?.matched_strengths || []
  const missingKeywords = result?.missing_keywords || []
  const acceptedCount = changes.filter((change) => accepted.has(change.change_id)).length
  const optimizedText = useMemo(
    () => buildOptimizedText(result?.extracted_text || text, changes, accepted),
    [result, text, changes, accepted],
  )

  const selectedExt = file ? extensionOf(file.name) : ''
  const fileIsImage = IMAGE_EXTENSIONS.includes(selectedExt)
  const fileIsPdf = selectedExt === 'pdf'
  const isWpsFile = WPS_EXTENSIONS.includes(selectedExt)

  const modeBadge = badgeFor(result?.extraction_mode)
  const usesGemini = String(result?.extraction_mode || '').startsWith('gemini')
  const isAnalyzing = busy === 'file'
  const isLiveScreening = busy === 'live'
  const isReanalyzing = busy === 'reanalyze'

  const fileMeta = result?.file_metadata || {}
  const hasProcessedFile = Boolean(fileMeta.filename)
  const formatLabel = fileMeta.extension ? String(fileMeta.extension).toUpperCase() : ''
  const sizeLabel =
    typeof fileMeta.size_mb === 'number' ? `${fileMeta.size_mb.toFixed(2)} MB` : ''
  const pageLabel = fileMeta.page_count ? `${fileMeta.page_count} page${fileMeta.page_count === 1 ? '' : 's'}` : ''
  const inputModeLabel = INPUT_MODE_LABELS[result?.input_mode] || 'File upload'
  const selectedSizeMb = file?.size ? `${(file.size / (1024 * 1024)).toFixed(2)} MB` : ''

  const persist = (nextResult, nextAccepted, nextText, nextFile) => {
    if (!nextResult || !onPersist) return
    onPersist({
      targetRole: nextResult.target_role.role_id,
      result: nextResult,
      acceptedChangeIds: [...nextAccepted],
      editedText: nextText ?? nextResult.extracted_text,
      fileName: nextFile ?? fileName,
      resumeId: nextResult.resume_id || null,
      liveText,
      jobDescription,
      inputMode: nextResult.input_mode,
      updatedAt: new Date().toISOString(),
    })
  }

  const validateFile = (candidate) => {
    if (!candidate) return 'Choose a resume file first.'
    const ext = extensionOf(candidate.name)
    if (!ALLOWED_EXTENSIONS.includes(ext)) {
      return 'Unsupported file. Upload a PDF, JPG/PNG/WEBP/BMP, WPS Office (.wps/.doc/.docx), or TXT file.'
    }
    if (candidate.size === 0) return 'That file is empty. Choose a different file.'
    if (candidate.size > MAX_FILE_BYTES) {
      return `That file is ${formatBytes(candidate.size)}. The maximum upload is ${MAX_FILE_MB} MB — compress it and try again.`
    }
    return ''
  }

  const handleFile = (candidate) => {
    const message = validateFile(candidate)
    if (message) {
      setError(message)
      return
    }
    setError('')
    setFile(candidate)
    setFileName(candidate.name)
  }

  const clearFile = () => {
    setFile(null)
    setFileName('')
    setUploadProgress(0)
  }

  const onDrop = (event) => {
    event.preventDefault()
    setDragging(false)
    const dropped = event.dataTransfer?.files?.[0]
    if (dropped) handleFile(dropped)
  }

  const applyResult = (res) => {
    const nextAccepted = new Set((res.word_changes || []).map((change) => change.change_id))
    setResult(res)
    setAccepted(nextAccepted)
    setText(res.extracted_text || '')
    setSelectedRole(res.target_role.role_id)
    setOpenPhases(new Set([1, 2, 3]))
    setOpenWeeks(new Set())
    persist(res, nextAccepted, res.extracted_text, fileName)
    return nextAccepted
  }

  const runScreen = async ({ source = 'file', role = selectedRole } = {}) => {
    setError('')
    const trimmedLive = liveText.trim()
    if (source === 'file') {
      const message = validateFile(file)
      if (message) {
        setError(message)
        return
      }
    } else if (trimmedLive.length < 20) {
      setError('Paste at least 20 characters of resume text or project updates to run a screening.')
      return
    }

    setBusy(source)
    setUploadProgress(0)
    try {
      const formData = new FormData()
      if (source === 'file' && file) formData.append('file', file, file.name)
      formData.append('target_role', role)
      if (userId) formData.append('user_id', userId)
      if (domain !== 'auto') formData.append('current_domain', domain)
      if (trimmedLive) formData.append('live_resume_text', trimmedLive)
      if (jobDescription.trim()) formData.append('target_job_description', jobDescription.trim())

      const res = await skillBridgeApi.screenResume(formData, {
        onUploadProgress: (event) => {
          if (event?.total) {
            setUploadProgress(Math.min(99, Math.round((event.loaded / event.total) * 100)))
          }
        },
      })
      setUploadProgress(100)
      applyResult(res)
    } catch (err) {
      setError(extractErrorMessage(err))
    } finally {
      setBusy('')
      setUploadProgress(0)
    }
  }

  const runOverride = async (overrideText, role = selectedRole) => {
    setError('')
    if (!overrideText || overrideText.trim().length < 20) {
      setError('Add at least 20 characters of resume text before re-analyzing.')
      return
    }
    setBusy('reanalyze')
    try {
      const formData = new FormData()
      formData.append('target_role', role)
      if (userId) formData.append('user_id', userId)
      if (domain !== 'auto') formData.append('current_domain', domain)
      formData.append('extracted_text_override', overrideText)
      formData.append('live_resume_text', overrideText)
      if (jobDescription.trim()) formData.append('target_job_description', jobDescription.trim())

      const res = await skillBridgeApi.screenResume(formData)
      applyResult(res)
    } catch (err) {
      setError(extractErrorMessage(err))
    } finally {
      setBusy('')
    }
  }

  const handleRoleSelect = (nextRole) => {
    setSelectedRole(nextRole)
    onSelectRole?.(nextRole)
    const base = result?.extracted_text || text || ''
    if (base.trim().length >= 20) {
      runOverride(base, nextRole)
    } else if (liveText.trim().length >= 20) {
      runScreen({ source: 'live', role: nextRole })
    }
  }

  const toggleChange = (changeId) => {
    const next = new Set(accepted)
    if (next.has(changeId)) next.delete(changeId)
    else next.add(changeId)
    setAccepted(next)
    persist(result, next, text, fileName)
  }

  const toggleAll = () => {
    const next = acceptedCount === changes.length ? new Set() : new Set(changes.map((c) => c.change_id))
    setAccepted(next)
    persist(result, next, text, fileName)
  }

  const copyOptimized = async () => {
    try {
      await navigator.clipboard.writeText(optimizedText)
      setCopied(true)
      if (copyTimerRef.current) clearTimeout(copyTimerRef.current)
      copyTimerRef.current = setTimeout(() => setCopied(false), 1800)
    } catch {
      setError('Clipboard is unavailable in this browser. Select the text and copy manually.')
    }
  }

  const copyPhrase = async (change) => {
    try {
      await navigator.clipboard.writeText(change.suggested_phrase)
      setCopiedChangeId(change.change_id)
      if (changeCopyTimerRef.current) clearTimeout(changeCopyTimerRef.current)
      changeCopyTimerRef.current = setTimeout(() => setCopiedChangeId(''), 1600)
    } catch {
      setError('Clipboard is unavailable in this browser. Select the phrase and copy manually.')
    }
  }

  const togglePhase = (phaseNumber) => {
    const next = new Set(openPhases)
    if (next.has(phaseNumber)) next.delete(phaseNumber)
    else next.add(phaseNumber)
    setOpenPhases(next)
  }

  const toggleWeek = (phaseNumber, weekNumber) => {
    const key = `${phaseNumber}-${weekNumber}`
    const next = new Set(openWeeks)
    if (next.has(key)) next.delete(key)
    else next.add(key)
    setOpenWeeks(next)
  }

  return (
    <div className="space-y-6">
      {error && (
        <div
          role="alert"
          className="flex items-start gap-2 rounded-2xl border border-rose-500/35 bg-rose-500/10 px-4 py-3 text-xs text-rose-200"
        >
          <AlertCircle className="mt-0.5 h-3.5 w-3.5 shrink-0" />
          <span>{error}</span>
        </div>
      )}

      {/* Upload + Live Data input card */}
      <div className="glass-card p-5 sm:p-6">
        <div className="flex flex-col gap-3 sm:flex-row sm:items-end sm:justify-between">
          <div>
            <span className="eyebrow">Resume upload &amp; screening studio</span>
            <h3 className="mt-1.5 flex items-center gap-2 text-base font-semibold text-white">
              <ScanLine className="h-4 w-4 text-cyan-300" />
              Multi-Format Resume Screening
            </h3>
            <p className="mt-1 max-w-2xl text-xs leading-relaxed text-slate-400">
              Upload a PDF, resume photo, or WPS Office file up to 25 MB, or paste live resume data
              and screen instantly. Gemini AI is used when configured, with a deterministic offline
              fallback so screening always completes.
            </p>
          </div>
          {result?.extraction_mode && (
            <span className={`pill ${modeBadge.className} shrink-0`}>{modeBadge.label}</span>
          )}
        </div>

        <div className="mt-4 flex flex-wrap items-center gap-1.5">
          <span className="pill pill-slate px-2 py-0 text-[10px]">PDF</span>
          <span className="pill pill-slate px-2 py-0 text-[10px]">JPG / PNG / WEBP / BMP</span>
          <span className="pill pill-slate px-2 py-0 text-[10px]">WPS Office (.wps/.doc/.docx)</span>
          <span className="pill pill-cyan px-2 py-0 text-[10px]">Up to 25 MB</span>
          <span className="pill pill-emerald px-2 py-0 text-[10px]">Live Data Input</span>
        </div>

        {/* Input tabs */}
        <div className="mt-4 flex flex-wrap gap-2 rounded-2xl border border-slate-800/70 bg-slate-950/40 p-1.5">
          <button
            type="button"
            onClick={() => setInputTab('file')}
            className={`nav-tab flex-1 justify-center sm:flex-none ${inputTab === 'file' ? 'nav-tab-active' : ''}`}
            aria-pressed={inputTab === 'file'}
          >
            <Upload className="h-3.5 w-3.5" />
            Upload File
          </button>
          <button
            type="button"
            onClick={() => setInputTab('live')}
            className={`nav-tab flex-1 justify-center sm:flex-none ${inputTab === 'live' ? 'nav-tab-active' : ''}`}
            aria-pressed={inputTab === 'live'}
          >
            <ClipboardPaste className="h-3.5 w-3.5" />
            Live Data Input
          </button>
        </div>

        <div className="mt-4 grid grid-cols-1 gap-4 lg:grid-cols-12">
          <div className="lg:col-span-7">
            {inputTab === 'file' ? (
              <>
                <div
                  role="button"
                  tabIndex={0}
                  aria-label="Upload resume file"
                  onClick={() => fileInputRef.current?.click()}
                  onKeyDown={(event) => {
                    if (event.key === 'Enter' || event.key === ' ') {
                      event.preventDefault()
                      fileInputRef.current?.click()
                    }
                  }}
                  onDragOver={(event) => {
                    event.preventDefault()
                    setDragging(true)
                  }}
                  onDragLeave={() => setDragging(false)}
                  onDrop={onDrop}
                  className={`flex min-h-[190px] cursor-pointer items-center justify-center gap-4 rounded-2xl border-2 border-dashed px-4 py-5 text-center transition-colors ${
                    dragging
                      ? 'border-cyan-400/70 bg-cyan-400/10'
                      : 'border-slate-700/80 bg-slate-950/40 hover:border-cyan-400/45'
                  }`}
                >
                  {file && previewUrl ? (
                    <div className="flex w-full items-center gap-4 text-left">
                      {fileIsImage ? (
                        <img
                          src={previewUrl}
                          alt="Selected resume preview"
                          className="h-28 w-24 shrink-0 rounded-xl border border-slate-700 object-cover object-top"
                        />
                      ) : fileIsPdf ? (
                        <iframe
                          title="PDF resume preview"
                          src={`${previewUrl}#toolbar=0&navpanes=0&view=FitH`}
                          className="h-28 w-24 shrink-0 rounded-xl border border-slate-700 bg-white"
                        />
                      ) : (
                        <div className="flex h-28 w-24 shrink-0 flex-col items-center justify-center gap-1 rounded-xl border border-slate-700 bg-slate-900/70">
                          {isWpsFile ? (
                            <FileText className="h-8 w-8 text-cyan-300" />
                          ) : (
                            <FileSearch className="h-8 w-8 text-cyan-300" />
                          )}
                          <span className="text-[10px] font-semibold uppercase tracking-wider text-slate-400">
                            {selectedExt || 'file'}
                          </span>
                        </div>
                      )}
                      <div className="min-w-0 flex-1">
                        <p className="truncate text-sm font-semibold text-white">{fileName || 'resume'}</p>
                        <p className="mt-0.5 text-[11px] text-slate-400">
                          {selectedSizeMb} · {selectedExt.toUpperCase()} · max {MAX_FILE_MB} MB
                        </p>
                        <p className="mt-2 text-[11px] text-cyan-200">
                          Click or drop to replace the file.
                        </p>
                        <button
                          type="button"
                          onClick={(event) => {
                            event.stopPropagation()
                            clearFile()
                          }}
                          className="btn btn-ghost btn-sm mt-2 px-2 py-1 text-[11px]"
                        >
                          <X className="h-3 w-3" />
                          Remove file
                        </button>
                      </div>
                    </div>
                  ) : (
                    <div>
                      <div className="mx-auto flex h-11 w-11 items-center justify-center rounded-2xl border border-cyan-400/25 bg-cyan-400/10">
                        <Upload className="h-5 w-5 text-cyan-300" />
                      </div>
                      <p className="mt-3 text-sm font-semibold text-white">
                        Drag &amp; drop your resume file
                      </p>
                      <p className="mt-1 text-[11px] text-slate-400">
                        PDF · JPG/JPEG · PNG · WEBP · BMP · WPS Office · up to {MAX_FILE_MB} MB
                      </p>
                      {saved?.fileName && (
                        <div className="mt-2 flex flex-col items-center gap-1">
                          <p className="text-[11px] text-emerald-200/90">
                            Restored last screening for {saved.fileName}
                          </p>
                          {onRemoveResume && (
                            <button
                              type="button"
                              onClick={onRemoveResume}
                              className="inline-flex items-center gap-1 text-[10px] font-semibold text-rose-300 transition hover:text-rose-200"
                            >
                              <X className="h-3 w-3" />
                              Remove saved resume
                            </button>
                          )}
                        </div>
                      )}
                    </div>
                  )}
                </div>
                <input
                  ref={fileInputRef}
                  type="file"
                  accept={ACCEPT_ATTR}
                  className="hidden"
                  onChange={(event) => {
                    const candidate = event.target.files?.[0]
                    if (candidate) handleFile(candidate)
                    event.target.value = ''
                  }}
                />

                {(isAnalyzing || uploadProgress > 0) && (
                  <div className="mt-3">
                    <div className="flex items-center justify-between text-[11px] text-slate-400">
                      <span>{uploadProgress < 100 ? 'Uploading resume…' : 'Upload complete · screening…'}</span>
                      <span>{uploadProgress}%</span>
                    </div>
                    <div className="progress-track mt-1">
                      <div
                        className="progress-fill progress-fill-cyan"
                        style={{ width: `${Math.max(6, uploadProgress)}%` }}
                      />
                    </div>
                  </div>
                )}

                <button
                  type="button"
                  onClick={() => runScreen({ source: 'file' })}
                  disabled={!file || Boolean(busy)}
                  className="btn btn-primary mt-3 w-full"
                >
                  {isAnalyzing ? (
                    <Loader2 className="h-4 w-4 animate-spin" />
                  ) : (
                    <Wand2 className="h-4 w-4" />
                  )}
                  {isAnalyzing ? 'Uploading & screening…' : 'Screen & Optimize Resume'}
                </button>
              </>
            ) : (
              <div className="rounded-2xl border border-slate-700/80 bg-slate-950/40 p-3">
                <div className="flex items-center justify-between gap-2">
                  <label htmlFor="live-resume-text" className="label mb-0">
                    Live resume data, projects &amp; updates
                  </label>
                  <button
                    type="button"
                    onClick={() => setLiveText(SAMPLE_LIVE_TEXT)}
                    className="btn btn-ghost btn-sm px-2 py-1 text-[11px]"
                  >
                    <ClipboardPaste className="h-3 w-3" />
                    Insert sample
                  </button>
                </div>
                <textarea
                  id="live-resume-text"
                  value={liveText}
                  onChange={(event) => setLiveText(event.target.value)}
                  rows={9}
                  placeholder="Paste or type your resume bullets, project updates, certifications, or achievements here. No file upload is required."
                  className="input-field mt-2 font-mono text-xs leading-relaxed"
                />
                <div className="mt-2 flex flex-wrap items-center gap-2">
                  <span className="text-[11px] text-slate-500">
                    {liveText.trim().split(/\s+/).filter(Boolean).length} words ·{' '}
                    {liveText.trim().length} chars
                  </span>
                  {liveText && (
                    <button
                      type="button"
                      onClick={() => setLiveText('')}
                      className="btn btn-ghost btn-sm px-2 py-1 text-[11px]"
                    >
                      <X className="h-3 w-3" />
                      Clear
                    </button>
                  )}
                </div>
                <button
                  type="button"
                  onClick={() => runScreen({ source: 'live' })}
                  disabled={Boolean(busy) || liveText.trim().length < 20}
                  className="btn btn-primary mt-3 w-full"
                >
                  {isLiveScreening ? (
                    <Loader2 className="h-4 w-4 animate-spin" />
                  ) : (
                    <Sparkles className="h-4 w-4" />
                  )}
                  {isLiveScreening ? 'Running live screening…' : 'Run Live Role Screening'}
                </button>
                <p className="mt-2 text-[11px] leading-relaxed text-slate-500">
                  Screening runs immediately on your pasted data. Add an optional target job
                  description on the right to sharpen ATS keyword alignment.
                </p>
              </div>
            )}
          </div>

          <div className="space-y-3 lg:col-span-5">
            <div>
              <label htmlFor="resume-target-role" className="label">
                Target role (synced with workspace)
              </label>
              <select
                id="resume-target-role"
                value={selectedRole}
                onChange={(event) => handleRoleSelect(event.target.value)}
                className="input-field text-xs"
              >
                {trackGroups.map(([track, trackRoles]) => (
                  <optgroup key={track} label={track}>
                    {trackRoles.map((role) => (
                      <option key={role.role_id} value={role.role_id}>
                        {role.title}
                      </option>
                    ))}
                  </optgroup>
                ))}
              </select>
              {activeRole?.domain_track && (
                <p className="mt-1.5 flex items-center gap-1 text-[11px] text-slate-400">
                  <Layers className="h-3 w-3" />
                  {activeRole.domain_track}
                </p>
              )}
            </div>

            <div>
              <label htmlFor="resume-domain" className="label">
                Current domain (optional fallback hint)
              </label>
              <select
                id="resume-domain"
                value={domain}
                onChange={(event) => setDomain(event.target.value)}
                className="input-field text-xs"
              >
                {DOMAIN_OPTIONS.map((option) => (
                  <option key={option.id} value={option.id}>
                    {option.label}
                  </option>
                ))}
              </select>
            </div>

            <div>
              <label htmlFor="target-job-description" className="label">
                Target job description (optional)
              </label>
              <textarea
                id="target-job-description"
                value={jobDescription}
                onChange={(event) => setJobDescription(event.target.value)}
                rows={4}
                placeholder="Paste the job posting to add its exact keywords to your ATS alignment score."
                className="input-field text-xs leading-relaxed"
              />
            </div>

            {result?.screening_summary && (
              <div className="glass-inset p-3">
                <p className="text-[10px] font-semibold uppercase tracking-wider text-slate-400">
                  Latest screening
                </p>
                <p className="mt-1 text-[11px] leading-relaxed text-slate-300">
                  {result.screening_summary}
                </p>
              </div>
            )}
          </div>
        </div>
      </div>

      {result && (
        <>
          {/* Screening score header */}
          <div className="glass-card p-5 sm:p-6">
            <div className="flex flex-col gap-2 sm:flex-row sm:items-start sm:justify-between">
              <div>
                <span className="eyebrow">Role screening dashboard</span>
                <h3 className="mt-1.5 flex items-center gap-2 text-base font-semibold text-white">
                  <Target className="h-4 w-4 text-cyan-300" />
                  {result.target_role.short_title} Screening Score
                </h3>
                <p className="mt-1 text-xs text-slate-400">{result.target_role.domain_track}</p>
              </div>
              <div className="flex flex-wrap items-center gap-1.5">
                <span className={`pill ${modeBadge.className}`}>{modeBadge.label}</span>
                <span className={`pill ${usesGemini ? 'pill-cyan' : 'pill-amber'}`}>
                  <Cpu className="h-3 w-3" />
                  {usesGemini ? 'Gemini AI' : 'Offline Fallback'}
                </span>
                <span className="pill pill-slate">
                  <Layers className="h-3 w-3" />
                  {inputModeLabel}
                </span>
              </div>
            </div>

            <div className="mt-5 grid grid-cols-1 gap-4 md:grid-cols-12">
              <div className="glass-inset flex items-center gap-4 p-4 md:col-span-4">
                <ScoreRing value={result.role_match_score} label="Role Match" tone="cyan" />
                <div>
                  <p className="text-[10px] font-semibold uppercase tracking-wider text-slate-400">
                    Overall fit
                  </p>
                  <p className="mt-1 text-xs leading-relaxed text-slate-300">
                    {result.role_match_score >= 70
                      ? 'Competitive for this role with targeted polish.'
                      : result.role_match_score >= 45
                        ? 'Promising pivot — close the critical gap keywords.'
                        : 'Early pivot — build the Phase 1 bridge evidence.'}
                  </p>
                </div>
              </div>

              <div className="glass-inset flex items-center gap-4 p-4 md:col-span-4">
                <ScoreRing value={result.ats_keyword_score} label="ATS Alignment" tone="emerald" />
                <div className="min-w-0">
                  <p className="text-[10px] font-semibold uppercase tracking-wider text-slate-400">
                    Keyword coverage
                  </p>
                  <p className="mt-1 text-xs leading-relaxed text-slate-300">
                    {matchedStrengths.length} matched strengths · {missingKeywords.length} ranked gaps
                  </p>
                </div>
              </div>

              <div className="glass-inset space-y-2 p-4 md:col-span-4">
                <div>
                  <p className="text-[10px] font-semibold uppercase tracking-wider text-slate-400">
                    Processed input
                  </p>
                  <p className="mt-1 text-sm font-semibold text-white">
                    {hasProcessedFile ? formatLabel : inputModeLabel}
                    {sizeLabel ? <span className="text-slate-400"> · {sizeLabel}</span> : null}
                  </p>
                  <p className="mt-0.5 text-[11px] text-slate-500">
                    {hasProcessedFile ? fileMeta.filename : 'Live text input'}
                    {pageLabel ? ` · ${pageLabel}` : ''}
                  </p>
                </div>
                <div className="flex flex-wrap gap-1.5">
                  <span className="pill pill-emerald px-2 py-0 text-[10px]">
                    <TrendingUp className="h-2.5 w-2.5" />
                    Readiness {result.readiness_before}% → {result.projected_readiness_after}%
                  </span>
                  <span className="pill pill-slate px-2 py-0 text-[10px]">
                    {result.skills_at_target}/{result.total_required_skills} skills at target
                  </span>
                  <span className="pill pill-slate px-2 py-0 text-[10px]">
                    <Clock className="h-2.5 w-2.5" />
                    {result.total_gap_hours}h gap study
                  </span>
                </div>
              </div>
            </div>

            <p className="mt-4 text-xs leading-relaxed text-slate-300">{result.screening_summary}</p>
            <p className="mt-1 text-xs leading-relaxed text-slate-400">{result.optimization_summary}</p>
            {result.extraction_notes && (
              <p className="mt-2 text-[11px] leading-relaxed text-slate-500">{result.extraction_notes}</p>
            )}

            <div className="mt-4 flex flex-wrap items-center gap-2">
              <span className="text-[11px] font-semibold uppercase tracking-wider text-slate-400">
                Role keywords injected
              </span>
              {(result.role_keywords_added || []).map((keyword) => (
                <span key={keyword} className="pill pill-cyan">
                  {keyword}
                </span>
              ))}
            </div>

            {result.detected_skills?.length > 0 && (
              <div className="mt-4">
                <p className="text-[11px] font-semibold uppercase tracking-wider text-slate-400">
                  Detected evidence
                </p>
                <div className="mt-2 flex flex-wrap gap-1.5">
                  {result.detected_skills.slice(0, 12).map((skill) => (
                    <span key={skill.skill_id} className="pill pill-slate">
                      {skill.skill_name} · {Math.round(skill.score)}%
                    </span>
                  ))}
                </div>
              </div>
            )}
          </div>

          {/* Matched strengths + missing keywords */}
          <div className="grid grid-cols-1 gap-4 xl:grid-cols-2">
            <div className="glass-card p-5 sm:p-6">
              <div className="flex items-start justify-between gap-2">
                <div>
                  <span className="eyebrow">Matched relevant experience</span>
                  <h3 className="mt-1.5 flex items-center gap-2 text-base font-semibold text-white">
                    <CheckCircle2 className="h-4 w-4 text-emerald-300" />
                    Strengths &amp; Evidence
                  </h3>
                </div>
                <span className="pill pill-emerald shrink-0">{matchedStrengths.length} matched</span>
              </div>

              <div className="mt-4 space-y-2.5">
                {matchedStrengths.length === 0 && (
                  <p className="rounded-xl border border-slate-800/80 bg-slate-950/40 p-3 text-[11px] text-slate-400">
                    No strong role-aligned evidence found yet. Add projects or bullets that use the
                    target role keywords, or paste more live data.
                  </p>
                )}
                {matchedStrengths.map((strength) => (
                  <div
                    key={strength.skill_id}
                    className="rounded-2xl border border-emerald-500/25 bg-emerald-500/[0.05] p-3.5"
                  >
                    <div className="flex items-start justify-between gap-2">
                      <p className="text-xs font-semibold text-white">{strength.skill_name}</p>
                      <div className="flex shrink-0 items-center gap-1.5">
                        <span className="pill pill-slate px-1.5 py-0 text-[10px]">
                          {(strength.weight * 100).toFixed(0)}% weight
                        </span>
                        <span className="pill pill-emerald px-1.5 py-0 text-[10px]">
                          {Math.round(strength.relevance * 100)}% fit
                        </span>
                      </div>
                    </div>
                    <p className="mt-2 flex items-start gap-1.5 rounded-xl border border-slate-800/70 bg-slate-950/40 p-2.5 text-[11px] leading-relaxed text-slate-300">
                      <Quote className="mt-0.5 h-3 w-3 shrink-0 text-emerald-300/80" />
                      <span>{strength.evidence}</span>
                    </p>
                    <div className="mt-2 flex flex-wrap items-center gap-1">
                      <span className="text-[10px] font-semibold uppercase tracking-wider text-slate-500">
                        Score {Math.round(strength.current_score)}%
                      </span>
                      {(strength.matched_terms || []).map((term) => (
                        <span key={term} className="pill pill-cyan px-1.5 py-0 text-[10px]">
                          {term}
                        </span>
                      ))}
                    </div>
                  </div>
                ))}
              </div>
            </div>

            <div className="glass-card p-5 sm:p-6">
              <div className="flex items-start justify-between gap-2">
                <div>
                  <span className="eyebrow">Missing role keywords &amp; gaps</span>
                  <h3 className="mt-1.5 flex items-center gap-2 text-base font-semibold text-white">
                    <ShieldAlert className="h-4 w-4 text-amber-300" />
                    Ranked By Hiring Impact
                  </h3>
                </div>
                <span className="pill pill-amber shrink-0">{missingKeywords.length} gaps</span>
              </div>

              <div className="mt-4 space-y-2.5">
                {missingKeywords.length === 0 && (
                  <p className="rounded-xl border border-slate-800/80 bg-slate-950/40 p-3 text-[11px] text-slate-400">
                    Strong coverage — no critical role keywords are missing for this target.
                  </p>
                )}
                {missingKeywords.map((gap) => (
                  <div
                    key={gap.skill_id}
                    className="rounded-2xl border border-slate-800/80 bg-slate-950/40 p-3.5"
                  >
                    <div className="flex items-start justify-between gap-2">
                      <p className="text-xs font-semibold text-white">{gap.keyword}</p>
                      <div className="flex shrink-0 items-center gap-1.5">
                        <span className={`pill ${IMPORTANCE_STYLES[gap.importance] || 'pill-slate'} px-1.5 py-0 text-[10px]`}>
                          {gap.importance}
                        </span>
                        <span className="pill pill-slate px-1.5 py-0 text-[10px]">
                          {(gap.weight * 100).toFixed(0)}% weight
                        </span>
                      </div>
                    </div>
                    <p className="mt-1.5 text-[11px] leading-relaxed text-slate-400">{gap.hiring_impact}</p>
                    <p className="mt-2 flex items-start gap-1.5 rounded-xl border border-amber-500/20 bg-amber-500/[0.05] p-2.5 text-[11px] leading-relaxed text-amber-50/90">
                      <Sparkles className="mt-0.5 h-3 w-3 shrink-0 text-amber-300/80" />
                      <span>{gap.suggested_evidence}</span>
                    </p>
                  </div>
                ))}
              </div>
            </div>
          </div>

          {/* Extracted text inspector */}
          <div className="glass-card p-5 sm:p-6">
            <div className="flex flex-col gap-2 sm:flex-row sm:items-start sm:justify-between">
              <div>
                <span className="eyebrow">Extraction inspector</span>
                <h3 className="mt-1.5 flex items-center gap-2 text-base font-semibold text-white">
                  <FileText className="h-4 w-4 text-indigo-300" />
                  Editable Resume Text
                </h3>
                <p className="mt-1 text-xs text-slate-400">
                  Fix extraction mistakes or add missing bullets, then re-run the screening without
                  re-uploading the file.
                </p>
              </div>
              <span className={`pill ${modeBadge.className} shrink-0`}>{modeBadge.label}</span>
            </div>

            <textarea
              value={text}
              onChange={(event) => setText(event.target.value)}
              rows={9}
              aria-label="Extracted resume text"
              className="input-field mt-4 font-mono text-xs leading-relaxed"
            />

            <div className="mt-3 flex flex-wrap items-center gap-2">
              <button
                type="button"
                onClick={() => runOverride(text)}
                disabled={Boolean(busy) || text.trim().length < 20}
                className="btn btn-secondary btn-sm"
              >
                {isReanalyzing ? (
                  <Loader2 className="h-3.5 w-3.5 animate-spin" />
                ) : (
                  <RefreshCw className="h-3.5 w-3.5" />
                )}
                {isReanalyzing ? 'Re-screening…' : 'Re-Run Screening'}
              </button>
              <button
                type="button"
                onClick={() => setText(result.extracted_text || '')}
                className="btn btn-ghost btn-sm"
              >
                <Sparkles className="h-3.5 w-3.5" />
                Reset to extracted
              </button>
              <span className="text-[11px] text-slate-500">
                {text.trim().split(/\s+/).filter(Boolean).length} words
              </span>
            </div>
          </div>

          {/* Word diff */}
          <div className="glass-card p-5 sm:p-6">
            <div className="flex flex-col gap-3 sm:flex-row sm:items-start sm:justify-between">
              <div>
                <span className="eyebrow">Role-switch word diff</span>
                <h3 className="mt-1.5 flex items-center gap-2 text-base font-semibold text-white">
                  <ArrowRight className="h-4 w-4 text-amber-300" />
                  Before → After Word Upgrades
                </h3>
                <p className="mt-1 text-xs text-slate-400">
                  Legacy domain duties become target-role evidence. Apply the rewrites you want,
                  copy phrases individually, then copy the optimized resume text.
                </p>
              </div>
              <div className="flex shrink-0 flex-wrap gap-2">
                <button type="button" onClick={toggleAll} className="btn btn-ghost btn-sm">
                  {acceptedCount === changes.length ? <Circle className="h-3.5 w-3.5" /> : <Check className="h-3.5 w-3.5" />}
                  {acceptedCount === changes.length ? 'Deselect all' : 'Accept all'}
                </button>
                <button type="button" onClick={copyOptimized} className="btn btn-secondary btn-sm">
                  {copied ? <CheckCircle2 className="h-3.5 w-3.5" /> : <Copy className="h-3.5 w-3.5" />}
                  {copied ? 'Copied' : 'Copy Optimized Resume Text'}
                </button>
              </div>
            </div>

            <p className="mt-3 text-[11px] font-semibold uppercase tracking-wider text-slate-400">
              {acceptedCount} of {changes.length} rewrites accepted
            </p>

            <div className="mt-3 space-y-3">
              {changes.map((change) => {
                const isAccepted = accepted.has(change.change_id)
                return (
                  <div
                    key={change.change_id}
                    className={`rounded-2xl border p-4 transition-colors ${
                      isAccepted
                        ? 'border-emerald-500/30 bg-emerald-500/[0.06]'
                        : 'border-slate-800/80 bg-slate-950/40'
                    }`}
                  >
                    <div className="flex items-start justify-between gap-3">
                      <span className="pill pill-slate px-2 py-0 text-[10px]">{change.section}</span>
                      <div className="flex flex-wrap items-center gap-1.5">
                        <button
                          type="button"
                          onClick={() => copyPhrase(change)}
                          className="inline-flex items-center gap-1 rounded-full border border-slate-600/70 bg-slate-800/60 px-2.5 py-1 text-[11px] font-semibold text-slate-300 transition-colors hover:border-cyan-400/40 hover:text-cyan-100"
                        >
                          {copiedChangeId === change.change_id ? (
                            <CheckCircle2 className="h-3.5 w-3.5" />
                          ) : (
                            <Copy className="h-3.5 w-3.5" />
                          )}
                          {copiedChangeId === change.change_id ? 'Copied phrase' : 'Copy phrase'}
                        </button>
                        <button
                          type="button"
                          aria-pressed={isAccepted}
                          onClick={() => toggleChange(change.change_id)}
                          className={`inline-flex items-center gap-1.5 rounded-full border px-2.5 py-1 text-[11px] font-semibold transition-colors ${
                            isAccepted
                              ? 'border-emerald-400/50 bg-emerald-400/15 text-emerald-200'
                              : 'border-slate-600/70 bg-slate-800/60 text-slate-300 hover:border-emerald-400/40'
                          }`}
                        >
                          {isAccepted ? (
                            <CheckCircle2 className="h-3.5 w-3.5" />
                          ) : (
                            <Circle className="h-3.5 w-3.5" />
                          )}
                          {isAccepted ? 'Applied' : 'Apply change'}
                        </button>
                      </div>
                    </div>

                    <div className="mt-3 grid grid-cols-1 gap-2 md:grid-cols-2">
                      <div className="rounded-xl border border-rose-500/25 bg-rose-500/[0.07] p-3">
                        <p className="text-[10px] font-semibold uppercase tracking-wider text-rose-300/80">
                          Original phrase
                        </p>
                        <p className="mt-1 text-xs leading-relaxed text-rose-100/90 line-through decoration-rose-400/40">
                          {change.original_phrase}
                        </p>
                      </div>
                      <div
                        className={`rounded-xl border p-3 ${
                          isAccepted
                            ? 'border-emerald-400/40 bg-emerald-400/[0.09] shadow-[0_0_24px_-12px_rgba(16,185,129,0.7)]'
                            : 'border-slate-700/70 bg-slate-900/50'
                        }`}
                      >
                        <p className="text-[10px] font-semibold uppercase tracking-wider text-emerald-300/90">
                          Role-aligned upgrade
                        </p>
                        <p className="mt-1 text-xs leading-relaxed text-emerald-50">
                          {change.suggested_phrase}
                        </p>
                      </div>
                    </div>

                    <div className="mt-3 flex flex-wrap items-center gap-1.5">
                      {(change.added_keywords || []).map((keyword) => (
                        <span key={keyword} className="pill pill-amber px-2 py-0 text-[10px]">
                          <Zap className="h-2.5 w-2.5" />
                          {keyword}
                        </span>
                      ))}
                    </div>
                    <p className="mt-2 text-[11px] leading-relaxed text-slate-400">
                      {change.impact_reason}
                    </p>
                  </div>
                )
              })}
            </div>
          </div>

          {/* Preparation roadmap */}
          <div className="glass-card p-5 sm:p-6">
            <div className="flex flex-col gap-2 sm:flex-row sm:items-start sm:justify-between">
              <div>
                <span className="eyebrow">Guided preparation</span>
                <h3 className="mt-1.5 flex items-center gap-2 text-base font-semibold text-white">
                  <BrainCircuit className="h-4 w-4 text-cyan-300" />
                  3-Phase Skill Preparation Roadmap
                </h3>
                <p className="mt-1 max-w-2xl text-xs text-slate-400">
                  Phase 1 bridges transferable skills, Phase 2 builds the core target-role stack, and
                  Phase 3 turns the work into interview and portfolio proof. Synced to your active
                  workspace.
                </p>
              </div>
              <span className="pill pill-cyan shrink-0">
                {result.preparation_roadmap.length} phases ·{' '}
                {result.preparation_roadmap.reduce((sum, phase) => sum + (phase.total_hours || 0), 0).toFixed(0)}h
              </span>
            </div>

            <div className="mt-4 space-y-3">
              {result.preparation_roadmap.map((phase) => {
                const phaseOpen = openPhases.has(phase.phase_number)
                return (
                  <div key={phase.phase_number} className="rounded-2xl border border-slate-800/80 bg-slate-950/40">
                    <button
                      type="button"
                      onClick={() => togglePhase(phase.phase_number)}
                      aria-expanded={phaseOpen}
                      className="flex w-full items-start justify-between gap-3 px-4 py-3 text-left"
                    >
                      <div className="flex items-start gap-3">
                        <span className="mt-0.5 flex h-7 w-7 shrink-0 items-center justify-center rounded-full border border-cyan-400/30 bg-cyan-400/10 text-xs font-bold text-cyan-200">
                          {phase.phase_number}
                        </span>
                        <div>
                          <p className="text-sm font-semibold text-white">{phase.title}</p>
                          <p className="mt-0.5 text-[11px] leading-relaxed text-slate-400">
                            {phase.subtitle}
                          </p>
                        </div>
                      </div>
                      <div className="flex shrink-0 items-center gap-2">
                        <span className="pill pill-slate px-2 py-0 text-[10px]">
                          {phase.duration_weeks} wks
                        </span>
                        {phaseOpen ? (
                          <ChevronDown className="h-4 w-4 text-slate-400" />
                        ) : (
                          <ChevronRight className="h-4 w-4 text-slate-400" />
                        )}
                      </div>
                    </button>

                    {phaseOpen && (
                      <div className="space-y-3 border-t border-slate-800/70 px-4 py-4">
                        <div className="flex flex-wrap gap-1.5">
                          <span className="pill pill-emerald px-2 py-0 text-[10px]">
                            +{phase.expected_readiness_gain}% readiness
                          </span>
                          <span className="pill pill-slate px-2 py-0 text-[10px]">
                            <Clock className="h-2.5 w-2.5" />
                            {phase.total_hours}h total
                          </span>
                          <span className="pill pill-slate px-2 py-0 text-[10px]">
                            ~{phase.weekly_hours}h / week
                          </span>
                        </div>

                        {phase.skills.length > 0 && (
                          <div className="grid grid-cols-1 gap-2 md:grid-cols-2">
                            {phase.skills.map((skill) => (
                              <div key={skill.skill_id} className="glass-inset p-3">
                                <div className="flex items-start justify-between gap-2">
                                  <p className="text-xs font-semibold text-white">{skill.skill_name}</p>
                                  <span className="pill pill-rose px-1.5 py-0 text-[10px]">
                                    gap {skill.gap}
                                  </span>
                                </div>
                                <p className="mt-1 text-[11px] text-slate-400">
                                  {skill.current_score}% → {skill.target_score}% · {skill.est_hours}h
                                </p>
                                <p className="mt-1.5 text-[11px] leading-relaxed text-slate-300">
                                  <span className="font-semibold text-slate-200">Project:</span>{' '}
                                  {skill.deliverable}
                                </p>
                                <div className="mt-2 flex flex-wrap gap-1">
                                  {(skill.topics || []).slice(0, 4).map((topic) => (
                                    <span key={topic} className="pill pill-slate px-1.5 py-0 text-[10px]">
                                      {topic}
                                    </span>
                                  ))}
                                </div>
                                <button
                                  type="button"
                                  onClick={() => onSendToDiagnostic?.(skill.skill_id)}
                                  className="btn btn-ghost btn-sm mt-2 px-2 py-1 text-[11px]"
                                >
                                  <Target className="h-3 w-3" />
                                  Verify in Diagnostic Lab
                                </button>
                              </div>
                            ))}
                          </div>
                        )}

                        <div className="space-y-2">
                          {phase.weeks.map((week) => {
                            const weekKey = `${phase.phase_number}-${week.week_number}`
                            const weekOpen = openWeeks.has(weekKey)
                            return (
                              <div key={weekKey} className="rounded-xl border border-slate-800/80 bg-slate-900/40">
                                <button
                                  type="button"
                                  onClick={() => toggleWeek(phase.phase_number, week.week_number)}
                                  aria-expanded={weekOpen}
                                  className="flex w-full items-center justify-between gap-2 px-3 py-2 text-left"
                                >
                                  <div className="flex min-w-0 items-center gap-2">
                                    <span className="pill pill-cyan px-1.5 py-0 text-[10px]">
                                      W{week.week_number}
                                    </span>
                                    <p className="truncate text-xs font-medium text-slate-200">
                                      {week.focus}
                                    </p>
                                  </div>
                                  <div className="flex shrink-0 items-center gap-2">
                                    <span className="text-[10px] text-slate-500">{week.estimated_hours}h</span>
                                    {weekOpen ? (
                                      <ChevronDown className="h-3.5 w-3.5 text-slate-400" />
                                    ) : (
                                      <ChevronRight className="h-3.5 w-3.5 text-slate-400" />
                                    )}
                                  </div>
                                </button>
                                {weekOpen && (
                                  <div className="border-t border-slate-800/70 px-3 py-2.5">
                                    <ul className="space-y-1.5">
                                      {week.milestones.map((milestone) => (
                                        <li key={milestone} className="flex items-start gap-1.5 text-[11px] leading-relaxed text-slate-300">
                                          <CheckCircle2 className="mt-0.5 h-3 w-3 shrink-0 text-emerald-400/80" />
                                          {milestone}
                                        </li>
                                      ))}
                                    </ul>
                                    <div className="mt-2 flex flex-wrap gap-1">
                                      {(week.topics || []).map((topic) => (
                                        <span key={topic} className="pill pill-slate px-1.5 py-0 text-[10px]">
                                          {topic}
                                        </span>
                                      ))}
                                    </div>
                                    <p className="mt-2 text-[11px] text-slate-400">
                                      <span className="font-semibold text-slate-200">Deliverable:</span>{' '}
                                      {week.deliverable}
                                    </p>
                                  </div>
                                )}
                              </div>
                            )
                          })}
                        </div>

                        {phase.mini_projects.length > 0 && (
                          <div className="rounded-xl border border-amber-500/20 bg-amber-500/[0.05] p-3">
                            <p className="flex items-center gap-1.5 text-[10px] font-semibold uppercase tracking-wider text-amber-200/90">
                              <Zap className="h-3 w-3" />
                              Project checkpoints
                            </p>
                            <ul className="mt-1.5 space-y-1">
                              {phase.mini_projects.map((project) => (
                                <li key={project} className="flex items-start gap-1.5 text-[11px] leading-relaxed text-amber-50/85">
                                  <ImageIcon className="mt-0.5 h-3 w-3 shrink-0 text-amber-300/70" />
                                  {project}
                                </li>
                              ))}
                            </ul>
                          </div>
                        )}
                      </div>
                    )}
                  </div>
                )
              })}
            </div>
          </div>
        </>
      )}
    </div>
  )
}
