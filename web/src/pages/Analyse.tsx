import { Suspense, lazy } from 'react'
import { useBudget } from '../data/BudgetContext'
import { card } from '../lib/ui'

// Recharts est lourd : chargé à la demande (chunk séparé).
const Analytics = lazy(() => import('../components/Charts'))

export default function Analyse() {
  const { reloadKey } = useBudget()
  return (
    <Suspense fallback={<div className={`${card} h-64 animate-pulse`} />}>
      <Analytics reloadKey={reloadKey} />
    </Suspense>
  )
}
