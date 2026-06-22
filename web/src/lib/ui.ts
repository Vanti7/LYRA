// Helpers UI partagés (formats, couleurs, styles) — source unique pour la
// cohérence visuelle de l'app (DA « midnight blue »).

export const eur = new Intl.NumberFormat('fr-FR', { style: 'currency', currency: 'EUR' })
export const eur0 = new Intl.NumberFormat('fr-FR', {
  style: 'currency',
  currency: 'EUR',
  maximumFractionDigits: 0,
})

export const card = 'rounded-2xl border border-indigo-200/[0.08] bg-white/[0.04] backdrop-blur-xl'
export const field =
  'w-full rounded-xl border border-white/[0.08] bg-white/[0.03] px-3.5 py-2.5 text-sm text-white placeholder-white/30 outline-none transition focus:border-violet-500/60 focus:ring-2 focus:ring-violet-500/20 [color-scheme:dark]'

/** Teinte déterministe (0–359) dérivée d'un nom de catégorie. */
export function catHue(name: string): number {
  let h = 0
  for (let i = 0; i < name.length; i++) h = (h * 31 + name.charCodeAt(i)) % 360
  return h
}

/** 'YYYY-MM-DD' -> '12 juin'. */
export function fmtDate(d: string): string {
  const date = new Date(d)
  if (isNaN(date.getTime())) return d
  return new Intl.DateTimeFormat('fr-FR', { day: '2-digit', month: 'short' }).format(date)
}

/** 'YYYY-MM' -> 'juin'. */
export function fmtMonth(ym: string): string {
  const [y, m] = ym.split('-').map(Number)
  if (!y || !m) return ym
  return new Intl.DateTimeFormat('fr-FR', { month: 'short' }).format(new Date(y, m - 1, 1))
}
