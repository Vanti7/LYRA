import { useEffect, useState } from 'react'
import { Wand2 } from 'lucide-react'
import { api, type Transaction } from '../api/client'
import { useBudget } from '../data/BudgetContext'
import AddTransactionForm from '../components/AddTransactionForm'
import Activity from '../components/Activity'
import PeriodSelector from '../components/PeriodSelector'
import { field } from '../lib/ui'

type Filter = 'all' | 'income' | 'expense'

export default function Transactions() {
  const { periodTransactions, loading, period, setPeriod, notifyChanged } = useBudget()
  const [q, setQ] = useState('')
  const [filter, setFilter] = useState<Filter>('all')
  const [account, setAccount] = useState('all')
  const [categories, setCategories] = useState<string[]>([])
  const [recat, setRecat] = useState<string | null>(null)

  useEffect(() => {
    api
      .getCategories()
      .then((cs) => setCategories(cs.map((c) => c.name).sort((a, b) => a.localeCompare(b, 'fr'))))
      .catch(() => {})
  }, [])

  // Comptes présents dans la période (id de compte -> libellé banque).
  const accountMap = new Map<string, string>()
  for (const t of periodTransactions) {
    if (t.account) accountMap.set(t.account, t.bank || t.account)
  }
  const accounts = Array.from(accountMap.entries())

  const filtered = periodTransactions.filter((t) => {
    const okType = filter === 'all' || t.type === filter
    const okAccount = account === 'all' || t.account === account
    const okText = q.trim() === '' || `${t.label} ${t.category}`.toLowerCase().includes(q.toLowerCase())
    return okType && okAccount && okText
  })

  async function setCategory(tx: Transaction, category: string, applyAll: boolean) {
    await api.setTransactionCategory(tx.id, category, applyAll)
    await notifyChanged()
  }

  async function handleRecategorize() {
    setRecat('…')
    try {
      const { updated } = await api.recategorize()
      await notifyChanged()
      setRecat(updated > 0 ? `${updated} recatégorisée${updated > 1 ? 's' : ''}` : 'Rien à recatégoriser')
    } catch {
      setRecat('Échec')
    }
  }

  const seg = (active: boolean) =>
    `rounded-lg px-3 py-1.5 text-xs font-semibold transition ${
      active ? 'bg-violet-500/20 text-violet-200' : 'text-white/50 hover:text-white/80'
    }`

  return (
    <div className="space-y-4">
      <AddTransactionForm />
      <PeriodSelector period={period} onChange={setPeriod} />

      <div className="flex flex-col gap-2">
        <input
          className={field}
          placeholder="Rechercher (libellé, catégorie)…"
          value={q}
          onChange={(e) => setQ(e.target.value)}
        />
        <div className="flex flex-wrap items-center gap-2">
          <div className="flex items-center gap-1 rounded-xl bg-white/[0.04] p-1">
            <button className={seg(filter === 'all')} onClick={() => setFilter('all')}>
              Tous
            </button>
            <button className={seg(filter === 'income')} onClick={() => setFilter('income')}>
              Revenus
            </button>
            <button className={seg(filter === 'expense')} onClick={() => setFilter('expense')}>
              Dépenses
            </button>
          </div>
          {accounts.length > 0 && (
            <select
              className={`${field} sm:w-auto`}
              value={account}
              onChange={(e) => setAccount(e.target.value)}
            >
              <option value="all">Tous les comptes</option>
              {accounts.map(([id, label]) => (
                <option key={id} value={id}>
                  {label}
                </option>
              ))}
            </select>
          )}
        </div>
      </div>

      <Activity
        title="Transactions"
        transactions={filtered}
        loading={loading}
        edit={{ categories, onSetCategory: setCategory }}
        action={
          <div className="flex items-center gap-2">
            {recat && <span className="text-xs text-white/40">{recat}</span>}
            <button
              type="button"
              onClick={handleRecategorize}
              title="Ré-applique les règles aux transactions « Non catégorisé »"
              className="flex items-center gap-1.5 rounded-lg bg-white/[0.06] px-2.5 py-1 text-xs font-medium text-white/70 transition hover:bg-white/[0.1] hover:text-white"
            >
              <Wand2 size={13} /> Recatégoriser
            </button>
          </div>
        }
      />
    </div>
  )
}
