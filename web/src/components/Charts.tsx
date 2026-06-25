import { useMemo, useState } from 'react'
import { ChevronRight } from 'lucide-react'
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
import type { Transaction } from '../api/client'
import { useBudget } from '../data/BudgetContext'
import { card, catHue, eur, eur0, fmtDate, fmtMonth } from '../lib/ui'
import { inPeriod, shiftPeriod, type Granularity, type Period } from '../lib/period'

interface CatSlice {
  category: string
  total: number
}
interface FlowBucket {
  key: string
  label: string
  Revenus: number
  Dépenses: number
}

function expensesByCategory(txs: Transaction[]): CatSlice[] {
  const m = new Map<string, number>()
  for (const t of txs) {
    if (t.type === 'expense') m.set(t.category, (m.get(t.category) ?? 0) + t.amount)
  }
  return Array.from(m, ([category, total]) => ({ category, total })).sort((a, b) => b.total - a.total)
}

function flowsByBucket(txs: Transaction[], g: Granularity): FlowBucket[] {
  const byMonth = g === 'year' || g === 'all'
  const map = new Map<string, FlowBucket>()
  for (const t of txs) {
    const key = byMonth ? t.date.slice(0, 7) : t.date
    const label = byMonth ? fmtMonth(key) : String(Number(t.date.slice(8, 10)))
    const e = map.get(key) ?? { key, label, Revenus: 0, Dépenses: 0 }
    if (t.type === 'income') e.Revenus += t.amount
    else e.Dépenses += t.amount
    map.set(key, e)
  }
  return Array.from(map.values()).sort((a, b) => a.key.localeCompare(b.key))
}

const FLOWS_SUBTITLE: Record<Granularity, string> = {
  day: 'Mouvements du jour',
  month: 'Par jour',
  year: 'Par mois',
  all: 'Par mois',
}

export default function Analytics() {
  const { transactions, periodTransactions, period } = useBudget()
  const cats = useMemo(() => expensesByCategory(periodTransactions), [periodTransactions])
  const flows = useMemo(
    () => flowsByBucket(periodTransactions, period.granularity),
    [periodTransactions, period.granularity],
  )
  const breakdown = useMemo(() => categoryBreakdown(transactions, period), [transactions, period])

  return (
    <section className="grid grid-cols-1 gap-4">
      <ExpensesDonut data={cats} />
      <MerchantsBoard expenses={periodTransactions} />
      <CategoryBreakdown
        rows={breakdown}
        expenses={periodTransactions}
        hasPrev={period.granularity !== 'all'}
      />
      <FlowsBars data={flows} subtitle={FLOWS_SUBTITLE[period.granularity]} />
    </section>
  )
}

interface Merchant {
  merchant: string
  total: number
  count: number
  category: string // catégorie dominante
  txs: Transaction[]
}

/** Regroupe les dépenses par marchand (lieu) sur la période. */
function merchantsBoard(expenses: Transaction[]): Merchant[] {
  const m = new Map<string, Merchant & { catTotals: Map<string, number> }>()
  for (const t of expenses) {
    if (t.type !== 'expense') continue
    const merchant = cleanMerchant(t.label)
    const key = merchant.toLowerCase()
    const e =
      m.get(key) ??
      ({ merchant, total: 0, count: 0, category: t.category, txs: [], catTotals: new Map() } as Merchant & {
        catTotals: Map<string, number>
      })
    e.total += t.amount
    e.count += 1
    e.txs.push(t)
    e.catTotals.set(t.category, (e.catTotals.get(t.category) ?? 0) + t.amount)
    m.set(key, e)
  }
  const out = Array.from(m.values())
  for (const e of out) {
    e.category = Array.from(e.catTotals.entries()).sort((a, b) => b[1] - a[1])[0][0]
    e.txs.sort((a, b) => b.date.localeCompare(a.date))
  }
  return out.sort((a, b) => b.total - a.total)
}

