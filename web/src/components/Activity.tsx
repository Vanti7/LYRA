import { useState, type ReactNode } from 'react'
import { Receipt } from 'lucide-react'
import type { Transaction } from '../api/client'
import { card, catHue, eur, fmtDate } from '../lib/ui'

export interface CategoryEdit {
  /** Catégories proposées dans le sélecteur. */
  categories: string[]
  /** Applique une catégorie à une transaction (et éventuellement à tous ses homonymes). */
  onSetCategory: (tx: Transaction, category: string, applyAll: boolean) => void | Promise<void>
}

export default function Activity({
  title,
  transactions,
  loading,
  action,
  edit,
}: {
  title: string
  transactions: Transaction[]
  loading: boolean
  action?: ReactNode
  edit?: CategoryEdit
}) {
  const [editingId, setEditingId] = useState<number | null>(null)

  return (
    <section className={`${card} overflow-hidden`}>
      <div className="flex items-center justify-between px-5 py-4">
        <h2 className="text-sm font-semibold text-white/80">{title}</h2>
        {action ??
          (!loading && (
            <span className="rounded-full bg-white/[0.06] px-2 py-0.5 text-xs font-medium text-white/50">
              {transactions.length}
            </span>
          ))}
      </div>

      {loading ? (
        <SkeletonRows />
      ) : transactions.length === 0 ? (
        <EmptyState />
      ) : (
        <ul className="divide-y divide-white/[0.05]">
          {transactions.map((tx) => (
            <Row
              key={tx.id}
              tx={tx}
              edit={edit}
              editing={editingId === tx.id}
              onEdit={() => setEditingId(tx.id)}
              onClose={() => setEditingId(null)}
            />
          ))}
        </ul>
      )}
    </section>
  )
}

function Row({
  tx,
  edit,
  editing,
  onEdit,
  onClose,
}: {
  tx: Transaction
  edit?: CategoryEdit
  editing: boolean
  onEdit: () => void
  onClose: () => void
}) {
  const hue = catHue(tx.category)
  const income = tx.type === 'income'
  return (
    <li className="px-5 py-3 transition hover:bg-white/[0.025]">
      <div className="flex items-center gap-3">
        <div
          className="grid h-10 w-10 shrink-0 place-items-center rounded-full text-sm font-bold"
          style={{ backgroundColor: `hsl(${hue} 65% 60% / 0.16)`, color: `hsl(${hue} 70% 70%)` }}
        >
          {tx.category.charAt(0).toUpperCase()}
        </div>
        <div className="min-w-0 flex-1">
          <div className="truncate text-sm font-medium text-white/90">{tx.label}</div>
          <div className="truncate text-xs text-white/40">
            {fmtDate(tx.date)} ·{' '}
            {edit ? (
              <button
                type="button"
                onClick={editing ? onClose : onEdit}
                className="underline decoration-dotted underline-offset-2 transition hover:text-white/70"
              >
                {tx.category}
              </button>
            ) : (
              tx.category
            )}
          </div>
        </div>
        <div className={`shrink-0 text-sm font-semibold tabular ${income ? 'text-emerald-400' : 'text-white/85'}`}>
          {income ? '+' : '−'}
          {eur.format(tx.amount)}
        </div>
      </div>

      {edit && editing && (
        <CategoryEditor tx={tx} edit={edit} onClose={onClose} />
      )}
    </li>
  )
}

function CategoryEditor({ tx, edit, onClose }: { tx: Transaction; edit: CategoryEdit; onClose: () => void }) {
  const [value, setValue] = useState(tx.category)
  const [applyAll, setApplyAll] = useState(false)
  const [busy, setBusy] = useState(false)

  async function apply() {
    if (!value || (value === tx.category && !applyAll)) {
      onClose()
      return
    }
    setBusy(true)
    try {
      await edit.onSetCategory(tx, value, applyAll)
      onClose()
    } finally {
      setBusy(false)
    }
  }

  return (
    <div className="mt-2.5 flex flex-wrap items-center gap-2 pl-[3.25rem]">
      <select
        autoFocus
        value={value}
        onChange={(e) => setValue(e.target.value)}
        className="rounded-lg border border-white/[0.08] bg-white/[0.03] px-2.5 py-1.5 text-sm text-white outline-none focus:border-violet-500/60 [color-scheme:dark]"
      >
        {!edit.categories.includes(value) && <option value={value}>{value}</option>}
        {edit.categories.map((c) => (
          <option key={c} value={c}>
            {c}
          </option>
        ))}
      </select>
      <label className="flex items-center gap-1.5 text-xs text-white/55">
        <input type="checkbox" checked={applyAll} onChange={(e) => setApplyAll(e.target.checked)} className="accent-violet-500" />
        tous les « {tx.label.length > 22 ? `${tx.label.slice(0, 22)}…` : tx.label} »
      </label>
      <button
        type="button"
        onClick={apply}
        disabled={busy}
        className="rounded-lg bg-violet-500/20 px-3 py-1.5 text-xs font-semibold text-violet-200 transition hover:bg-violet-500/30 disabled:opacity-50"
      >
        Appliquer
      </button>
      <button
        type="button"
        onClick={onClose}
        className="rounded-lg px-2 py-1.5 text-xs text-white/45 transition hover:text-white/70"
      >
        Annuler
      </button>
    </div>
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
      <div className="text-sm text-white/50">Aucune transaction.</div>
    </div>
  )
}
