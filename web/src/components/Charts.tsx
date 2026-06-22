import { useEffect, useState } from 'react'
import {
  PieChart,
  Pie,
  Cell,
  BarChart,
  Bar,
  XAxis,
  YAxis,
  Tooltip,
  CartesianGrid,
  ResponsiveContainer,
} from 'recharts'
import { api, type CategoryAmount, type MonthlyFlow } from '../api/client'

const card = 'rounded-2xl border border-indigo-200/[0.08] bg-white/[0.04] backdrop-blur-xl'
const eur0 = new Intl.NumberFormat('fr-FR', { style: 'currency', currency: 'EUR', maximumFractionDigits: 0 })
const eur = new Intl.NumberFormat('fr-FR', { style: 'currency', currency: 'EUR' })

function catHue(name: string): number {
  let h = 0
  for (let i = 0; i < name.length; i++) h = (h * 31 + name.charCodeAt(i)) % 360
  return h
}

function fmtMonth(ym: string): string {
  const [y, m] = ym.split('-').map(Number)
  if (!y || !m) return ym
  return new Intl.DateTimeFormat('fr-FR', { month: 'short' }).format(new Date(y, m - 1, 1))
}

export default function Analytics({ reloadKey = 0 }: { reloadKey?: number }) {
  const [cats, setCats] = useState<CategoryAmount[]>([])
  const [flows, setFlows] = useState<MonthlyFlow[]>([])
  const [loading, setLoading] = useState(true)

  useEffect(() => {
    let active = true
    setLoading(true)
    Promise.all([api.getExpensesByCategory(), api.getMonthlyFlows(6)])
      .then(([c, f]) => {
        if (!active) return
        setCats(c)
        setFlows(f)
      })
      .catch(() => {})
      .finally(() => active && setLoading(false))
    return () => {
      active = false
    }
  }, [reloadKey])

  return (
    <section className="grid grid-cols-1 gap-4">
      <ExpensesDonut data={cats} loading={loading} />
      <MonthlyBars data={flows} loading={loading} />
    </section>
  )
}

function ExpensesDonut({ data, loading }: { data: CategoryAmount[]; loading: boolean }) {
  const total = data.reduce((s, d) => s + d.total, 0)
  const top = data.slice(0, 6)
  const rest = data.slice(6)
  const restTotal = rest.reduce((s, d) => s + d.total, 0)
  const slices = restTotal > 0 ? [...top, { category: 'Autres', total: restTotal }] : top

  return (
    <div className={`${card} p-5`}>
      <h2 className="text-sm font-semibold text-white/80">Dépenses par catégorie</h2>
      <p className="mb-4 mt-0.5 text-xs text-white/40">Répartition de toutes les dépenses</p>

      {loading ? (
        <ChartSkeleton />
      ) : slices.length === 0 ? (
        <Empty />
      ) : (
        <div className="flex flex-col items-center gap-5 sm:flex-row">
          <div className="relative h-48 w-48 shrink-0">
            <ResponsiveContainer>
              <PieChart>
                <Pie
                  data={slices}
                  dataKey="total"
                  nameKey="category"
                  cx="50%"
                  cy="50%"
                  innerRadius={58}
                  outerRadius={86}
                  paddingAngle={2}
                  stroke="none"
                >
                  {slices.map((s, i) => (
                    <Cell key={i} fill={`hsl(${catHue(s.category)} 65% 60%)`} />
                  ))}
                </Pie>
                <Tooltip content={<DonutTip />} />
              </PieChart>
            </ResponsiveContainer>
            <div className="pointer-events-none absolute inset-0 flex flex-col items-center justify-center">
              <span className="text-[10px] uppercase tracking-wider text-white/40">Total</span>
              <span className="text-lg font-bold tabular">{eur0.format(total)}</span>
            </div>
          </div>

          <ul className="w-full flex-1 space-y-1.5">
            {slices.map((s, i) => (
              <li key={i} className="flex items-center gap-2 text-sm">
                <span
                  className="h-2.5 w-2.5 shrink-0 rounded-full"
                  style={{ background: `hsl(${catHue(s.category)} 65% 60%)` }}
                />
                <span className="flex-1 truncate text-white/70">{s.category}</span>
                <span className="tabular font-medium text-white/90">{eur0.format(s.total)}</span>
                <span className="w-9 text-right text-xs text-white/40">
                  {total ? Math.round((s.total / total) * 100) : 0}%
                </span>
              </li>
            ))}
          </ul>
        </div>
      )}
    </div>
  )
}

function MonthlyBars({ data, loading }: { data: MonthlyFlow[]; loading: boolean }) {
  const chartData = data.map((d) => ({
    month: fmtMonth(d.month),
    Revenus: d.income,
    Dépenses: d.expense,
  }))

  return (
    <div className={`${card} p-5`}>
      <h2 className="text-sm font-semibold text-white/80">Flux mensuels</h2>
      <p className="mb-4 mt-0.5 text-xs text-white/40">Revenus et dépenses, 6 derniers mois</p>

      {loading ? (
        <ChartSkeleton />
      ) : chartData.length === 0 ? (
        <Empty />
      ) : (
        <div className="h-56 w-full">
          <ResponsiveContainer>
            <BarChart data={chartData} margin={{ top: 8, right: 4, left: -16, bottom: 0 }}>
              <CartesianGrid strokeDasharray="3 3" stroke="rgba(255,255,255,0.06)" vertical={false} />
              <XAxis dataKey="month" tick={{ fill: 'rgba(255,255,255,0.45)', fontSize: 12 }} axisLine={false} tickLine={false} />
              <YAxis
                tick={{ fill: 'rgba(255,255,255,0.35)', fontSize: 11 }}
                axisLine={false}
                tickLine={false}
                width={56}
                tickFormatter={(v) => eur0.format(v as number)}
              />
              <Tooltip cursor={{ fill: 'rgba(255,255,255,0.04)' }} content={<BarTip />} />
              <Bar dataKey="Revenus" fill="#34D399" radius={[4, 4, 0, 0]} maxBarSize={26} />
              <Bar dataKey="Dépenses" fill="#FB7185" radius={[4, 4, 0, 0]} maxBarSize={26} />
            </BarChart>
          </ResponsiveContainer>
        </div>
      )}
    </div>
  )
}

function DonutTip({ active, payload }: any) {
  if (!active || !payload?.length) return null
  const p = payload[0]
  return (
    <div className="rounded-lg border border-white/10 bg-[#0A0E1A]/95 px-3 py-2 text-xs shadow-xl backdrop-blur">
      <div className="font-medium text-white/90">{p.name}</div>
      <div className="tabular text-white/60">{eur.format(p.value)}</div>
    </div>
  )
}

function BarTip({ active, payload, label }: any) {
  if (!active || !payload?.length) return null
  return (
    <div className="rounded-lg border border-white/10 bg-[#0A0E1A]/95 px-3 py-2 text-xs shadow-xl backdrop-blur">
      <div className="mb-1 font-medium text-white/90">{label}</div>
      {payload.map((p: any) => (
        <div key={p.dataKey} className="flex items-center gap-2">
          <span className="h-2 w-2 rounded-full" style={{ background: p.color }} />
          <span className="text-white/60">{p.dataKey}</span>
          <span className="tabular ml-auto pl-3 text-white/90">{eur.format(p.value)}</span>
        </div>
      ))}
    </div>
  )
}

function ChartSkeleton() {
  return <div className="h-48 w-full animate-pulse rounded-xl bg-white/[0.04]" />
}

function Empty() {
  return <div className="flex h-48 items-center justify-center text-sm text-white/40">Pas encore de données.</div>
}
