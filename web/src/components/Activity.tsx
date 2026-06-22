import { type ReactNode } from 'react'
import { Receipt } from 'lucide-react'
import type { Transaction } from '../api/client'
import { card, catHue, eur, fmtDate } from '../lib/ui'

export default function Activity({
  title,
  transactions,
  loading,
  action,
}: {
  title: string
  transactions: Transaction[]
  loading: boolean
  action?: ReactNode
}) {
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
      <div className="text-sm text-white/50">Aucune transaction.</div>
    </div>
  )
}
