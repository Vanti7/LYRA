import { useEffect, useMemo, useState } from 'react'
import { ChevronLeft, ChevronRight, Trash2 } from 'lucide-react'
import { api } from '../api/client'
import { useBudget } from '../data/BudgetContext'
import { card, catHue, eur, eur0, field } from '../lib/ui'

function currentMonth(): string {
  const d = new Date()
  return `${d.getFullYear()}-${`${d.getMonth() + 1}`.padStart(2, '0')}`
}
function monthLabel(ym: string): string {
  const [y, m] = ym.split('-').map(Number)
  return new Intl.DateTimeFormat('fr-FR', { month: 'long', year: 'numeric' }).format(new Date(y, m - 1, 1))
}
function shiftMonth(ym: string, delta: number): string {
  const [y, m] = ym.split('-').map(Number)
  const d = new Date(y, m - 1 + delta, 1)
  return `${d.getFullYear()}-${`${d.getMonth() + 1}`.padStart(2, '0')}`
}

export default function Budget() {
  const { transactions, budgets, setBudget, removeBudget } = useBudget()
  const [month, setMonth] = useState(currentMonth())
  const [expenseCats, setExpenseCats] = useState<string[]>([])
  const [newCat, setNewCat] = useState('')
  const [newAmount, setNewAmount] = useState('')

  useEffect(() => {
    api
      .getCategories('depense')
      .then((cs) => setExpenseCats(cs.map((c) => c.name)))
      .catch(() => {})
  }, [])

  const monthTx = useMemo(() => transactions.filter((t) => t.date.slice(0, 7) === month), [transactions, month])
  const income = monthTx.filter((t) => t.type === 'income').reduce((s, t) => s + t.amount, 0)
  const spentByCat = useMemo(() => {
    const m = new Map<string, number>()
    for (const t of monthTx) if (t.type === 'expense') m.set(t.category, (m.get(t.category) ?? 0) + t.amount)
    return m
  }, [monthTx])
  const spent = Array.from(spentByCat.values()).reduce((s, v) => s + v, 0)

  const budgetMap = new Map(budgets.map((b) => [b.category, b.amount]))
  const budgeted = budgets.reduce((s, b) => s + b.amount, 0)
  const aAssigner = income - budgeted
  const resteAVivre = income - spent

  const universe = Array.from(new Set([...budgetMap.keys(), ...spentByCat.keys()])).sort()
  const addable = expenseCats.filter((c) => !budgetMap.has(c)).sort()

  async function handleAdd() {
    const amt = parseFloat(newAmount.replace(',', '.'))
    if (!newCat || !(amt > 0)) return
    await setBudget(newCat, amt)
    setNewCat('')
    setNewAmount('')
  }

  return (
    <div className="space-y-4">
      <div className={`${card} flex items-center justify-between p-2`}>
        <button
          type="button"
          aria-label="Mois précédent"
          onClick={() => setMonth(shiftMonth(month, -1))}
          className="grid h-8 w-8 place-items-center rounded-lg text-white/50 transition hover:bg-white/[0.06] hover:text-white"
        >
          <ChevronLeft size={18} />
        </button>
        <span className="text-sm font-semibold capitalize text-white/85">{monthLabel(month)}</span>
        <button
          type="button"
          aria-label="Mois suivant"
          onClick={() => setMonth(shiftMonth(month, 1))}
          className="grid h-8 w-8 place-items-center rounded-lg text-white/50 transition hover:bg-white/[0.06] hover:text-white"
        >
          <ChevronRight size={18} />
        </button>
      </div>

      <section className={`${card} p-5`}>
        <div className="grid grid-cols-2 gap-x-4 gap-y-3 sm:grid-cols-3">
          <Fig label="Revenus" value={income} color="text-emerald-400" />
          <Fig label="Budgété" value={budgeted} />
          <Fig
            label="À assigner"
            value={aAssigner}
            color={aAssigner === 0 ? 'text-white/80' : aAssigner > 0 ? 'text-amber-300' : 'text-rose-400'}
          />
          <Fig label="Dépensé" value={spent} color="text-rose-400" />
          <Fig
            label="Reste à vivre"
            value={resteAVivre}
            color={resteAVivre >= 0 ? 'text-emerald-400' : 'text-rose-400'}
          />
        </div>
      </section>

      <section className={`${card} overflow-hidden`}>
        <div className="px-5 py-4">
          <h2 className="text-sm font-semibold text-white/80">Budgets par catégorie</h2>
        </div>
        {universe.length === 0 ? (
          <div className="px-5 pb-5 text-sm text-white/40">Aucune dépense ni budget ce mois-ci.</div>
        ) : (
          <ul className="divide-y divide-white/[0.05]">
            {universe.map((cat) => (
              <BudgetRow
                key={cat}
                category={cat}
                spent={spentByCat.get(cat) ?? 0}
                budget={budgetMap.get(cat)}
                onSet={(a) => setBudget(cat, a)}
                onRemove={() => removeBudget(cat)}
              />
            ))}
          </ul>
        )}
      </section>

      {addable.length > 0 && (
        <div className={`${card} p-5`}>
          <h2 className="mb-3 text-sm font-semibold text-white/80">Ajouter un budget</h2>
          <div className="flex flex-col gap-2 sm:flex-row">
            <select className={field} value={newCat} onChange={(e) => setNewCat(e.target.value)}>
              <option value="">Catégorie…</option>
              {addable.map((c) => (
                <option key={c} value={c}>
                  {c}
                </option>
              ))}
            </select>
            <input
              className={field}
              placeholder="Montant (€)"
              inputMode="decimal"
              value={newAmount}
              onChange={(e) => setNewAmount(e.target.value)}
            />
            <button
              type="button"
              onClick={handleAdd}
              className="shrink-0 rounded-xl bg-gradient-to-r from-violet-500 to-violet-600 px-4 py-2.5 text-sm font-semibold text-white shadow-lg shadow-violet-500/25 transition hover:from-violet-400 hover:to-violet-500"
            >
              Définir
            </button>
          </div>
        </div>
      )}
    </div>
  )
}

