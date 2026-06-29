import { BrowserRouter, Routes, Route } from 'react-router-dom'
import { AuthProvider, useAuth } from './data/AuthContext'
import { BudgetProvider } from './data/BudgetContext'
import Layout from './components/Layout'
import Login from './pages/Login'
import Home from './pages/Home'
import Transactions from './pages/Transactions'
import Analyse from './pages/Analyse'
import Categories from './pages/Categories'
import Accounts from './pages/Accounts'
import Import from './pages/Import'
import Budget from './pages/Budget'

export default function App() {
  return (
    <AuthProvider>
      <Gate />
    </AuthProvider>
  )
}

/** Aiguille selon l'état d'authentification : splash → login → app. */
function Gate() {
  const { status } = useAuth()

  if (status === 'loading') return <Splash />
  if (status === 'anon') return <Login />

  // Authentifié : le BudgetProvider (qui charge les données) ne monte
  // qu'ici, donc aucune requête protégée n'est tentée avant la connexion.
  return (
    <BudgetProvider>
      <BrowserRouter>
        <Routes>
          <Route element={<Layout />}>
            <Route index element={<Home />} />
            <Route path="budget" element={<Budget />} />
            <Route path="comptes" element={<Accounts />} />
            <Route path="import" element={<Import />} />
            <Route path="transactions" element={<Transactions />} />
            <Route path="analyse" element={<Analyse />} />
            <Route path="categories" element={<Categories />} />
          </Route>
        </Routes>
      </BrowserRouter>
    </BudgetProvider>
  )
}

function Splash() {
  return (
    <div className="relative z-10 grid min-h-screen place-items-center">
      <div className="grid h-14 w-14 animate-pulse place-items-center rounded-2xl bg-gradient-to-br from-violet-500 to-cyan-400 shadow-lg shadow-violet-500/30">
        <svg width="26" height="26" viewBox="0 0 24 24" fill="none" stroke="white" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round">
          <path d="M7 4v9" />
          <path d="M17 4v9" />
          <path d="M7 4c4 1.5 6 1.5 10 0" />
          <circle cx="7" cy="16" r="3" />
          <circle cx="17" cy="16" r="3" />
        </svg>
      </div>
    </div>
  )
}
