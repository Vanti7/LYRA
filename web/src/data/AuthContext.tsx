import { createContext, useContext, useEffect, useState, type ReactNode } from 'react'
import { api, setUnauthorizedHandler, type User } from '../api/client'

type Status = 'loading' | 'authed' | 'anon'

interface AuthCtx {
  user: User | null
  status: Status
  login: (email: string, password: string) => Promise<void>
  register: (email: string, password: string, displayName?: string) => Promise<void>
  logout: () => Promise<void>
}

const Ctx = createContext<AuthCtx | null>(null)

export function AuthProvider({ children }: { children: ReactNode }) {
  const [user, setUser] = useState<User | null>(null)
  const [status, setStatus] = useState<Status>('loading')

  // Toute requête répondant 401 (session expirée) repasse l'app en anonyme.
  useEffect(() => {
    setUnauthorizedHandler(() => {
      setUser(null)
      setStatus('anon')
    })
    return () => setUnauthorizedHandler(null)
  }, [])

  // Au démarrage : tente de restaurer la session via le cookie.
  useEffect(() => {
    api
      .me()
      .then((u) => {
        setUser(u)
        setStatus('authed')
      })
      .catch(() => {
        setUser(null)
        setStatus('anon')
      })
  }, [])

  async function login(email: string, password: string) {
    const u = await api.login(email, password)
    setUser(u)
    setStatus('authed')
  }

  async function register(email: string, password: string, displayName?: string) {
    const u = await api.register(email, password, displayName)
    setUser(u)
    setStatus('authed')
  }

  async function logout() {
    try {
      await api.logout()
    } finally {
      setUser(null)
      setStatus('anon')
    }
  }

  return <Ctx.Provider value={{ user, status, login, register, logout }}>{children}</Ctx.Provider>
}

export function useAuth(): AuthCtx {
  const v = useContext(Ctx)
  if (!v) throw new Error('useAuth doit être utilisé dans <AuthProvider>')
  return v
}
