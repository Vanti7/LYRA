import { Link } from 'react-router-dom'
import { useBudget } from '../data/BudgetContext'
import Hero from '../components/Hero'
import StatRow from '../components/StatRow'
import Activity from '../components/Activity'

export default function Home() {
  const { summary, transactions, loading } = useBudget()
  return (
    <div className="space-y-4">
      <Hero summary={summary} loading={loading} />
      <StatRow summary={summary} loading={loading} />
      <Activity
        title="Activité récente"
        transactions={transactions.slice(0, 5)}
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
