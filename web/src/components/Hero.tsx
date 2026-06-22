import { ArrowUpRight, ArrowDownRight } from 'lucide-react'
import type { Summary } from '../api/client'
import { card, eur } from '../lib/ui'

export default function Hero({ summary, loading }: { summary: Summary | null; loading: boolean }) {
  const balance = summary?.balance ?? 0
  return (
    <section className={`${card} fade-in relative overflow-hidden p-6 sm:p-7`}>
      <div className="pointer-events-none absolute -right-12 -top-16 h-52 w-52 rounded-full bg-violet-600/25 blur-3xl" />
      <div className="relative">
        <div className="text-sm font-medium text-white/45">Solde disponible</div>
        <div
          className={`mt-2 text-4xl font-extrabold tracking-tight tabular sm:text-5xl ${
            balance >= 0 ? 'text-white' : 'text-rose-300'
          }`}
        >
          {loading ? '—' : eur.format(balance)}
        </div>
        <div className="mt-5 flex flex-wrap gap-x-6 gap-y-2 text-sm">
          <span className="inline-flex items-center gap-1.5 text-emerald-400">
            <ArrowUpRight size={16} strokeWidth={2.5} />
            <span className="tabular font-semibold">{loading ? '—' : eur.format(summary?.total_income ?? 0)}</span>
            <span className="text-white/35">revenus</span>
          </span>
          <span className="inline-flex items-center gap-1.5 text-rose-400">
            <ArrowDownRight size={16} strokeWidth={2.5} />
            <span className="tabular font-semibold">{loading ? '—' : eur.format(summary?.total_expenses ?? 0)}</span>
            <span className="text-white/35">dépenses</span>
          </span>
        </div>
      </div>
    </section>
  )
}
