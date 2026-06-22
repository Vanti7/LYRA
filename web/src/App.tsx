import { BrowserRouter, Routes, Route } from 'react-router-dom'
import { BudgetProvider } from './data/BudgetContext'
import Layout from './components/Layout'
import Home from './pages/Home'
import Transactions from './pages/Transactions'
import Analyse from './pages/Analyse'
import Categories from './pages/Categories'

export default function App() {
  return (
    <BudgetProvider>
      <BrowserRouter>
        <Routes>
          <Route element={<Layout />}>
            <Route index element={<Home />} />
            <Route path="transactions" element={<Transactions />} />
            <Route path="analyse" element={<Analyse />} />
            <Route path="categories" element={<Categories />} />
          </Route>
        </Routes>
      </BrowserRouter>
    </BudgetProvider>
  )
}