function Fig({ label, value, color }: { label: string; value: number; color?: string }) {
  return (
    <div>
      <div className="text-[10px] font-medium uppercase tracking-wider text-white/40">{label}</div>
      <div className={`mt-0.5 text-base font-bold tabular ${color ?? 'text-white/90'}`}>{eur.format(value)}</div>
    </div>
  )
}

function BudgetRow({
  category,
  spent,
  budget,
  onSet,
  onRemove,
}: {
  category: string
  spent: number
  budget: number | undefined
  onSet: (amount: number) => void
  onRemove: () => void
}) {
  const [val, setVal] = useState(budget != null ? String(budget) : '')
  useEffect(() => {
    setVal(budget != null ? String(budget) : '')
  }, [budget])

  const hue = catHue(category)
  const pct = budget && budget > 0 ? (spent / budget) * 100 : 0
  const barColor = pct > 100 ? 'bg-rose-500' : pct >= 80 ? 'bg-amber-400' : 'bg-emerald-500'
  const remaining = budget != null ? budget - spent : null

  function commit() {
    const a = parseFloat(val.replace(',', '.'))
    if (a > 0 && a !== budget) onSet(a)
  }

  return (
    <li className="px-5 py-3">
      <div className="flex items-center gap-3">
        <span className="h-2.5 w-2.5 shrink-0 rounded-full" style={{ background: `hsl(${hue} 65% 60%)` }} />
        <span className="flex-1 truncate text-sm text-white/90">{category}</span>
        <span className="shrink-0 tabular text-xs text-white/50">
          {eur0.format(spent)}
          {budget != null ? ` / ${eur0.format(budget)}` : ''}
        </span>
        <input
          className="w-20 shrink-0 rounded-lg border border-white/[0.08] bg-white/[0.03] px-2 py-1.5 text-right text-sm text-white outline-none transition placeholder:text-white/25 focus:border-violet-500/60"
          inputMode="decimal"
          placeholder="budget"
          value={val}
          onChange={(e) => setVal(e.target.value)}
          onBlur={commit}
          onKeyDown={(e) => {
            if (e.key === 'Enter') e.currentTarget.blur()
          }}
        />
        {budget != null && (
          <button
            type="button"
            onClick={onRemove}
            aria-label="Retirer le budget"
            className="grid h-7 w-7 shrink-0 place-items-center rounded-lg text-white/40 transition hover:bg-white/[0.06] hover:text-rose-300"
          >
            <Trash2 size={14} />
          </button>
        )}
      </div>
      {budget != null && (
        <>
          <div className="mt-2 h-1.5 w-full overflow-hidden rounded-full bg-white/[0.06]">
            <div className={`h-full rounded-full ${barColor}`} style={{ width: `${Math.min(pct, 100)}%` }} />
          </div>
          <div className={`mt-1 text-right text-[11px] ${remaining! >= 0 ? 'text-white/40' : 'text-rose-400'}`}>
            {remaining! >= 0
              ? `${eur0.format(remaining!)} restant`
              : `${eur0.format(-remaining!)} de dépassement`}
          </div>
        </>
      )}
    </li>
  )
}
