import { useEffect, useState, lazy, Suspense, type FormEvent, type ReactNode } from 'react'
import {
  TrendingUp,
  TrendingDown,
  PiggyBank,
  Plus,
  ArrowUpRight,
  ArrowDownRight,
  Receipt,
} from 'lucide-react'
import { api, type Summary, type Transaction } from '../api/client'

// Recharts est lourd : on le charge à la demande (chunk séparé).
const Analytics = lazy(() => import('./Charts'))

const eur = new Intl.NumberFormat('fr-FR', { style: 'currency', currency: 'EUR' })
const card = 'rounded-2xl border border-indigo-200/[0.08] bg-white/[0.04] backdrop-blur-xl'

function fmtDate(d: string): string {
  const date = new Date(d)
  if (isNaN(date.getTime())) return d
  return new Intl.DateTimeFormat('fr-FR', { day: '2-digit', month: 'short' }).format(date)
}

function catHue(name: string): number {
  let h = 0
  for (let i = 0; i < name.length; i++) h = (h * 31 + name.charCodeAt(i)) % 360
  return h
}

export default function Dashboard() {
  const [summary, setSummary] = useState<Summary | null>(null)
  const [transactions, setTransactions] = useState<Transaction[]>([])
  const [error, setError] = useState<string | null>(null)
  const [loading, setLoading] = useState(true)
  const [reloadKey, setReloadKey] = useState(0)

  async function refresh() {
    try {
      setError(null)
      const [s, txs] = await Promise.all([api.getSummary(), api.getTransactions()])
      setSummary(s)
      setTransactions(txs)
    } catch (e) {
      setError(e instanceof Error ? e.message : String(e))
    } finally {
      setLoading(false)
    }
  }

  function handleChanged() {
    refresh()
    setReloadKey((k) => k + 1)
  }

  useEffect(() => {
    refresh()
  }, [])

  return (
    <div className="relative z-10 min-h-screen">
      <TopBar />
      <main className="mx-auto w-full max-w-3xl space-y-4 px-4 py-6 sm:px-6">
        {error && (
          <div className="rounded-2xl border border-rose-500/30 bg-rose-500/10 p-4 text-sm text-rose-200">
            Erreur API : {error}
            <div className="mt-1 text-xs text-rose-300/70">
              Le serveur tourne-t-il ? <code>uvicorn api.main:app --reload</code>
            </div>
          </div>
        )}

        <Hero summary={summary} loading={loading} />
        <StatRow summary={summary} loading={loading} />
        <Suspense fallback={<div className={`${card} h-64 animate-pulse`} />}>
          <Analytics reloadKey={reloadKey} />
        </Suspense>
        <AddTransactionForm onAdded={handleChanged} />
        <Activity transactions={transactions} loading={loading} />
      </main>
    </div>
  )
}

function TopBar() {
  return (
    <header className="sticky top-0 z-20 border-b border-white/[0.06] bg-[#0A0E1A]/70 backdrop-blur-xl">
      <div className="mx-auto flex max-w-3xl items-center justify-between px-4 py-3.5 sm:px-6">
        <div className="flex items-center gap-2.5">
          <div className="grid h-9 w-9 place-items-center rounded-xl bg-gradient-to-br from-violet-500 to-cyan-400 shadow-lg shadow-violet-500/30">
            <svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="white" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round">
              <path d="M7 4v9" />
              <path d="M17 4v9" />
              <path d="M7 4c4 1.5 6 1.5 10 0" />
              <circle cx="7" cy="16" r="3" />
              <circle cx="17" cy="16" r="3" />
            </svg>
          </div>
          <div className="leading-none">
            <div className="text-lg font-extrabold tracking-tight">LYRA</div>
            <div className="text-[10px] font-medium uppercase tracking-[0.2em] text-white/35">Budget</div>
          </div>
        </div>
        <div className="grid h-9 w-9 place-items-center rounded-full border border-white/10 bg-white/[0.04] text-xs font-semibold text-white/60">
          FO
        </div>
      </div>
    </header>
  )
}

