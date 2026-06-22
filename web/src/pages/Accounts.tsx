import { useEffect, useState } from 'react'
import { Link } from 'react-router-dom'
import { Landmark, Plus } from 'lucide-react'
import { api, type Account, type AccountsOverview } from '../api/client'
import { useBudget } from '../data/BudgetContext'
import { card, catHue, eur, fmtDate } from '../lib/ui'

export default function Accounts() {
  const { reloadKey } = useBudget()
  const [data, setData] = useState<AccountsOverview | null>(null)
  const [loading, setLoading] = useState(true)
  const [error, setError] = useState<string | null>(null)

  useEffect(() => {
    let active = true
    setLoading(true)
    api
      .getAccounts()
      .then((d) => active && setData(d))
      .catch((e) => active && setError(e instanceof Error ? e.message : String(e)))
      .finally(() => active && setLoading(false))
    return () => {
      active = false
    }
  }, [reloadKey])

  const accounts = data?.accounts ?? []

  return (
    <div className="space-y-4">
      {error && (
        <div className="rounded-2xl border border-rose-500/30 bg-rose-500/10 p-4 text-sm text-rose-200">
          Erreur : {error}
        </div>
      )}

      <section className={`${card} fade-in relative overflow-hidden p-6 sm:p-7`}>
        <div className="pointer-events-none absolute -right-12 -top-16 h-52 w-52 rounded-full bg-violet-600/25 blur-3xl" />
        <div className="relative">
          <div className="text-sm font-medium text-white/45">Patrimoine total</div>
          <div className="mt-2 text-4xl font-extrabold tracking-tight tabular sm:text-5xl">
            {loading ? '—' : eur.format(data?.total_balance ?? 0)}
          </div>
          <div className="mt-3 text-xs text-white/40">
            {loading
              ? ''
              : `${accounts.length} compte${accounts.length > 1 ? 's' : ''} agrégé${
                  accounts.length > 1 ? 's' : ''
                }`}
          </div>
        </div>
      </section>

      <section className={`${card} overflow-hidden`}>
        <div className="px-5 py-4">
          <h2 className="text-sm font-semibold text-white/80">Mes comptes</h2>
        </div>
        {loading ? (
          <div className="px-5 pb-5 text-sm text-white/40">Chargement…</div>
        ) : accounts.length === 0 ? (
          <div className="px-5 pb-8 pt-2 text-center text-sm text-white/40">Aucun compte pour l'instant.</div>
        ) : (
          <ul className="divide-y divide-white/[0.05]">
            {accounts.map((a) => (
              <AccountRow key={a.account || a.name} a={a} />
            ))}
          </ul>
        )}
      </section>

      <Link
        to="/import"
        className="flex items-center justify-center gap-2 rounded-2xl border border-dashed border-white/15 bg-white/[0.02] px-4 py-4 text-sm font-medium text-white/70 transition hover:border-violet-500/40 hover:text-white"
      >
        <Plus size={16} strokeWidth={2.5} />
        Importer un relevé
      </Link>
    </div>
  )
}

function AccountRow({ a }: { a: Account }) {
  const hue = catHue(a.bank || a.name)
  const subtitle =
    a.name !== 'Compte principal' ? `Compte ••${a.name.slice(-4)}` : a.name
  return (
    <li className="flex items-center gap-3 px-5 py-4">
      <div
        className="grid h-11 w-11 shrink-0 place-items-center rounded-xl"
        style={{ backgroundColor: `hsl(${hue} 60% 55% / 0.16)`, color: `hsl(${hue} 70% 70%)` }}
      >
        <Landmark size={20} />
      </div>
      <div className="min-w-0 flex-1">
        <div className="truncate text-sm font-semibold text-white/90">{a.bank}</div>
        <div className="truncate text-xs text-white/40">
          {subtitle} · {a.transaction_count} opérations
          {a.last_date ? ` · ${fmtDate(a.last_date)}` : ''}
        </div>
      </div>
      <div className="shrink-0 text-base font-bold tabular text-white/90">{eur.format(a.balance)}</div>
    </li>
  )
}
