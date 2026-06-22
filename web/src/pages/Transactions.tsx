import { useState } from 'react'
import { useBudget } from '../data/BudgetContext'
import AddTransactionForm from '../components/AddTransactionForm'
import Activity from '../components/Activity'
import { field } from '../lib/ui'

type Filter = 'all' | 'income' | 'expense'

export default function Transactions() {
  const { transactions, loading } = useBudget()
  const [q, setQ] = useState('')
  const [filter, setFilter] = useState<Filter>('all')

  const filtered = transactions.filter((t) => {
    const okType = filter === 'all' || t.type === filter
    const okText = q.trim() === '' || `${t.label} ${t.category}`.toLowerCase().includes(q.toLowerCase())
    return okType && okText
  })

  const seg = (active: boolean) =>
    `rounded-lg px-3 py-1.5 text-xs font-semibold transition ${
      active ? 'bg-violet-500/20 text-violet-200' : 'text-white/50 hover:text-white/80'
    }`

  return (
    <div className="space-y-4">
      <AddTransactionForm />

      <div className="flex flex-col gap-2 sm:flex-row sm:items-center">
        <input
          className={field}
          placeholder="Rechercher (libellé, catégorie)…"
          value={q}
          onChange={(e) => setQ(e.target.value)}
        />
        <div className="flex shrink-0 items-center gap-1 rounded-xl bg-white/[0.04] p-1">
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
      </div>

      <Activity title="Transactions" transactions={filtered} loading={loading} />
    </div>
  )
}
