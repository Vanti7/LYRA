import { type ReactNode } from 'react'
import { TrendingUp, TrendingDown, PiggyBank } from 'lucide-react'
import type { Summary } from '../api/client'
import { card, eur } from '../lib/ui'

export default function StatRow({ summary, loading }: { summary: Summary | null; loading: boolean }) {
  return (
    <section className="grid grid-cols-3 gap-3">
      <StatCard
        icon={<TrendingUp size={16} strokeWidth={2.5} />}
        label="Revenus"
        value={summary?.total_income}
        loading={loading}
        accent="text-emerald-400 bg-emerald-400/10"
      />
      <StatCard
        icon={<TrendingDown size={16} strokeWidth={2.5} />}
        label="Dépenses"
        value={summary?.total_expenses}
        loading={loading}
        accent="text-rose-400 bg-rose-400/10"
      />
      <StatCard
        icon={<PiggyBank size={16} strokeWidth={2.5} />}
        label="Épargne"
        value={summary?.total_savings}
        loading={loading}
        accent="text-violet-400 bg-violet-400/10"
      />
    </section>
  )
}

function StatCard({
  icon,
  label,
  value,
  loading,
  accent,
}: {
  icon: ReactNode
  label: string
  value: number | undefined
  loading: boolean
  accent: string
}) {
  return (
    <div className={`${card} p-3.5 sm:p-4`}>
      <div className={`mb-2.5 inline-grid h-8 w-8 place-items-center rounded-lg ${accent}`}>{icon}</div>
      <div className="text-[10px] font-medium uppercase tracking-wider text-white/40">{label}</div>
      <div className="mt-0.5 truncate text-sm font-bold tabular sm:text-base">
        {loading || value === undefined ? '—' : eur.format(value)}
      </div>
    </div>
  )
}