function MerchantsBoard({ expenses }: { expenses: Transaction[] }) {
  const [open, setOpen] = useState<string | null>(null)
  const [showAll, setShowAll] = useState(false)
  const all = useMemo(() => merchantsBoard(expenses), [expenses])
  const rows = showAll ? all : all.slice(0, 12)
  const max = all.reduce((mx, r) => Math.max(mx, r.total), 0)

  return (
    <div className={`${card} p-5`}>
      <h2 className="text-sm font-semibold text-white/80">Mes marchands</h2>
      <p className="mb-4 mt-0.5 text-xs text-white/40">Où va l'argent sur la période — clic pour les passages</p>

      {all.length === 0 ? (
        <Empty />
      ) : (
        <>
          <ul className="space-y-2.5">
            {rows.map((r) => {
              const hue = catHue(r.category)
              const expanded = open === r.merchant
              return (
                <li key={r.merchant}>
                  <button
                    type="button"
                    onClick={() => setOpen(expanded ? null : r.merchant)}
                    className="flex w-full items-center gap-3 text-left"
                  >
                    <div
                      className="grid h-9 w-9 shrink-0 place-items-center rounded-xl text-xs font-bold"
                      style={{ backgroundColor: `hsl(${hue} 65% 60% / 0.16)`, color: `hsl(${hue} 70% 72%)` }}
                    >
                      {r.merchant.charAt(0).toUpperCase()}
                    </div>
                    <div className="min-w-0 flex-1">
                      <div className="truncate text-sm font-medium text-white/85">{r.merchant}</div>
                      <div className="truncate text-xs text-white/40">
                        {r.category} · {r.count} passage{r.count > 1 ? 's' : ''}
                        {r.count > 1 ? ` · moy. ${eur0.format(r.total / r.count)}` : ''}
                      </div>
                    </div>
                    <div className="shrink-0 text-sm font-semibold tabular text-white/90">{eur0.format(r.total)}</div>
                  </button>
                  <div className="mt-1 ml-12 h-1 overflow-hidden rounded-full bg-white/[0.05]">
                    <div
                      className="h-full rounded-full"
                      style={{ width: `${max ? (r.total / max) * 100 : 0}%`, background: `hsl(${hue} 60% 52%)` }}
                    />
                  </div>
                  {expanded && (
                    <ul className="mt-2 ml-12 space-y-1 border-l border-white/[0.08] pl-3">
                      {r.txs.map((t) => (
                        <li key={t.id} className="flex items-center gap-2 py-0.5 text-[13px]">
                          <span className="shrink-0 text-white/40">{fmtDate(t.date)}</span>
                          <span className="flex-1 truncate text-white/55">{t.label}</span>
                          <span className="tabular shrink-0 text-white/80">{eur0.format(t.amount)}</span>
                        </li>
                      ))}
                    </ul>
                  )}
                </li>
              )
            })}
          </ul>
          {all.length > 12 && (
            <button
              type="button"
              onClick={() => setShowAll((v) => !v)}
              className="mt-4 w-full rounded-lg bg-white/[0.04] py-2 text-xs font-medium text-white/50 transition hover:bg-white/[0.07] hover:text-white/80"
            >
              {showAll ? 'Réduire' : `Voir les ${all.length} marchands`}
            </button>
          )}
        </>
      )}
    </div>
  )
}

interface CatRow {
  category: string
  total: number
  prev: number
}

/** Dépenses par catégorie sur la période + total de la période précédente. */
function categoryBreakdown(txs: Transaction[], period: Period): CatRow[] {
  const prevPeriod = shiftPeriod(period, -1)
  const cur = new Map<string, number>()
  const prev = new Map<string, number>()
  for (const t of txs) {
    if (t.type !== 'expense') continue
    if (inPeriod(t.date, period)) cur.set(t.category, (cur.get(t.category) ?? 0) + t.amount)
    else if (inPeriod(t.date, prevPeriod)) prev.set(t.category, (prev.get(t.category) ?? 0) + t.amount)
  }
  return Array.from(cur, ([category, total]) => ({ category, total, prev: prev.get(category) ?? 0 })).sort(
    (a, b) => b.total - a.total,
  )
}

function CategoryBreakdown({
  rows,
  expenses,
  hasPrev,
}: {
  rows: CatRow[]
  expenses: Transaction[]
  hasPrev: boolean
}) {
  const [open, setOpen] = useState<string | null>(null)
  const total = rows.reduce((s, r) => s + r.total, 0)
  const max = rows.reduce((m, r) => Math.max(m, r.total), 0)

  return (
    <div className={`${card} p-5`}>
      <h2 className="text-sm font-semibold text-white/80">Détail par catégorie</h2>
      <p className="mb-4 mt-0.5 text-xs text-white/40">
        Montant, part{hasPrev ? ', évolution' : ''} — clic pour voir où
      </p>

      {rows.length === 0 ? (
        <Empty />
      ) : (
        <ul className="space-y-3">
          {rows.map((r) => {
            const hue = catHue(r.category)
            const share = total ? Math.round((r.total / total) * 100) : 0
            const delta = r.total - r.prev
            const expanded = open === r.category
            return (
              <li key={r.category}>
                <button
                  type="button"
                  onClick={() => setOpen(expanded ? null : r.category)}
                  className="flex w-full items-center gap-2 text-left text-sm"
                >
                  <ChevronRight
                    size={14}
                    className={`shrink-0 text-white/30 transition-transform ${expanded ? 'rotate-90' : ''}`}
                  />
                  <span className="h-2.5 w-2.5 shrink-0 rounded-full" style={{ background: `hsl(${hue} 65% 60%)` }} />
                  <span className="flex-1 truncate text-white/80">{r.category}</span>
                  {hasPrev && <Delta delta={delta} isNew={r.prev === 0 && r.total > 0} />}
                  <span className="tabular font-medium text-white/90">{eur0.format(r.total)}</span>
                  <span className="w-9 text-right text-xs text-white/40">{share}%</span>
                </button>
                <div className="mt-1 h-1.5 w-full overflow-hidden rounded-full bg-white/[0.06]">
                  <div
                    className="h-full rounded-full"
                    style={{ width: `${max ? (r.total / max) * 100 : 0}%`, background: `hsl(${hue} 65% 55%)` }}
                  />
                </div>
                {expanded && (
                  <MerchantDetail
                    txs={expenses.filter((t) => t.type === 'expense' && t.category === r.category)}
                    hue={hue}
                  />
                )}
              </li>
            )
          })}
        </ul>
      )}
    </div>
  )
}

