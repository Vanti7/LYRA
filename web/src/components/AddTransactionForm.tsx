import { useState, type FormEvent } from 'react'
import { Plus } from 'lucide-react'
import { useBudget } from '../data/BudgetContext'
import { card, field } from '../lib/ui'

export default function AddTransactionForm() {
  const { addTransaction } = useBudget()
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
      await addTransaction({ type, label: label.trim(), amount: value, category: category.trim(), date: date || undefined })
      setLabel('')
      setAmount('')
      setCategory('')
      setDate('')
    } catch (err) {
      setFormError(err instanceof Error ? err.message : String(err))
    } finally {
      setSubmitting(false)
    }
  }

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
