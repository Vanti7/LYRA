// Client API typé vers le backend FastAPI.
// L'URL de base est configurable via VITE_API_URL (.env), défaut localhost:8000.

const BASE_URL = import.meta.env.VITE_API_URL ?? 'http://localhost:8000'

/** Erreur d'API portant le code HTTP, pour distinguer un 401 (session expirée). */
export class ApiError extends Error {
  constructor(public status: number, message: string) {
    super(message)
    this.name = 'ApiError'
  }
}

// Handler global appelé sur tout 401 : l'AuthContext s'y branche pour repasser
// l'app en état « déconnecté » dès qu'une session expire en cours d'usage.
let onUnauthorized: (() => void) | null = null
export function setUnauthorizedHandler(handler: (() => void) | null) {
  onUnauthorized = handler
}

function fail(status: number, detail: string): never {
  if (status === 401 && onUnauthorized) onUnauthorized()
  throw new ApiError(status, detail)
}

export interface User {
  id: number
  email: string
  display_name?: string | null
}

export interface Summary {
  total_income: number
  total_expenses: number
  balance: number
  total_savings: number
}

export interface Transaction {
  id: number
  date: string
  type: 'income' | 'expense'
  label: string
  amount: number
  category: string
  subcategory?: string | null
  account?: string | null
  bank?: string | null
}

export interface NewTransaction {
  type: 'income' | 'expense'
  label: string
  amount: number
  category: string
  date?: string
}

export interface CategoryAmount {
  category: string
  total: number
}

export interface MonthlyFlow {
  month: string // 'YYYY-MM'
  income: number
  expense: number
}

export interface Account {
  account: string
  name: string
  bank: string
  balance: number
  transaction_count: number
  last_date?: string | null
}

export interface AccountsOverview {
  total_balance: number
  accounts: Account[]
}

export interface ImportSource {
  source: string
  bank: string
  needs_validation: boolean
}

export interface ImportResult {
  file: string
  source: string
  rows_read: number
  imported: number
  skipped_duplicates: number
  skipped_invalid: number
  uncategorized: number
}

export interface BudgetItem {
  category: string
  amount: number
  rollover: boolean
  recurring: boolean
}

export interface BudgetReportRow {
  category: string
  carryover: number
  assigned: number
  spent: number
  available: number
  rollover: boolean
  recurring: boolean
  template: number | null
}

export interface BudgetReport {
  month: string // 'YYYY-MM'
  income: number
  assigned: number
  spent: number
  to_assign: number
  rest_to_live: number
  income_shift_day: number
  categories: BudgetReportRow[]
}

export interface BudgetSettings {
  income_shift_day: number
}

export interface Category {
  id: number
  name: string
  type: 'revenu' | 'depense'
}

export interface NewCategory {
  name: string
  type: 'revenu' | 'depense'
}

async function request<T>(path: string, init?: RequestInit): Promise<T> {
  const res = await fetch(`${BASE_URL}${path}`, {
    headers: { 'Content-Type': 'application/json' },
    credentials: 'include', // envoie le cookie de session httpOnly
    ...init,
  })
  if (!res.ok) {
    const detail = await res.text()
    fail(res.status, `${res.status} ${res.statusText} — ${detail}`)
  }
  return res.json() as Promise<T>
}

