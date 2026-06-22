// Gestion de la période active (Jour / Mois / Année / Tout), partagée par les vues.

export type Granularity = 'day' | 'month' | 'year' | 'all'

export interface Period {
  granularity: Granularity
  /** Date d'ancrage 'YYYY-MM-DD' ; pour mois/année seuls l'année/le mois comptent. */
  anchor: string
}

export function todayISO(): string {
  const d = new Date()
  const m = `${d.getMonth() + 1}`.padStart(2, '0')
  const day = `${d.getDate()}`.padStart(2, '0')
  return `${d.getFullYear()}-${m}-${day}`
}

export function defaultPeriod(): Period {
  return { granularity: 'month', anchor: todayISO() }
}

/** Préfixe ISO de la période ('2026', '2026-06', '2026-06-23') ou null si 'Tout'. */
export function periodPrefix(p: Period): string | null {
  if (p.granularity === 'all') return null
  if (p.granularity === 'year') return p.anchor.slice(0, 4)
  if (p.granularity === 'month') return p.anchor.slice(0, 7)
  return p.anchor
}

export function inPeriod(date: string, p: Period): boolean {
  const pre = periodPrefix(p)
  return pre === null || date.startsWith(pre)
}

export function periodLabel(p: Period): string {
  if (p.granularity === 'all') return 'Tout'
  const [y, m, d] = p.anchor.split('-').map(Number)
  if (p.granularity === 'year') return String(y)
  if (p.granularity === 'month') {
    return new Intl.DateTimeFormat('fr-FR', { month: 'long', year: 'numeric' }).format(new Date(y, m - 1, 1))
  }
  return new Intl.DateTimeFormat('fr-FR', { day: 'numeric', month: 'long', year: 'numeric' }).format(
    new Date(y, m - 1, d),
  )
}

/** Décale l'ancrage de `delta` unités (selon la granularité). */
export function shiftPeriod(p: Period, delta: number): Period {
  if (p.granularity === 'all') return p
  const [y, m, d] = p.anchor.split('-').map(Number)
  let date: Date
  if (p.granularity === 'year') date = new Date(y + delta, m - 1, 1)
  else if (p.granularity === 'month') date = new Date(y, m - 1 + delta, 1)
  else date = new Date(y, m - 1, d + delta)
  const mm = `${date.getMonth() + 1}`.padStart(2, '0')
  const dd = `${date.getDate()}`.padStart(2, '0')
  return { granularity: p.granularity, anchor: `${date.getFullYear()}-${mm}-${dd}` }
}
