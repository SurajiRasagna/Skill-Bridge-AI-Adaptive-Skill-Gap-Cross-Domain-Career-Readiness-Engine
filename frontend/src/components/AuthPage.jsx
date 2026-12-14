import React, { useState } from 'react'
import {
  AlertCircle,
  ArrowLeft,
  ArrowRight,
  BrainCircuit,
  CheckCircle2,
  ChevronRight,
  Eye,
  EyeOff,
  Gauge,
  Loader2,
  Lock,
  Mail,
  Route,
  ScanText,
  ShieldCheck,
  Sparkles,
  User,
  Users,
  Zap,
} from 'lucide-react'
import {
  MIN_PASSWORD_LENGTH,
  authenticate,
  deriveNameFromEmail,
  isValidEmail,
  isValidPassword,
} from '../lib/auth'

const FEATURES = [
  {
    icon: ScanText,
    title: 'Semantic evidence extraction',
    copy: 'Resume and project text is parsed into canonical skills with verbatim proof.',
  },
  {
    icon: Route,
    title: 'ROI-ranked gap roadmap',
    copy: 'Every gap is sequenced by readiness lift per study hour, not guesswork.',
  },
  {
    icon: BrainCircuit,
    title: 'Live adaptive diagnostics',
    copy: 'Rubric-graded answers update mastery with Elo and Bayesian recalibration.',
  },
]

function FieldError({ children }) {
  if (!children) return null
  return <p className="mt-1.5 text-[11px] font-medium text-rose-300">{children}</p>
}

