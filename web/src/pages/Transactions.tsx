import { useState } from 'react'
import { useBudget } from '../data/BudgetContext'
import AddTransactionForm from '../components/AddTransactionForm'
import Activity from '../components/Activity'
import PeriodSelector from '../components/PeriodSelector'
import { field } from '../lib/ui'

type Filter = 'all' | 'income' | 'expense'

export default function Transactions() {
  const { periodTransactions, loading, period, setPeriod } = useBudget()
  const [q, setQ] = useState('')
  const [filter, setFilter] = useState<Filter>('all')
  const [account, setAccount] = useState('all')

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

      <Activity title="Transactions" transactions={filtered} loading={loading} />
    </div>
  )
}
