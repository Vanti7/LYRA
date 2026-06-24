import { Suspense, lazy } from 'react'
import { useBudget } from '../data/BudgetContext'
import PeriodSelector from '../components/PeriodSelector'
import { card } from '../lib/ui'

// Recharts est lourd : chargé à la demande (chunk séparé).
const Analytics = lazy(() => import('../components/Charts'))

export default function Analyse() {
  const { period, setPeriod } = useBudget()
  return (
    <div className="space-y-4">
      <PeriodSelector period={period} onChange={setPeriod} />
      <Suspense fallback={<div className={`${card} h-64 animate-pulse`} />}>
        <Analytics />
      </Suspense>
    </div>
  )
}
