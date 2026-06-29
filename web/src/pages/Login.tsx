import { useState, type FormEvent } from 'react'
import { ApiError } from '../api/client'
import { useAuth } from '../data/AuthContext'

export default function Login() {
  const { login, register } = useAuth()
  const [mode, setMode] = useState<'login' | 'register'>('login')
  const [email, setEmail] = useState('')
  const [password, setPassword] = useState('')
  const [displayName, setDisplayName] = useState('')
  const [error, setError] = useState<string | null>(null)
  const [busy, setBusy] = useState(false)

  const isRegister = mode === 'register'

  async function submit(e: FormEvent) {
    e.preventDefault()
    setError(null)
    setBusy(true)
    try {
      if (isRegister) await register(email, password, displayName || undefined)
      else await login(email, password)
      // Succès : l'AuthProvider bascule en « authed », l'app s'affiche.
    } catch (err) {
      setError(friendlyError(err, isRegister))
      setBusy(false)
    }
  }

  return (
    <div className="relative z-10 grid min-h-screen place-items-center px-4">
      <div className="w-full max-w-sm">
        <div className="mb-8 flex flex-col items-center gap-3">
          <div className="grid h-14 w-14 place-items-center rounded-2xl bg-gradient-to-br from-violet-500 to-cyan-400 shadow-lg shadow-violet-500/30">
            <svg width="26" height="26" viewBox="0 0 24 24" fill="none" stroke="white" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round">
              <path d="M7 4v9" />
              <path d="M17 4v9" />
              <path d="M7 4c4 1.5 6 1.5 10 0" />
              <circle cx="7" cy="16" r="3" />
              <circle cx="17" cy="16" r="3" />
            </svg>
          </div>
          <div className="text-center">
            <div className="text-2xl font-extrabold tracking-tight">LYRA</div>
            <div className="text-[11px] font-medium uppercase tracking-[0.2em] text-white/35">
              {isRegister ? 'Créer un compte' : 'Connexion'}
            </div>
          </div>
        </div>

        <form
          onSubmit={submit}
          className="rounded-3xl border border-white/[0.08] bg-white/[0.03] p-6 backdrop-blur-xl"
        >
          {isRegister && (
            <Field
              label="Nom (optionnel)"
              type="text"
              value={displayName}
              onChange={setDisplayName}
              placeholder="Florent"
              autoComplete="name"
            />
          )}
          <Field
            label="Email"
            type="email"
            value={email}
            onChange={setEmail}
            placeholder="vous@exemple.com"
            autoComplete="email"
            required
          />
          <Field
            label="Mot de passe"
            type="password"
            value={password}
            onChange={setPassword}
            placeholder="••••••••"
            autoComplete={isRegister ? 'new-password' : 'current-password'}
            required
            minLength={isRegister ? 8 : undefined}
            hint={isRegister ? '8 caractères minimum' : undefined}
          />

          {error && (
            <div className="mb-4 rounded-xl border border-rose-500/30 bg-rose-500/10 px-3 py-2 text-sm text-rose-200">
              {error}
            </div>
          )}

          <button
            type="submit"
            disabled={busy}
            className="w-full rounded-2xl bg-gradient-to-r from-violet-500 to-cyan-400 py-3 text-sm font-semibold text-white shadow-lg shadow-violet-500/25 transition hover:opacity-95 disabled:opacity-50"
          >
            {busy ? '…' : isRegister ? 'Créer mon compte' : 'Se connecter'}
          </button>
        </form>

        <button
          onClick={() => {
            setMode(isRegister ? 'login' : 'register')
            setError(null)
          }}
          className="mt-5 w-full text-center text-sm text-white/50 transition hover:text-white/80"
        >
          {isRegister ? (
            <>Déjà un compte ? <span className="text-violet-300">Se connecter</span></>
          ) : (
            <>Pas encore de compte ? <span className="text-violet-300">Créer un compte</span></>
          )}
        </button>
      </div>
    </div>
  )
}

function Field({
  label,
  hint,
  onChange,
  ...props
}: {
  label: string
  hint?: string
  onChange: (v: string) => void
} & Omit<React.InputHTMLAttributes<HTMLInputElement>, 'onChange'>) {
  return (
    <label className="mb-4 block">
      <span className="mb-1.5 block text-xs font-medium text-white/55">{label}</span>
      <input
        {...props}
        onChange={(e) => onChange(e.target.value)}
        className="w-full rounded-xl border border-white/10 bg-white/[0.04] px-3.5 py-2.5 text-sm text-white placeholder:text-white/25 outline-none transition focus:border-violet-400/50 focus:bg-white/[0.06]"
      />
      {hint && <span className="mt-1 block text-[11px] text-white/30">{hint}</span>}
    </label>
  )
}

function friendlyError(err: unknown, isRegister: boolean): string {
  if (err instanceof ApiError) {
    if (err.status === 409) return 'Cet email est déjà utilisé.'
    if (err.status === 401) return 'Email ou mot de passe incorrect.'
    if (err.status === 422) return 'Vérifie le format de l’email et du mot de passe (8 caractères min).'
  }
  return isRegister ? 'Inscription impossible. Réessaie.' : 'Connexion impossible. Réessaie.'
}
