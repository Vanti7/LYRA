import { useEffect, useState, type FormEvent } from 'react'
import { api, type Summary, type Transaction } from '../api/client'

const eur = new Intl.NumberFormat('fr-FR', { style: 'currency', currency: 'EUR' })

export default function Dashboard() {
  const [summary, setSummary] = useState<Summary | null>(null)
  const [transactions, setTransactions] = useState<Transaction[]>([])
  const [error, setError] = useState<string | null>(null)
  const [loading, setLoading] = useState(true)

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

  useEffect(() => {
    refresh()
  }, [])

  return (
    <div className="min-h-screen bg-[#1E1E1E] text-white">
      <header className="border-b border-[#333] px-4 py-4 sm:px-6">
        <h1 className="text-xl font-bold">LYRA — Budget</h1>
      </header>

      <main className="mx-auto w-full max-w-3xl px-4 py-6 sm:px-6">
        {error && (
          <div className="mb-5 rounded-lg border border-red-500/40 bg-red-500/10 p-3 text-sm text-red-300">
            Erreur API : {error}
            <div className="mt-1 text-xs text-red-400/80">
              Le serveur tourne-t-il ? <code>uvicorn api.main:app --reload</code>
            </div>
          </div>
        )}

        <SummaryCards summary={summary} loading={loading} />
        <AddTransactionForm onAdded={refresh} />
        <TransactionsList transactions={transactions} loading={loading} />
      </main>
    </div>
  )
}

function SummaryCards({ summary, loading }: { summary: Summary | null; loading: boolean }) {
  const balance = summary?.balance ?? 0
  return (
    <section className="grid grid-cols-2 gap-3 sm:grid-cols-4">
      <Card label="Revenus" value={summary?.total_income} loading={loading} color="text-[#4CAF50]" />
      <Card label="Dépenses" value={summary?.total_expenses} loading={loading} color="text-[#F44336]" />
      <Card
        label="Solde"
        value={summary?.balance}
        loading={loading}
        color={balance >= 0 ? 'text-[#4CAF50]' : 'text-[#F44336]'}
      />
      <Card label="Épargne" value={summary?.total_savings} loading={loading} color="text-[#4CAF50]" />
    </section>
  )
}

function Card({
  label,
  value,
  loading,
  color,
}: {
  label: string
  value: number | undefined
  loading: boolean
  color: string
}) {
  return (
    <div className="rounded-xl bg-[#2C2C2C] p-4">
      <div className="text-xs text-[#AAAAAA]">{label}</div>
      <div className={`mt-1 text-lg font-bold ${color}`}>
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
    const value = parseFloat(amount)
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
    'w-full rounded-lg border border-[#3C3C3C] bg-[#2C2C2C] px-3 py-2 text-sm text-white outline-none focus:border-[#4CAF50]'

  return (
    <form onSubmit={handleSubmit} className="mt-6 rounded-xl bg-[#2C2C2C] p-4">
      <h2 className="mb-3 text-sm font-bold text-[#DDDDDD]">Nouvelle transaction</h2>
      <div className="grid grid-cols-1 gap-3 sm:grid-cols-2">
        <select
          value={type}
          onChange={(e) => setType(e.target.value as 'income' | 'expense')}
          className={field}
        >
          <option value="expense">Dépense</option>
          <option value="income">Revenu</option>
        </select>
        <input
          className={field}
          placeholder="Libellé"
          value={label}
          onChange={(e) => setLabel(e.target.value)}
        />
        <input
          className={field}
          placeholder="Montant (€)"
          inputMode="decimal"
          value={amount}
          onChange={(e) => setAmount(e.target.value)}
        />
        <input
          className={field}
          placeholder="Catégorie"
          value={category}
          onChange={(e) => setCategory(e.target.value)}
        />
        <input
          className={field}
          type="date"
          value={date}
          onChange={(e) => setDate(e.target.value)}
        />
        <button
          type="submit"
          disabled={submitting}
          className="rounded-lg bg-[#4CAF50] px-4 py-2 text-sm font-bold text-white transition-colors hover:bg-[#43A047] disabled:opacity-50"
        >
          {submitting ? 'Ajout…' : 'Ajouter'}
        </button>
      </div>
      {formError && <div className="mt-3 text-sm text-red-300">{formError}</div>}
    </form>
  )
}

function TransactionsList({
  transactions,
  loading,
}: {
  transactions: Transaction[]
  loading: boolean
}) {
  if (loading) {
    return <p className="mt-6 text-sm text-[#888]">Chargement…</p>
  }
  if (transactions.length === 0) {
    return <p className="mt-6 text-sm text-[#888]">Aucune transaction pour le moment.</p>
  }
  return (
    <section className="mt-6 overflow-hidden rounded-xl bg-[#2C2C2C]">
      <ul className="divide-y divide-[#3A3A3A]">
        {transactions.map((tx) => (
          <li key={tx.id} className="flex items-center justify-between gap-3 px-4 py-3">
            <div className="min-w-0">
              <div className="truncate text-sm font-medium">{tx.label}</div>
              <div className="text-xs text-[#888]">
                {tx.date} · {tx.category}
              </div>
            </div>
            <div
              className={`shrink-0 text-sm font-bold ${
                tx.type === 'income' ? 'text-[#4CAF50]' : 'text-[#F44336]'
              }`}
            >
              {tx.type === 'income' ? '+' : '−'}
              {eur.format(tx.amount)}
            </div>
          </li>
        ))}
      </ul>
    </section>
  )
}
