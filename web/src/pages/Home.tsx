import { Link } from 'react-router-dom'
import { useBudget } from '../data/BudgetContext'
import StatRow from '../components/StatRow'
import Activity from '../components/Activity'
import PeriodSelector from '../components/PeriodSelector'
import { card, eur } from '../lib/ui'

export default function Home() {
  const { overview, loading, period, setPeriod, periodSummary, periodTransactions } = useBudget()
  return (
    <div className="space-y-4">
      <PatrimoineHero total={overview?.total_balance} count={overview?.accounts.length ?? 0} loading={loading} />
      <PeriodSelector period={period} onChange={setPeriod} />
      <StatRow summary={periodSummary} loading={loading} />
      <Activity
        title="Activité"
        transactions={periodTransactions.slice(0, 6)}
        loading={loading}
        action={
          <Link to="/transactions" className="text-xs font-medium text-violet-300 transition hover:text-violet-200">
            Voir tout
          </Link>
        }
      />
    </div>
  )
}

function PatrimoineHero({
  total,
  count,
  loading,
}: {
  total: number | undefined
  count: number
  loading: boolean
}) {
  return (
    <section className={`${card} fade-in relative overflow-hidden p-6 sm:p-7`}>
      <div className="pointer-events-none absolute -right-12 -top-16 h-52 w-52 rounded-full bg-violet-600/25 blur-3xl" />
      <div className="relative">
        <div className="text-sm font-medium text-white/45">Patrimoine total</div>
        <div className="mt-2 text-4xl font-extrabold tracking-tight tabular sm:text-5xl">
          {loading || total === undefined ? '—' : eur.format(total)}
        </div>
        <div className="mt-3 text-xs text-white/40">
          {loading ? '' : `${count} compte${count > 1 ? 's' : ''}`}
        </div>
      </div>
    </section>
  )
}
