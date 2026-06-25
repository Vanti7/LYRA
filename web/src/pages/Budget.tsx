import { useCallback, useEffect, useMemo, useState } from 'react'
import { CalendarClock, ChevronLeft, ChevronRight, Infinity as InfinityIcon, Repeat, Trash2 } from 'lucide-react'
import { api, type BudgetReport, type BudgetReportRow } from '../api/client'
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
  const { reloadKey } = useBudget()
  const [month, setMonth] = useState(currentMonth())
  const [report, setReport] = useState<BudgetReport | null>(null)
  const [expenseCats, setExpenseCats] = useState<string[]>([])
  const [newCat, setNewCat] = useState('')
  const [newAmount, setNewAmount] = useState('')
  const shiftDay = report?.income_shift_day ?? 0

  const load = useCallback(() => {
    api.getBudgetReport(month).then(setReport).catch(() => {})
  }, [month])

  async function saveShiftDay(day: number) {
    await api.setBudgetSettings(day)
    load()
  }

  // Recharge sur changement de mois et quand une transaction change ailleurs.
  useEffect(() => {
    load()
  }, [load, reloadKey])

  useEffect(() => {
    api
      .getCategories('depense')
      .then((cs) => setExpenseCats(cs.map((c) => c.name)))
      .catch(() => {})
  }, [])

  const rows = report?.categories ?? []
  const carriedTotal = useMemo(() => rows.reduce((s, r) => s + r.carryover, 0), [rows])
  const budgeted = new Set(rows.map((r) => r.category))
  const addable = expenseCats.filter((c) => !budgeted.has(c)).sort()
  const toAssign = report?.to_assign ?? 0
  const restToLive = report?.rest_to_live ?? 0

  async function handleAdd() {
    const amt = parseFloat(newAmount.replace(',', '.'))
    if (!newCat || !(amt >= 0)) return
    await api.setAssignment(newCat, month, amt)
    setNewCat('')
    setNewAmount('')
    load()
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
          <Fig label="Revenus" value={report?.income ?? 0} color="text-emerald-400" />
          <Fig label="Assigné" value={report?.assigned ?? 0} />
          <Fig
            label="À assigner"
            value={toAssign}
            color={toAssign === 0 ? 'text-white/80' : toAssign > 0 ? 'text-amber-300' : 'text-rose-400'}
          />
          <Fig label="Reporté" value={carriedTotal} color={carriedTotal >= 0 ? 'text-sky-300' : 'text-rose-400'} />
          <Fig label="Dépensé" value={report?.spent ?? 0} color="text-rose-400" />
          <Fig label="Reste à vivre" value={restToLive} color={restToLive >= 0 ? 'text-emerald-400' : 'text-rose-400'} />
        </div>
      </section>

      <IncomeShiftControl day={shiftDay} onSave={saveShiftDay} />

      <section className={`${card} overflow-hidden`}>
        <div className="flex items-center justify-between gap-3 px-5 py-4">
          <h2 className="text-sm font-semibold text-white/80">Enveloppes</h2>
          <div className="flex items-center gap-3 text-[11px] text-white/35">
            <span className="flex items-center gap-1">
              <InfinityIcon size={12} className="text-emerald-300/70" /> récurrente
            </span>
            <span className="flex items-center gap-1">
              <Repeat size={12} className="text-sky-300/70" /> report
            </span>
          </div>
        </div>
        {rows.length === 0 ? (
          <div className="px-5 pb-5 text-sm text-white/40">Aucune dépense ni budget ce mois-ci.</div>
        ) : (
          <ul className="divide-y divide-white/[0.05]">
            {rows.map((row) => (
              <EnvelopeRow key={row.category} row={row} month={month} onChanged={load} />
            ))}
          </ul>
        )}
      </section>

      {addable.length > 0 && (
        <div className={`${card} p-5`}>
          <h2 className="mb-3 text-sm font-semibold text-white/80">Ajouter une enveloppe</h2>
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
              placeholder="Montant assigné (€)"
              inputMode="decimal"
              value={newAmount}
              onChange={(e) => setNewAmount(e.target.value)}
            />
            <button
              type="button"
              onClick={handleAdd}
              className="shrink-0 rounded-xl bg-gradient-to-r from-violet-500 to-violet-600 px-4 py-2.5 text-sm font-semibold text-white shadow-lg shadow-violet-500/25 transition hover:from-violet-400 hover:to-violet-500"
            >
              Assigner
            </button>
          </div>
        </div>
      )}
    </div>
  )
}

