import { createContext, useContext, useEffect, useState, type ReactNode } from 'react'
import { api, type NewTransaction, type Summary, type Transaction } from '../api/client'

interface BudgetCtx {
  summary: Summary | null
  transactions: Transaction[]
  loading: boolean
  error: string | null
  /** Incrémenté à chaque mutation : sert de clé de rafraîchissement (graphiques). */
  reloadKey: number
  refresh: () => Promise<void>
  /** Recharge les données ET incrémente reloadKey (à appeler après toute mutation externe, ex. import). */
  notifyChanged: () => Promise<void>
  addTransaction: (tx: NewTransaction) => Promise<void>
}

const Ctx = createContext<BudgetCtx | null>(null)

export function BudgetProvider({ children }: { children: ReactNode }) {
  const [summary, setSummary] = useState<Summary | null>(null)
  const [transactions, setTransactions] = useState<Transaction[]>([])
  const [loading, setLoading] = useState(true)
  const [error, setError] = useState<string | null>(null)
  const [reloadKey, setReloadKey] = useState(0)

  async function refresh() {
    try {
      setError(null)
      const [s, txs] = await Promise.all([api.getSummary(), api.getTransactions()])
      setSummary(s)
      setTransactions(txs)
    } catch (e) {
      setError(e instanceof Error ? e.message : String(e))
    } finally {
      setLoading(false)
    }
  }

  async function notifyChanged() {
    await refresh()
    setReloadKey((k) => k + 1)
  }

  async function addTransaction(tx: NewTransaction) {
    await api.createTransaction(tx)
    await notifyChanged()
  }

  useEffect(() => {
    refresh()
  }, [])

  return (
    <Ctx.Provider
      value={{ summary, transactions, loading, error, reloadKey, refresh, notifyChanged, addTransaction }}
    >
      {children}
    </Ctx.Provider>
  )
}

export function useBudget(): BudgetCtx {
  const v = useContext(Ctx)
  if (!v) throw new Error('useBudget doit être utilisé dans <BudgetProvider>')
  return v
}
