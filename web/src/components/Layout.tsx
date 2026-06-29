import { useState } from 'react'
import { NavLink, Outlet } from 'react-router-dom'
import { House, Target, Wallet, ArrowLeftRight, ChartPie, Settings, LogOut } from 'lucide-react'
import { useBudget } from '../data/BudgetContext'
import { useAuth } from '../data/AuthContext'

const NAV = [
  { to: '/', label: 'Accueil', Icon: House, end: true },
  { to: '/budget', label: 'Budget', Icon: Target, end: false },
  { to: '/comptes', label: 'Comptes', Icon: Wallet, end: false },
  { to: '/transactions', label: 'Transactions', Icon: ArrowLeftRight, end: false },
  { to: '/analyse', label: 'Analyse', Icon: ChartPie, end: false },
]

export default function Layout() {
  const { error } = useBudget()
  return (
    <div className="relative z-10 min-h-screen pb-28">
      <TopBar />
      <main className="mx-auto w-full max-w-3xl px-4 py-6 sm:px-6">
        {error && (
          <div className="mb-4 rounded-2xl border border-rose-500/30 bg-rose-500/10 p-4 text-sm text-rose-200">
            Erreur API : {error}
            <div className="mt-1 text-xs text-rose-300/70">
              Le serveur tourne-t-il ? <code>uvicorn api.main:app --reload</code>
            </div>
          </div>
        )}
        <Outlet />
      </main>
      <BottomNav />
    </div>
  )
}

function TopBar() {
  return (
    <header className="sticky top-0 z-20 border-b border-white/[0.06] bg-[#0A0E1A]/70 backdrop-blur-xl">
      <div className="mx-auto flex max-w-3xl items-center justify-between px-4 py-3.5 sm:px-6">
        <div className="flex items-center gap-2.5">
          <div className="grid h-9 w-9 place-items-center rounded-xl bg-gradient-to-br from-violet-500 to-cyan-400 shadow-lg shadow-violet-500/30">
            <svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="white" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round">
              <path d="M7 4v9" />
              <path d="M17 4v9" />
              <path d="M7 4c4 1.5 6 1.5 10 0" />
              <circle cx="7" cy="16" r="3" />
              <circle cx="17" cy="16" r="3" />
            </svg>
          </div>
          <div className="leading-none">
            <div className="text-lg font-extrabold tracking-tight">LYRA</div>
            <div className="text-[10px] font-medium uppercase tracking-[0.2em] text-white/35">Budget</div>
          </div>
        </div>
        <div className="flex items-center gap-2">
          <NavLink
            to="/categories"
            aria-label="Catégories"
            className={({ isActive }) =>
              `grid h-9 w-9 place-items-center rounded-full border border-white/10 transition ${
                isActive ? 'bg-violet-500/20 text-violet-200' : 'bg-white/[0.04] text-white/60 hover:text-white'
              }`
            }
          >
            <Settings size={17} />
          </NavLink>
          <UserMenu />
        </div>
      </div>
    </header>
  )
}

function initialsOf(name: string): string {
  const parts = name.trim().split(/[\s@.]+/).filter(Boolean)
  const letters = (parts[0]?.[0] ?? '') + (parts[1]?.[0] ?? '')
  return (letters || name.slice(0, 2)).toUpperCase()
}

function UserMenu() {
  const { user, logout } = useAuth()
  const [open, setOpen] = useState(false)
  const label = user?.display_name || user?.email || '?'

  return (
    <div className="relative">
      <button
        onClick={() => setOpen((o) => !o)}
        aria-label="Compte"
        className="grid h-9 w-9 place-items-center rounded-full border border-white/10 bg-white/[0.04] text-xs font-semibold text-white/60 transition hover:text-white"
      >
        {initialsOf(label)}
      </button>
      {open && (
        <>
          {/* Voile pour fermer au clic extérieur. */}
          <div className="fixed inset-0 z-30" onClick={() => setOpen(false)} />
          <div className="absolute right-0 top-11 z-40 w-56 rounded-2xl border border-white/10 bg-[#0A0E1A]/95 p-3 shadow-xl backdrop-blur-xl">
            <div className="truncate px-1 pb-2 text-xs text-white/45">{user?.email}</div>
            <button
              onClick={() => {
                setOpen(false)
                void logout()
              }}
              className="flex w-full items-center gap-2 rounded-xl px-2.5 py-2 text-sm text-white/75 transition hover:bg-white/[0.06] hover:text-white"
            >
              <LogOut size={16} />
              Se déconnecter
            </button>
          </div>
        </>
      )}
    </div>
  )
}

function BottomNav() {
  return (
    <nav className="fixed inset-x-0 bottom-0 z-30 border-t border-white/[0.08] bg-[#0A0E1A]/90 pb-[max(env(safe-area-inset-bottom),6px)] backdrop-blur-xl">
      <div className="mx-auto flex max-w-3xl items-stretch">
        {NAV.map(({ to, label, Icon, end }) => (
          <NavLink
            key={to}
            to={to}
            end={end}
            className={({ isActive }) =>
              `flex flex-1 flex-col items-center gap-0.5 py-2.5 text-[10px] font-medium transition ${
                isActive ? 'text-violet-300' : 'text-white/45 hover:text-white/75'
              }`
            }
          >
            <Icon size={19} strokeWidth={2.2} />
            <span>{label}</span>
          </NavLink>
        ))}
      </div>
    </nav>
  )
}