/** Nettoie un libellé bancaire pour en extraire le marchand/lieu. */
function cleanMerchant(label: string): string {
  let s = label
    .replace(/^CARTE\s+\d{2}\/\d{2}\/\d{2}\s+/i, '')
    .replace(/\s+CB\*\d+\s*$/i, '')
    .replace(/^(PRLV|PAIEMENT|VIR(\s+(SEPA|INST))?|RETRAIT)\s+/i, '')
    .replace(/^(SEPA|ENVOYE PAR|RECU DE)\s+/i, '')
    .replace(/\s{2,}/g, ' ')
    .trim()
  if (s.length < 2) s = label.trim()
  return s
}

interface MerchantBucket {
  merchant: string
  total: number
  count: number
}

function MerchantDetail({ txs, hue }: { txs: Transaction[]; hue: number }) {
  const buckets = useMemo(() => {
    const m = new Map<string, MerchantBucket>()
    for (const t of txs) {
      const merchant = cleanMerchant(t.label)
      const key = merchant.toLowerCase()
      const b = m.get(key) ?? { merchant, total: 0, count: 0 }
      b.total += t.amount
      b.count += 1
      m.set(key, b)
    }
    return Array.from(m.values()).sort((a, b) => b.total - a.total)
  }, [txs])

  if (buckets.length === 0) {
    return <div className="py-2 pl-6 text-xs text-white/35">Aucune transaction.</div>
  }

  return (
    <ul className="mt-2 space-y-1 border-l border-white/[0.08] pl-4 ml-1.5">
      {buckets.map((b) => (
        <li key={b.merchant} className="flex items-center gap-2 py-0.5 text-[13px]">
          <span className="h-1.5 w-1.5 shrink-0 rounded-full" style={{ background: `hsl(${hue} 50% 50%)` }} />
          <span className="flex-1 truncate text-white/65">{b.merchant}</span>
          {b.count > 1 && (
            <span className="shrink-0 rounded-full bg-white/[0.06] px-1.5 text-[10px] text-white/40">×{b.count}</span>
          )}
          <span className="tabular shrink-0 text-white/80">{eur0.format(b.total)}</span>
        </li>
      ))}
    </ul>
  )
}

function Delta({ delta, isNew }: { delta: number; isNew: boolean }) {
  if (isNew) {
    return <span className="rounded px-1 py-0.5 text-[10px] font-medium text-amber-300/90">nouveau</span>
  }
  if (Math.abs(delta) < 1) {
    return <span className="text-[11px] text-white/30">=</span>
  }
  const up = delta > 0 // hausse de dépense = défavorable
  return (
    <span className={`tabular text-[11px] font-medium ${up ? 'text-rose-400/90' : 'text-emerald-400/90'}`}>
      {up ? '▲' : '▼'} {eur0.format(Math.abs(delta))}
    </span>
  )
}

function ExpensesDonut({ data }: { data: CatSlice[] }) {
  const total = data.reduce((s, d) => s + d.total, 0)
  const top = data.slice(0, 6)
  const rest = data.slice(6)
  const restTotal = rest.reduce((s, d) => s + d.total, 0)
  const slices = restTotal > 0 ? [...top, { category: 'Autres', total: restTotal }] : top

  return (
    <div className={`${card} p-5`}>
      <h2 className="text-sm font-semibold text-white/80">Dépenses par catégorie</h2>
      <p className="mb-4 mt-0.5 text-xs text-white/40">Sur la période sélectionnée</p>

      {slices.length === 0 ? (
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

function FlowsBars({ data, subtitle }: { data: FlowBucket[]; subtitle: string }) {
  return (
    <div className={`${card} p-5`}>
      <h2 className="text-sm font-semibold text-white/80">Flux</h2>
      <p className="mb-4 mt-0.5 text-xs text-white/40">{subtitle}</p>

      {data.length === 0 ? (
        <Empty />
      ) : (
        <div className="h-56 w-full">
          <ResponsiveContainer>
            <BarChart data={data} margin={{ top: 8, right: 4, left: -16, bottom: 0 }}>
              <CartesianGrid strokeDasharray="3 3" stroke="rgba(255,255,255,0.06)" vertical={false} />
              <XAxis dataKey="label" tick={{ fill: 'rgba(255,255,255,0.45)', fontSize: 12 }} axisLine={false} tickLine={false} />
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

function Empty() {
  return <div className="flex h-48 items-center justify-center text-sm text-white/40">Pas de données sur la période.</div>
}