function Hero({ summary, loading }: { summary: Summary | null; loading: boolean }) {
  const balance = summary?.balance ?? 0
  return (
    <section className={`${card} fade-in relative overflow-hidden p-6 sm:p-7`}>
      <div className="pointer-events-none absolute -right-12 -top-16 h-52 w-52 rounded-full bg-violet-600/25 blur-3xl" />
      <div className="relative">
        <div className="text-sm font-medium text-white/45">Solde disponible</div>
        <div
          className={`mt-2 text-4xl font-extrabold tracking-tight tabular sm:text-5xl ${
            balance >= 0 ? 'text-white' : 'text-rose-300'
          }`}
        >
          {loading ? '—' : eur.format(balance)}
        </div>
        <div className="mt-5 flex flex-wrap gap-x-6 gap-y-2 text-sm">
          <span className="inline-flex items-center gap-1.5 text-emerald-400">
            <ArrowUpRight size={16} strokeWidth={2.5} />
            <span className="tabular font-semibold">{loading ? '—' : eur.format(summary?.total_income ?? 0)}</span>
            <span className="text-white/35">revenus</span>
          </span>
          <span className="inline-flex items-center gap-1.5 text-rose-400">
            <ArrowDownRight size={16} strokeWidth={2.5} />
            <span className="tabular font-semibold">{loading ? '—' : eur.format(summary?.total_expenses ?? 0)}</span>
            <span className="text-white/35">dépenses</span>
          </span>
        </div>
      </div>
    </section>
  )
}

function StatRow({ summary, loading }: { summary: Summary | null; loading: boolean }) {
  return (
    <section className="grid grid-cols-3 gap-3">
      <StatCard
        icon={<TrendingUp size={16} strokeWidth={2.5} />}
        label="Revenus"
        value={summary?.total_income}
        loading={loading}
        accent="text-emerald-400 bg-emerald-400/10"
      />
      <StatCard
        icon={<TrendingDown size={16} strokeWidth={2.5} />}
        label="Dépenses"
        value={summary?.total_expenses}
        loading={loading}
        accent="text-rose-400 bg-rose-400/10"
      />
      <StatCard
        icon={<PiggyBank size={16} strokeWidth={2.5} />}
        label="Épargne"
        value={summary?.total_savings}
        loading={loading}
        accent="text-violet-400 bg-violet-400/10"
      />
    </section>
  )
}

function StatCard({
  icon,
  label,
  value,
  loading,
  accent,
}: {
  icon: ReactNode
  label: string
  value: number | undefined
  loading: boolean
  accent: string
}) {
  return (
    <div className={`${card} p-3.5 sm:p-4`}>
      <div className={`mb-2.5 inline-grid h-8 w-8 place-items-center rounded-lg ${accent}`}>{icon}</div>
      <div className="text-[10px] font-medium uppercase tracking-wider text-white/40">{label}</div>
      <div className="mt-0.5 truncate text-sm font-bold tabular sm:text-base">
        {loading || value === undefined ? '—' : eur.format(value)}
      </div>
    </div>
  )
}

function AddTransactionForm({ onAdded }: { onAdded: () => void }) {
  const [type, setType] = useState<'income' | 'expense'>('expense')
  const [label, setLabel] = useState('')
  const [amount, setAmount] = useState('')
  const [category, setCategory] = useState('')
  const [date, setDate] = useState('')
  const [submitting, setSubmitting] = useState(false)
  const [formError, setFormError] = useState<string | null>(null)

  async function handleSubmit(e: FormEvent) {
    e.preventDefault()
    setFormError(null)
    const value = parseFloat(amount.replace(',', '.'))
    if (!label.trim() || !category.trim() || !(value > 0)) {
      setFormError('Libellé, catégorie et montant (> 0) sont requis.')
      return
    }
    setSubmitting(true)
    try {
      await api.createTransaction({
        type,
        label: label.trim(),
        amount: value,
        category: category.trim(),
        date: date || undefined,
      })
      setLabel('')
      setAmount('')
      setCategory('')
      setDate('')
      onAdded()
    } catch (err) {
      setFormError(err instanceof Error ? err.message : String(err))
    } finally {
      setSubmitting(false)
    }
  }

  const field =
    'w-full rounded-xl border border-white/[0.08] bg-white/[0.03] px-3.5 py-2.5 text-sm text-white placeholder-white/30 outline-none transition focus:border-violet-500/60 focus:ring-2 focus:ring-violet-500/20 [color-scheme:dark]'

  const seg = (active: boolean, on: string) =>
    `rounded-lg py-2 text-sm font-semibold transition ${
      active ? `${on} text-white shadow` : 'text-white/50 hover:text-white/80'
    }`

  return (
    <form onSubmit={handleSubmit} className={`${card} p-5`}>
      <h2 className="mb-4 text-sm font-semibold text-white/80">Nouvelle transaction</h2>

      <div className="mb-4 grid grid-cols-2 gap-1 rounded-xl bg-white/[0.04] p-1">
        <button type="button" onClick={() => setType('expense')} className={seg(type === 'expense', 'bg-rose-500/90')}>
          Dépense
        </button>
        <button type="button" onClick={() => setType('income')} className={seg(type === 'income', 'bg-emerald-500/90')}>
          Revenu
        </button>
      </div>

      <div className="grid grid-cols-1 gap-3 sm:grid-cols-2">
        <input className={field} placeholder="Libellé" value={label} onChange={(e) => setLabel(e.target.value)} />
        <input
          className={field}
          placeholder="Montant (€)"
          inputMode="decimal"
          value={amount}
          onChange={(e) => setAmount(e.target.value)}
        />
        <input className={field} placeholder="Catégorie" value={category} onChange={(e) => setCategory(e.target.value)} />
        <input className={field} type="date" value={date} onChange={(e) => setDate(e.target.value)} />
      </div>

      <button
        type="submit"
        disabled={submitting}
        className="mt-4 inline-flex w-full items-center justify-center gap-2 rounded-xl bg-gradient-to-r from-violet-500 to-violet-600 px-4 py-2.5 text-sm font-semibold text-white shadow-lg shadow-violet-500/25 transition hover:from-violet-400 hover:to-violet-500 active:scale-[0.99] disabled:opacity-50"
      >
        <Plus size={16} strokeWidth={2.5} />
        {submitting ? 'Ajout…' : 'Ajouter'}
      </button>

      {formError && <div className="mt-3 text-sm text-rose-300">{formError}</div>}
    </form>
  )
}