function IncomeShiftControl({ day, onSave }: { day: number; onSave: (day: number) => void }) {
  const enabled = day > 0
  return (
    <div className={`${card} flex flex-wrap items-center gap-x-3 gap-y-2 px-5 py-3`}>
      <CalendarClock size={16} className={enabled ? 'text-violet-300' : 'text-white/30'} />
      <div className="flex-1 text-xs text-white/60">
        Paie de fin de mois
        {enabled ? (
          <>
            {' '}: les revenus reçus à partir du{' '}
            <input
              type="number"
              min={1}
              max={28}
              defaultValue={day}
              key={day}
              onBlur={(e) => {
                const v = Math.max(1, Math.min(28, parseInt(e.target.value, 10) || 1))
                if (v !== day) onSave(v)
              }}
              className="mx-0.5 w-12 rounded-md border border-white/[0.08] bg-white/[0.03] px-1.5 py-0.5 text-center text-white outline-none focus:border-violet-500/60"
            />{' '}
            comptent sur le <span className="text-white/80">mois suivant</span>.
          </>
        ) : (
          <span className="text-white/40"> — désactivé (revenus rattachés au mois calendaire).</span>
        )}
      </div>
      <button
        type="button"
        onClick={() => onSave(enabled ? 0 : 25)}
        className={`shrink-0 rounded-lg px-2.5 py-1 text-xs font-medium transition ${
          enabled
            ? 'text-white/45 hover:bg-white/[0.06] hover:text-white/70'
            : 'bg-violet-500/15 text-violet-300 hover:bg-violet-500/25'
        }`}
      >
        {enabled ? 'Désactiver' : 'Activer'}
      </button>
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

function EnvelopeRow({ row, month, onChanged }: { row: BudgetReportRow; month: string; onChanged: () => void }) {
  const [val, setVal] = useState(row.assigned > 0 ? String(row.assigned) : '')
  useEffect(() => {
    setVal(row.assigned > 0 ? String(row.assigned) : '')
  }, [row.assigned])

  const hue = catHue(row.category)
  const basis = row.carryover + row.assigned // ce qui est disponible avant dépense
  const pct = basis > 0 ? (row.spent / basis) * 100 : row.spent > 0 ? 100 : 0
  const barColor = pct > 100 ? 'bg-rose-500' : pct >= 80 ? 'bg-amber-400' : 'bg-emerald-500'
  const isEnvelope = row.template != null || row.assigned > 0 || row.rollover || row.recurring

  async function commit() {
    const trimmed = val.trim()
    if (trimmed === '') {
      if (row.assigned > 0) {
        await api.deleteAssignment(row.category, month)
        onChanged()
      }
      return
    }
    const a = parseFloat(trimmed.replace(',', '.'))
    if (a >= 0 && a !== row.assigned) {
      await api.setAssignment(row.category, month, a)
      onChanged()
    }
  }

  async function toggleRollover() {
    await api.setRollover(row.category, !row.rollover)
    onChanged()
  }

  async function toggleRecurring() {
    await api.setRecurring(row.category, month, !row.recurring)
    onChanged()
  }

  async function remove() {
    await api.deleteBudget(row.category)
    onChanged()
  }

  return (
    <li className="px-5 py-3">
      <div className="flex items-center gap-3">
        <span className="h-2.5 w-2.5 shrink-0 rounded-full" style={{ background: `hsl(${hue} 65% 60%)` }} />
        <span className="flex-1 truncate text-sm text-white/90">{row.category}</span>

        <button
          type="button"
          onClick={toggleRecurring}
          aria-pressed={row.recurring}
          title={row.recurring ? 'Récurrente (le modèle s’assigne chaque mois)' : 'Assignation manuelle'}
          className={`grid h-7 w-7 shrink-0 place-items-center rounded-lg transition ${
            row.recurring ? 'bg-emerald-500/15 text-emerald-300' : 'text-white/30 hover:bg-white/[0.06] hover:text-white/60'
          }`}
        >
          <InfinityIcon size={14} />
        </button>

        <button
          type="button"
          onClick={toggleRollover}
          aria-pressed={row.rollover}
          title={row.rollover ? 'Report activé (le solde roule)' : 'Report désactivé'}
          className={`grid h-7 w-7 shrink-0 place-items-center rounded-lg transition ${
            row.rollover ? 'bg-sky-500/15 text-sky-300' : 'text-white/30 hover:bg-white/[0.06] hover:text-white/60'
          }`}
        >
          <Repeat size={14} />
        </button>

        <input
          className="w-20 shrink-0 rounded-lg border border-white/[0.08] bg-white/[0.03] px-2 py-1.5 text-right text-sm text-white outline-none transition placeholder:text-white/25 focus:border-violet-500/60"
          inputMode="decimal"
          placeholder={row.template != null ? String(row.template) : 'assigner'}
          value={val}
          onChange={(e) => setVal(e.target.value)}
          onBlur={commit}
          onKeyDown={(e) => {
            if (e.key === 'Enter') e.currentTarget.blur()
          }}
        />

        {isEnvelope && (
          <button
            type="button"
            onClick={remove}
            aria-label="Supprimer l'enveloppe"
            className="grid h-7 w-7 shrink-0 place-items-center rounded-lg text-white/40 transition hover:bg-white/[0.06] hover:text-rose-300"
          >
            <Trash2 size={14} />
          </button>
        )}
      </div>

      <div className="mt-2 flex items-center gap-2 text-[11px]">
        {row.carryover !== 0 && (
          <span className={`shrink-0 rounded-md px-1.5 py-0.5 ${row.carryover > 0 ? 'bg-sky-500/10 text-sky-300' : 'bg-rose-500/10 text-rose-300'}`}>
            {row.carryover > 0 ? '+' : '−'}
            {eur0.format(Math.abs(row.carryover))} reporté
          </span>
        )}
        <span className="shrink-0 tabular text-white/45">
          {eur0.format(row.spent)} dépensé{basis > 0 ? ` / ${eur0.format(basis)}` : ''}
        </span>
      </div>

      <div className="mt-1.5 h-1.5 w-full overflow-hidden rounded-full bg-white/[0.06]">
        <div className={`h-full rounded-full ${barColor}`} style={{ width: `${Math.min(pct, 100)}%` }} />
      </div>
      <div className={`mt-1 text-right text-[11px] ${row.available >= 0 ? 'text-white/40' : 'text-rose-400'}`}>
        {row.available >= 0
          ? `${eur0.format(row.available)} disponible`
          : `${eur0.format(-row.available)} de dépassement`}
      </div>
    </li>
  )
}