export const api = {
  health: () => request<{ status: string }>('/api/health'),
  getSummary: () => request<Summary>('/api/summary'),
  getTransactions: () => request<Transaction[]>('/api/transactions'),
  createTransaction: (tx: NewTransaction) =>
    request<Summary>('/api/transactions', {
      method: 'POST',
      body: JSON.stringify(tx),
    }),
  getAccounts: () => request<AccountsOverview>('/api/accounts'),
  getBudgets: () => request<BudgetItem[]>('/api/budgets'),
  setBudget: (category: string, amount: number) =>
    request<BudgetItem>(`/api/budgets/${encodeURIComponent(category)}`, {
      method: 'PUT',
      body: JSON.stringify({ amount }),
    }),
  deleteBudget: async (category: string) => {
    const res = await fetch(`${BASE_URL}/api/budgets/${encodeURIComponent(category)}`, {
      method: 'DELETE',
      credentials: 'include',
    })
    if (!res.ok) fail(res.status, `${res.status} ${res.statusText}`)
  },
  getBudgetReport: (month: string) =>
    request<BudgetReport>(`/api/budgets/report?month=${month}`),
  getBudgetSettings: () => request<BudgetSettings>('/api/budgets/settings'),
  setBudgetSettings: (income_shift_day: number) =>
    request<BudgetSettings>('/api/budgets/settings', {
      method: 'PUT',
      body: JSON.stringify({ income_shift_day }),
    }),
  setAssignment: (category: string, month: string, amount: number) =>
    request<{ category: string; amount: number }>(
      `/api/budgets/assignments/${encodeURIComponent(category)}?month=${month}`,
      { method: 'PUT', body: JSON.stringify({ amount }) },
    ),
  deleteAssignment: async (category: string, month: string) => {
    const res = await fetch(
      `${BASE_URL}/api/budgets/assignments/${encodeURIComponent(category)}?month=${month}`,
      { method: 'DELETE', credentials: 'include' },
    )
    if (!res.ok) fail(res.status, `${res.status} ${res.statusText}`)
  },
  setRollover: (category: string, enabled: boolean) =>
    request<BudgetItem>(`/api/budgets/${encodeURIComponent(category)}/rollover`, {
      method: 'PUT',
      body: JSON.stringify({ enabled }),
    }),
  setRecurring: (category: string, month: string, enabled: boolean) =>
    request<BudgetItem>(
      `/api/budgets/${encodeURIComponent(category)}/recurring?month=${month}`,
      { method: 'PUT', body: JSON.stringify({ enabled }) },
    ),
  getImportSources: () => request<ImportSource[]>('/api/imports/sources'),
  importStatement: async (
    file: File,
    source: string,
    target?: { account?: string; bank?: string },
  ): Promise<ImportResult> => {
    const form = new FormData()
    form.append('source', source)
    form.append('file', file)
    if (target?.account) form.append('account', target.account)
    if (target?.bank) form.append('bank', target.bank)
    const res = await fetch(`${BASE_URL}/api/imports`, {
      method: 'POST',
      body: form,
      credentials: 'include',
    })
    if (!res.ok) {
      const detail = await res.text()
      fail(res.status, `${res.status} — ${detail}`)
    }
    return res.json() as Promise<ImportResult>
  },
  getExpensesByCategory: () => request<CategoryAmount[]>('/api/analysis/expenses-by-category'),
  getMonthlyFlows: (months = 6) =>
    request<MonthlyFlow[]>(`/api/analysis/monthly-flows?months=${months}`),
  setTransactionCategory: (id: number, category: string, applyToAllSameLabel = false) =>
    request<{ updated: number }>(`/api/transactions/${id}/category`, {
      method: 'PATCH',
      body: JSON.stringify({ category, apply_to_all_same_label: applyToAllSameLabel }),
    }),
  recategorize: () =>
    request<{ updated: number }>('/api/transactions/recategorize', { method: 'POST' }),
  getCategories: (type?: 'revenu' | 'depense') =>
    request<Category[]>(`/api/categories${type ? `?type=${type}` : ''}`),
  createCategory: (c: NewCategory) =>
    request<Category>('/api/categories', { method: 'POST', body: JSON.stringify(c) }),
  updateCategory: (id: number, c: NewCategory) =>
    request<Category>(`/api/categories/${id}`, { method: 'PATCH', body: JSON.stringify(c) }),
  deleteCategory: async (id: number) => {
    const res = await fetch(`${BASE_URL}/api/categories/${id}`, {
      method: 'DELETE',
      credentials: 'include',
    })
    if (!res.ok) fail(res.status, `${res.status} ${res.statusText}`)
  },

  // --- Authentification ---
  register: (email: string, password: string, displayName?: string) =>
    request<User>('/api/auth/register', {
      method: 'POST',
      body: JSON.stringify({ email, password, display_name: displayName }),
    }),
  login: (email: string, password: string) =>
    request<User>('/api/auth/login', {
      method: 'POST',
      body: JSON.stringify({ email, password }),
    }),
  logout: async () => {
    const res = await fetch(`${BASE_URL}/api/auth/logout`, {
      method: 'POST',
      credentials: 'include',
    })
    if (!res.ok) fail(res.status, `${res.status} ${res.statusText}`)
  },
  me: () => request<User>('/api/auth/me'),
}
