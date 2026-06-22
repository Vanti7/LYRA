import { BrowserRouter, Routes, Route } from 'react-router-dom'
import { BudgetProvider } from './data/BudgetContext'
import Layout from './components/Layout'
import Home from './pages/Home'
import Transactions from './pages/Transactions'
import Analyse from './pages/Analyse'

export default function App() {
  return (
    <BudgetProvider>
      <BrowserRouter>
        <Routes>
          <Route element={<Layout />}>
            <Route index element={<Home />} />
            <Route path="transactions" element={<Transactions />} />
            <Route path="analyse" element={<Analyse />} />
          </Route>
        </Routes>
      </BrowserRouter>
    </BudgetProvider>
  )
}