export default function AuthPage({ onAuthenticated, savedUsers = [], onQuickContinue, onCancel }) {
  const [mode, setMode] = useState('signin')
  const [name, setName] = useState('')
  const [email, setEmail] = useState('')
  const [password, setPassword] = useState('')
  const [showPassword, setShowPassword] = useState(false)
  const [error, setError] = useState('')
  const [isSubmitting, setIsSubmitting] = useState(false)
  const [demoLoading, setDemoLoading] = useState(false)

  const isSignUp = mode === 'signup'
  const busy = isSubmitting || demoLoading

  const switchMode = (nextMode) => {
    setMode(nextMode)
    setError('')
  }

  const validate = () => {
    if (isSignUp && !name.trim()) return 'Please enter your full name to create an account.'
    if (!isValidEmail(email)) return 'Please enter a valid Gmail or email address.'
    if (!isValidPassword(password)) {
      return `Password must be at least ${MIN_PASSWORD_LENGTH} characters.`
    }
    return ''
  }

  const handleSubmit = async (event) => {
    event.preventDefault()
    const validationError = validate()
    if (validationError) {
      setError(validationError)
      return
    }

    setIsSubmitting(true)
    setError('')
    try {
      const session = await authenticate({
        mode: isSignUp ? 'signup' : 'signin',
        name,
        email,
        password,
      })
      onAuthenticated(session)
    } catch (err) {
      setError(err?.message || 'Unable to start your session. Please try again.')
    } finally {
      setIsSubmitting(false)
    }
  }

  const handleDemo = async () => {
    setDemoLoading(true)
    setError('')
    try {
      const session = await authenticate({
        mode: 'signin',
        name: 'Ravi Deshmukh',
        email: 'ravi.deshmukh@skillbridge.demo',
        password: 'skillbridge',
      })
      onAuthenticated(session)
    } catch (err) {
      setError(err?.message || 'Unable to start the demo session.')
    } finally {
      setDemoLoading(false)
    }
  }

  const handleEmailBlur = () => {
    if (!isSignUp && !name.trim() && isValidEmail(email)) {
      setName(deriveNameFromEmail(email))
    }
  }

  const handleContinue = (user) => {
    if (!onQuickContinue) return
    setError('')
    onQuickContinue(user.email)
  }

  const roleLabel = (user) =>
    user.headline || user.currentRole || (user.targetRole || '').replaceAll('_', ' ')

  return (
    <div className="relative min-h-screen overflow-hidden">
      <div className="pointer-events-none absolute -left-32 top-[-10%] h-[28rem] w-[28rem] rounded-full bg-indigo-600/20 blur-[120px]" />
      <div className="pointer-events-none absolute right-[-10%] top-[10%] h-[24rem] w-[24rem] rounded-full bg-cyan-500/15 blur-[110px]" />
      <div className="pointer-events-none absolute bottom-[-15%] left-[35%] h-[22rem] w-[22rem] rounded-full bg-emerald-500/10 blur-[120px]" />

      <div className="relative mx-auto grid min-h-screen w-full max-w-7xl grid-cols-1 lg:grid-cols-[1.05fr_0.95fr]">
        {/* Brand / value panel */}
        <section className="hidden flex-col justify-between px-10 py-12 lg:flex xl:px-16">
          <div className="flex items-center gap-3">
            <div className="flex h-11 w-11 items-center justify-center rounded-2xl bg-brand-gradient shadow-glow-indigo">
              <Sparkles className="h-5 w-5 text-white" />
            </div>
            <div>
              <p className="text-lg font-bold tracking-tight text-white">SkillBridge AI</p>
              <p className="text-xs text-slate-400">Executive Career Readiness Studio</p>
            </div>
          </div>

          <div className="max-w-xl py-10">
            <span className="pill pill-cyan">
              <Zap className="h-3 w-3" />
              AI career intelligence
            </span>
            <h1 className="mt-5 text-balance text-4xl font-bold leading-[1.08] tracking-tight text-white xl:text-5xl">
              Turn experience into a{' '}
              <span className="gradient-text">verified career roadmap.</span>
            </h1>
            <p className="mt-4 max-w-lg text-sm leading-relaxed text-slate-400 xl:text-base">
              Benchmark what you can prove, rank every gap by return on study time, and validate
              mastery with adaptive diagnostics — all in one executive-grade workspace.
            </p>

            <div className="mt-8 space-y-4">
              {FEATURES.map((feature) => {
                const Icon = feature.icon
                return (
                  <div key={feature.title} className="flex items-start gap-3">
                    <div className="mt-0.5 flex h-9 w-9 shrink-0 items-center justify-center rounded-xl border border-cyan-400/20 bg-cyan-400/10">
                      <Icon className="h-4 w-4 text-cyan-300" />
                    </div>
                    <div>
                      <p className="text-sm font-semibold text-slate-100">{feature.title}</p>
                      <p className="mt-0.5 text-xs leading-relaxed text-slate-400">{feature.copy}</p>
                    </div>
                  </div>
                )
              })}
            </div>

            {/* Animated readiness preview */}
            <div className="glass-card mt-9 max-w-md overflow-hidden p-5">
              <div className="flex items-center justify-between">
                <div className="flex items-center gap-2">
                  <Gauge className="h-4 w-4 text-cyan-300" />
                  <span className="text-xs font-semibold uppercase tracking-wider text-slate-400">
                    Live readiness preview
                  </span>
                </div>
                <span className="pill pill-emerald">
                  <span className="h-1.5 w-1.5 animate-pulse-glow rounded-full bg-emerald-400" />
                  Elo live
                </span>
              </div>
              <div className="mt-4 flex items-end justify-between gap-4">
                <div>
                  <div className="text-4xl font-bold tracking-tight text-white">78.4%</div>
                  <p className="mt-1 text-xs text-slate-400">AI / ML Engineer track</p>
                </div>
                <span className="pill pill-cyan">Near-Ready</span>
              </div>
              <div className="progress-track mt-4">
                <div className="progress-fill progress-fill-primary" style={{ width: '78.4%' }} />
              </div>
              <div className="mt-4 flex items-center justify-between rounded-xl border border-slate-700/40 bg-slate-950/50 px-3 py-2">
                <span className="text-[11px] text-slate-400">#1 ROI lever</span>
                <span className="text-xs font-semibold text-cyan-200">LLM &amp; RAG Systems</span>
                <span className="text-[11px] font-semibold text-emerald-300">+12.4% lift</span>
              </div>
            </div>
          </div>

          <div className="flex flex-wrap items-center gap-x-5 gap-y-2 text-[11px] text-slate-500">
            <span className="inline-flex items-center gap-1.5">
              <ShieldCheck className="h-3.5 w-3.5 text-emerald-400" />
              Offline-safe deterministic fallback
            </span>
            <span className="inline-flex items-center gap-1.5">
              <CheckCircle2 className="h-3.5 w-3.5 text-cyan-400" />
              No credit card required
            </span>
          </div>
        </section>

        {/* Auth card */}
        <section className="flex items-center justify-center px-4 py-10 sm:px-8">
          <div className="w-full max-w-md animate-fade-up">
            {onCancel && (
              <div className="mb-3 flex justify-end">
                <button type="button" onClick={onCancel} className="btn btn-ghost btn-sm">
                  <ArrowLeft className="h-3.5 w-3.5" />
                  Back to workspace
                </button>
              </div>
            )}

            <div className="mb-6 flex items-center gap-3 lg:hidden">
              <div className="flex h-10 w-10 items-center justify-center rounded-xl bg-brand-gradient shadow-glow-indigo">
                <Sparkles className="h-5 w-5 text-white" />
              </div>
              <div>
                <p className="text-base font-bold text-white">SkillBridge AI</p>
                <p className="text-[11px] text-slate-400">Executive Career Readiness Studio</p>
              </div>
            </div>

            <div className="glass-card p-6 sm:p-7">
              <div className="flex items-start justify-between gap-4">
                <div>
                  <h2 className="text-xl font-bold tracking-tight text-white sm:text-2xl">
                    {isSignUp ? 'Create your account' : 'Welcome back'}
                  </h2>
                  <p className="mt-1 text-xs text-slate-400">
                    {isSignUp
                      ? 'Start building a verified, ROI-ranked career plan.'
                      : 'Sign in to open your readiness workspace.'}
                  </p>
                </div>
                <div className="flex h-10 w-10 items-center justify-center rounded-xl border border-cyan-400/20 bg-cyan-400/10">
                  <ShieldCheck className="h-5 w-5 text-cyan-300" />
                </div>
              </div>

              {/* Tabs */}
              <div className="mt-6 grid grid-cols-2 gap-1 rounded-xl border border-slate-800/80 bg-slate-950/60 p-1">
                {[
                  { id: 'signin', label: 'Sign In' },
                  { id: 'signup', label: 'Create Account' },
                ].map((tab) => {
                  const active = mode === tab.id
                  return (
                    <button
                      key={tab.id}
                      type="button"
                      onClick={() => switchMode(tab.id)}
                      className={`rounded-lg px-3 py-2 text-xs font-semibold transition-all duration-200 ${
                        active
                          ? 'bg-brand-gradient text-white shadow-glow-indigo'
                          : 'text-slate-400 hover:bg-slate-800/60 hover:text-white'
                      }`}
                    >
                      {tab.label}
                    </button>
                  )
                })}
              </div>

              <form onSubmit={handleSubmit} className="mt-6 space-y-4" noValidate>
                <div>
                  <label htmlFor="auth-name" className="label">
                    Full Name {isSignUp ? <span className="text-rose-400">*</span> : <span className="normal-case tracking-normal text-slate-500">(optional)</span>}
                  </label>
                  <div className="relative">
                    <User className="pointer-events-none absolute left-3.5 top-1/2 h-4 w-4 -translate-y-1/2 text-slate-500" />
                    <input
                      id="auth-name"
                      type="text"
                      value={name}
                      onChange={(event) => setName(event.target.value)}
                      placeholder={isSignUp ? 'Maya Chen' : 'Auto-filled from your email'}
                      autoComplete="name"
                      required={isSignUp}
                      className="input-field pl-10"
                    />
                  </div>
                </div>

                <div>
                  <label htmlFor="auth-email" className="label">
                    Gmail / Email <span className="text-rose-400">*</span>
                  </label>
                  <div className="relative">
                    <Mail className="pointer-events-none absolute left-3.5 top-1/2 h-4 w-4 -translate-y-1/2 text-slate-500" />
                    <input
                      id="auth-email"
                      type="email"
                      value={email}
                      onChange={(event) => setEmail(event.target.value)}
                      onBlur={handleEmailBlur}
                      placeholder="you@gmail.com"
                      autoComplete="email"
                      inputMode="email"
                      required
                      aria-invalid={Boolean(error) && !isValidEmail(email)}
                      className="input-field pl-10"
                    />
                  </div>
                  <FieldError>
                    {email && !isValidEmail(email) ? 'Enter a valid email such as you@gmail.com.' : ''}
                  </FieldError>
                </div>

                <div>
                  <label htmlFor="auth-password" className="label">
                    Password <span className="text-rose-400">*</span>
                  </label>
                  <div className="relative">
                    <Lock className="pointer-events-none absolute left-3.5 top-1/2 h-4 w-4 -translate-y-1/2 text-slate-500" />
                    <input
                      id="auth-password"
                      type={showPassword ? 'text' : 'password'}
                      value={password}
                      onChange={(event) => setPassword(event.target.value)}
                      placeholder={`At least ${MIN_PASSWORD_LENGTH} characters`}
                      autoComplete={isSignUp ? 'new-password' : 'current-password'}
                      required
                      minLength={MIN_PASSWORD_LENGTH}
                      className="input-field pl-10 pr-11"
                    />
                    <button
                      type="button"
                      onClick={() => setShowPassword((visible) => !visible)}
                      aria-label={showPassword ? 'Hide password' : 'Show password'}
                      className="absolute right-2 top-1/2 inline-flex h-8 w-8 -translate-y-1/2 items-center justify-center rounded-lg text-slate-400 transition hover:bg-slate-800/70 hover:text-cyan-200 focus-visible:ring-2 focus-visible:ring-cyan-400/60"
                    >
                      {showPassword ? <EyeOff className="h-4 w-4" /> : <Eye className="h-4 w-4" />}
                    </button>
                  </div>
                  <div className="mt-1.5 flex items-center justify-between text-[11px]">
                    <span className="text-slate-500">Minimum {MIN_PASSWORD_LENGTH} characters</span>
                    {password && isValidPassword(password) && (
                      <span className="inline-flex items-center gap-1 font-medium text-emerald-300">
                        <CheckCircle2 className="h-3 w-3" />
                        Strong enough
                      </span>
                    )}
                  </div>
                </div>

                {error && (
                  <div
                    role="alert"
                    className="flex items-start gap-2 rounded-xl border border-rose-500/35 bg-rose-500/10 px-3 py-2.5 text-xs text-rose-200"
                  >
                    <AlertCircle className="mt-0.5 h-3.5 w-3.5 shrink-0" />
                    <span>{error}</span>
                  </div>
                )}

                <button type="submit" disabled={busy} className="btn btn-primary btn-lg w-full">
                  {isSubmitting ? (
                    <>
                      <Loader2 className="h-4 w-4 animate-spin" />
                      {isSignUp ? 'Creating account...' : 'Signing in...'}
                    </>
                  ) : (
                    <>
                      {isSignUp ? 'Create Account' : 'Sign In'}
                      <ArrowRight className="h-4 w-4" />
                    </>
                  )}
                </button>
              </form>

              <div className="my-5 flex items-center gap-3">
                <span className="h-px flex-1 bg-slate-800" />
                <span className="text-[10px] font-semibold uppercase tracking-wider text-slate-500">
                  or
                </span>
                <span className="h-px flex-1 bg-slate-800" />
              </div>

              <button
                type="button"
                onClick={handleDemo}
                disabled={busy}
                className="btn btn-ghost w-full"
              >
                {demoLoading ? (
                  <Loader2 className="h-4 w-4 animate-spin" />
                ) : (
                  <Sparkles className="h-4 w-4 text-cyan-300" />
                )}
                Explore the demo workspace
              </button>

              <p className="mt-5 text-center text-[11px] leading-relaxed text-slate-500">
                Each account keeps its own skills, diagnostics, and readiness history in this browser.
                No password is ever saved.
              </p>
            </div>

            {savedUsers.length > 0 && (
              <div className="mt-4 rounded-2xl border border-slate-800/70 bg-slate-950/50 p-3">
                <div className="flex items-center justify-between px-1 pb-2">
                  <span className="inline-flex items-center gap-1.5 text-[10px] font-semibold uppercase tracking-[0.18em] text-slate-500">
                    <Users className="h-3.5 w-3.5 text-indigo-400" />
                    Saved workspaces
                  </span>
                  <span className="text-[10px] text-slate-500">{savedUsers.length} accounts</span>
                </div>
                <div className="max-h-56 space-y-1 overflow-y-auto pr-1">
                  {savedUsers.map((user) => (
                    <button
                      key={user.email}
                      type="button"
                      onClick={() => handleContinue(user)}
                      className="flex w-full items-center gap-2.5 rounded-xl border border-transparent px-2 py-2 text-left transition-all duration-200 hover:border-slate-700/60 hover:bg-slate-900/70"
                    >
                      <div className="flex h-8 w-8 shrink-0 items-center justify-center rounded-lg bg-brand-gradient text-[10px] font-bold text-white">
                        {user.initials}
                      </div>
                      <div className="min-w-0 flex-1">
                        <div className="flex items-center gap-1.5">
                          <p className="truncate text-xs font-semibold text-white">{user.name}</p>
                          {user.demo && <span className="pill pill-cyan px-1.5 py-0 text-[9px]">Demo</span>}
                        </div>
                        <p className="truncate text-[10px] text-slate-400">{user.email}</p>
                        <p className="truncate text-[10px] text-cyan-300/90">{roleLabel(user)}</p>
                      </div>
                      <ChevronRight className="h-3.5 w-3.5 shrink-0 text-slate-500" />
                    </button>
                  ))}
                </div>
              </div>
            )}

            <p className="mt-5 text-center text-xs text-slate-500">
              {isSignUp ? 'Already have an account?' : 'New to SkillBridge AI?'}{' '}
              <button
                type="button"
                onClick={() => switchMode(isSignUp ? 'signin' : 'signup')}
                className="font-semibold text-cyan-300 transition hover:text-cyan-200"
              >
                {isSignUp ? 'Sign in' : 'Create an account'}
              </button>
            </p>
          </div>
        </section>
      </div>
    </div>
  )
}
