import { useEffect, useState, type FormEvent } from 'react'
import { Link, useSearchParams } from 'react-router-dom'
import { Upload, CheckCircle2 } from 'lucide-react'
import { api, type ImportSource, type ImportResult } from '../api/client'
import { useBudget } from '../data/BudgetContext'
import { card, field } from '../lib/ui'

export default function Import() {
  const { notifyChanged, overview } = useBudget()
  const [searchParams] = useSearchParams()
  const [sources, setSources] = useState<ImportSource[]>([])
  const [source, setSource] = useState('boursorama')
  const [target, setTarget] = useState('') // '' = nouveau compte (depuis le fichier)
  const [file, setFile] = useState<File | null>(null)
  const [busy, setBusy] = useState(false)
  const [error, setError] = useState<string | null>(null)
  const [result, setResult] = useState<ImportResult | null>(null)

  const accounts = (overview?.accounts ?? []).filter((a) => a.account)

  useEffect(() => {
    api.getImportSources().then(setSources).catch(() => {})
  }, [])

  // Pré-sélection du compte cible via ?account=… (bouton « importer » d'un compte).
  useEffect(() => {
    const acc = searchParams.get('account')
    if (acc && accounts.some((a) => a.account === acc)) {
      setTarget(acc)
      const a = accounts.find((x) => x.account === acc)
      const match = sources.find((s) => a && s.bank.toLowerCase().includes(a.bank.toLowerCase()))
      if (match) setSource(match.source)
    }
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [searchParams, overview, sources])

  const selectedSource = sources.find((s) => s.source === source)
  const targetAccount = accounts.find((a) => a.account === target)

  async function handleSubmit(e: FormEvent) {
    e.preventDefault()
    setError(null)
    setResult(null)
    if (!file) {
      setError('Choisis un fichier .csv ou .xlsx.')
      return
    }
    setBusy(true)
    try {
      const res = await api.importStatement(
        file,
        source,
        targetAccount ? { account: targetAccount.account, bank: targetAccount.bank } : undefined,
      )
      setResult(res)
      await notifyChanged()
    } catch (err) {
      setError(err instanceof Error ? err.message : String(err))
    } finally {
      setBusy(false)
    }
  }

  return (
    <div className="space-y-4">
      <form onSubmit={handleSubmit} className={`${card} p-5`}>
        <h2 className="text-sm font-semibold text-white/80">Importer un relevé</h2>
        <p className="mb-4 mt-0.5 text-xs text-white/40">
          Ajoute un compte ou complète un compte existant en important un relevé (.csv ou .xlsx).
        </p>

        <label className="mb-1.5 block text-xs font-medium text-white/50">Compte cible</label>
        <select className={`${field} mb-3`} value={target} onChange={(e) => setTarget(e.target.value)}>
          <option value="">Nouveau compte (depuis le fichier)</option>
          {accounts.map((a) => (
            <option key={a.account} value={a.account}>
              {a.bank} · {a.name}
            </option>
          ))}
        </select>
        {targetAccount && (
          <div className="mb-3 rounded-lg border border-violet-500/30 bg-violet-500/10 p-2.5 text-xs text-violet-200">
            Les opérations importées seront rattachées à <b>{targetAccount.bank} · {targetAccount.name}</b>.
          </div>
        )}

        <label className="mb-1.5 block text-xs font-medium text-white/50">Banque (format du fichier)</label>
        <select className={`${field} mb-3`} value={source} onChange={(e) => setSource(e.target.value)}>
          {sources.map((s) => (
            <option key={s.source} value={s.source}>
              {s.bank}
              {s.needs_validation ? ' (format à valider)' : ''}
            </option>
          ))}
        </select>

        {selectedSource?.needs_validation && (
          <div className="mb-3 rounded-lg border border-amber-500/30 bg-amber-500/10 p-2.5 text-xs text-amber-200">
            Le format {selectedSource.bank} n'est pas encore validé sur un vrai export. Si l'import échoue,
            envoie la ligne d'en-tête de ton fichier pour ajuster le mapping.
          </div>
        )}

        <label className="mb-1.5 block text-xs font-medium text-white/50">Fichier</label>
        <input
          type="file"
          accept=".csv,.xlsx,.xls"
          onChange={(e) => setFile(e.target.files?.[0] ?? null)}
          className="mb-4 block w-full text-sm text-white/70 file:mr-3 file:rounded-lg file:border-0 file:bg-white/[0.08] file:px-3 file:py-2 file:text-sm file:font-medium file:text-white/80 hover:file:bg-white/[0.12]"
        />

        <button
          type="submit"
          disabled={busy}
          className="inline-flex w-full items-center justify-center gap-2 rounded-xl bg-gradient-to-r from-violet-500 to-violet-600 px-4 py-2.5 text-sm font-semibold text-white shadow-lg shadow-violet-500/25 transition hover:from-violet-400 hover:to-violet-500 disabled:opacity-50"
        >
          <Upload size={16} strokeWidth={2.5} />
          {busy ? 'Import en cours…' : 'Importer'}
        </button>

        {error && <div className="mt-3 text-sm text-rose-300">{error}</div>}
      </form>

      {result && (
        <div className={`${card} p-5`}>
          <div className="mb-3 flex items-center gap-2 text-emerald-400">
            <CheckCircle2 size={18} />
            <h3 className="text-sm font-semibold">Import terminé</h3>
          </div>
          <dl className="grid grid-cols-2 gap-2 sm:grid-cols-4">
            <Stat label="Lues" value={result.rows_read} />
            <Stat label="Importées" value={result.imported} accent="text-emerald-400" />
            <Stat label="Doublons" value={result.skipped_duplicates} />
            <Stat label="Non catég." value={result.uncategorized} />
          </dl>
          <Link
            to="/comptes"
            className="mt-4 inline-block text-xs font-medium text-violet-300 transition hover:text-violet-200"
          >
            Voir mes comptes →
          </Link>
        </div>
      )}
    </div>
  )
}

function Stat({ label, value, accent }: { label: string; value: number; accent?: string }) {
  return (
    <div className="rounded-xl bg-white/[0.04] p-3">
      <div className="text-[10px] uppercase tracking-wider text-white/40">{label}</div>
      <div className={`mt-0.5 text-lg font-bold tabular ${accent ?? 'text-white/90'}`}>{value}</div>
    </div>
  )
}
