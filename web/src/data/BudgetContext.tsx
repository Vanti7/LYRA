import { createContext, useContext, useEffect, useMemo, useState, type ReactNode } from 'react'
import {
  api,
  type AccountsOverview,
  type BudgetItem,
  type NewTransaction,
  type Summary,
  type Transaction,
} from '../api/client'
import { defaultPeriod, inPeriod, type Period } from '../lib/period'

interface BudgetCtx {
  summary: Summary | null
  transactions: Transaction[]
  overview: AccountsOverview | null
  budgets: BudgetItem[]
  loading: boolean
  error: string | null
  reloadKey: number
  /** Période active (Jour/Mois/Année/Tout), partagée par les vues. */
  period: Period
  setPeriod: (p: Period) => void
  /** Transactions filtrées sur la période active. */
  periodTransactions: Transaction[]
  /** Synthèse (revenus/dépenses/solde/épargne) calculée sur la période active. */
  periodSummary: Summary
  refresh: () => Promise<void>
  notifyChanged: () => Promise<void>
  addTransaction: (tx: NewTransaction) => Promise<void>
  setBudget: (category: string, amount: number) => Promise<void>
  removeBudget: (category: string) => Promise<void>
}

const Ctx = createContext<BudgetCtx | null>(null)

function computeSummary(txs: Transaction[]): Summary {
  let income = 0
  let expenses = 0
  let savings = 0
  for (const t of txs) {
    if (t.type === 'income') income += t.amount
    else expenses += t.amount
    if (t.category === 'Epargne') savings += t.type === 'income' ? t.amount : -t.amount
  }
  return {
    total_income: income,
    total_expenses: expenses,
    balance: income - expenses,
    total_savings: savings,
  }
}

export function BudgetProvider({ children }: { children: ReactNode }) {
  const [summary, setSummary] = useState<Summary | null>(null)
  const [transactions, setTransactions] = useState<Transaction[]>([])
  const [overview, setOverview] = useState<AccountsOverview | null>(null)
  const [budgets, setBudgets] = useState<BudgetItem[]>([])
  const [loading, setLoading] = useState(true)
  const [error, setError] = useState<string | null>(null)
  const [reloadKey, setReloadKey] = useState(0)
  const [period, setPeriod] = useState<Period>(defaultPeriod())

  async function refresh() {
    try {
      setError(null)
      const [s, txs, ov, bg] = await Promise.all([
        api.getSummary(),
        api.getTransactions(),
        api.getAccounts(),
        api.getBudgets(),
      ])
      setSummary(s)
      setTransactions(txs)
      setOverview(ov)
      setBudgets(bg)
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

  async function setBudget(category: string, amount: number) {
    await api.setBudget(category, amount)
    await notifyChanged()
  }

  async function removeBudget(category: string) {
    await api.deleteBudget(category)
    await notifyChanged()
  }

  useEffect(() => {
    refresh()
  }, [])

  const periodTransactions = useMemo(
    () => transactions.filter((t) => inPeriod(t.date, period)),
    [transactions, period],
  )
  const periodSummary = useMemo(() => computeSummary(periodTransactions), [periodTransactions])

  return (
    <Ctx.Provider
      value={{
        summary,
        transactions,
        overview,
        budgets,
        loading,
        error,
        reloadKey,
        period,
        setPeriod,
        periodTransactions,
        periodSummary,
        refresh,
        notifyChanged,
        addTransaction,
        setBudget,
        removeBudget,
      }}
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
