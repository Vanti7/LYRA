import { BrowserRouter, Routes, Route } from 'react-router-dom'
import { BudgetProvider } from './data/BudgetContext'
import Layout from './components/Layout'
import Home from './pages/Home'
import Transactions from './pages/Transactions'
import Analyse from './pages/Analyse'
import Categories from './pages/Categories'
import Accounts from './pages/Accounts'
import Import from './pages/Import'
import Budget from './pages/Budget'

export default function App() {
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