function Activity({ transactions, loading }: { transactions: Transaction[]; loading: boolean }) {
  return (
    <section className={`${card} overflow-hidden`}>
      <div className="flex items-center justify-between px-5 py-4">
        <h2 className="text-sm font-semibold text-white/80">Activité récente</h2>
        {!loading && (
          <span className="rounded-full bg-white/[0.06] px-2 py-0.5 text-xs font-medium text-white/50">
            {transactions.length}
          </span>
        )}
      </div>

      {loading ? (
        <SkeletonRows />
      ) : transactions.length === 0 ? (
        <EmptyState />
      ) : (
        <ul className="divide-y divide-white/[0.05]">
          {transactions.map((tx) => (
            <Row key={tx.id} tx={tx} />
          ))}
        </ul>
      )}
    </section>
  )
}

function Row({ tx }: { tx: Transaction }) {
  const hue = catHue(tx.category)
  const income = tx.type === 'income'
  return (
    <li className="flex items-center gap-3 px-5 py-3 transition hover:bg-white/[0.025]">
      <div
        className="grid h-10 w-10 shrink-0 place-items-center rounded-full text-sm font-bold"
        style={{ backgroundColor: `hsl(${hue} 65% 60% / 0.16)`, color: `hsl(${hue} 70% 70%)` }}
      >
        {tx.category.charAt(0).toUpperCase()}
      </div>
      <div className="min-w-0 flex-1">
        <div className="truncate text-sm font-medium text-white/90">{tx.label}</div>
        <div className="truncate text-xs text-white/40">
          {fmtDate(tx.date)} · {tx.category}
        </div>
      </div>
      <div className={`shrink-0 text-sm font-semibold tabular ${income ? 'text-emerald-400' : 'text-white/85'}`}>
        {income ? '+' : '−'}
        {eur.format(tx.amount)}
      </div>
    </li>
  )
}

function SkeletonRows() {
  return (
    <ul className="divide-y divide-white/[0.05]">
      {Array.from({ length: 5 }).map((_, i) => (
        <li key={i} className="flex items-center gap-3 px-5 py-3">
          <div className="h-10 w-10 shrink-0 animate-pulse rounded-full bg-white/[0.06]" />
          <div className="flex-1 space-y-2">
            <div className="h-3 w-1/3 animate-pulse rounded bg-white/[0.06]" />
            <div className="h-2.5 w-1/4 animate-pulse rounded bg-white/[0.04]" />
          </div>
          <div className="h-3 w-16 animate-pulse rounded bg-white/[0.06]" />
        </li>
      ))}
    </ul>
  )
}

function EmptyState() {
  return (
    <div className="flex flex-col items-center gap-3 px-5 py-12 text-center">
      <div className="grid h-12 w-12 place-items-center rounded-2xl bg-white/[0.05] text-white/40">
        <Receipt size={22} />
      </div>
      <div className="text-sm text-white/50">Aucune transaction pour le moment.</div>
      <div className="text-xs text-white/30">Ajoute ta première transaction ci-dessus.</div>
    </div>
  )
}
