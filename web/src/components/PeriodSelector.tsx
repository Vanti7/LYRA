import { ChevronLeft, ChevronRight } from 'lucide-react'
import { type Granularity, type Period, periodLabel, shiftPeriod } from '../lib/period'
import { card } from '../lib/ui'

const GRANS: { key: Granularity; label: string }[] = [
  { key: 'day', label: 'Jour' },
  { key: 'month', label: 'Mois' },
  { key: 'year', label: 'Année' },
  { key: 'all', label: 'Tout' },
]

export default function PeriodSelector({
  period,
  onChange,
}: {
  period: Period
  onChange: (p: Period) => void
}) {
  const navigable = period.granularity !== 'all'
  return (
    <div className={`${card} flex flex-wrap items-center justify-between gap-2 p-2`}>
      <div className="flex items-center gap-1 rounded-xl bg-white/[0.04] p-1">
        {GRANS.map((g) => (
          <button
            key={g.key}
            type="button"
            onClick={() => onChange({ ...period, granularity: g.key })}
            className={`rounded-lg px-2.5 py-1.5 text-xs font-semibold transition ${
              period.granularity === g.key ? 'bg-violet-500/20 text-violet-200' : 'text-white/50 hover:text-white/80'
            }`}
          >
            {g.label}
          </button>
        ))}
      </div>

      {navigable && (
        <div className="flex items-center gap-1">
          <button
            type="button"
            aria-label="Période précédente"
            onClick={() => onChange(shiftPeriod(period, -1))}
            className="grid h-8 w-8 place-items-center rounded-lg text-white/50 transition hover:bg-white/[0.06] hover:text-white"
          >
            <ChevronLeft size={18} />
          </button>
          <span className="min-w-[7.5rem] text-center text-xs font-medium capitalize text-white/80">
            {periodLabel(period)}
          </span>
          <button
            type="button"
            aria-label="Période suivante"
            onClick={() => onChange(shiftPeriod(period, 1))}
            className="grid h-8 w-8 place-items-center rounded-lg text-white/50 transition hover:bg-white/[0.06] hover:text-white"
          >
            <ChevronRight size={18} />
          </button>
        </div>
      )}
    </div>
  )
}
