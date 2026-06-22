import { useEffect, useState, type FormEvent, type ReactNode } from 'react'
import { Plus, Pencil, Trash2, Check, X } from 'lucide-react'
import { api, type Category } from '../api/client'
import { card, catHue, field } from '../lib/ui'

export default function Categories() {
  const [cats, setCats] = useState<Category[]>([])
  const [loading, setLoading] = useState(true)
  const [error, setError] = useState<string | null>(null)

  const [name, setName] = useState('')
  const [type, setType] = useState<'depense' | 'revenu'>('depense')
  const [adding, setAdding] = useState(false)

  async function load() {
    try {
      setError(null)
      setCats(await api.getCategories())
    } catch (e) {
      setError(e instanceof Error ? e.message : String(e))
    } finally {
      setLoading(false)
    }
  }

  useEffect(() => {
    load()
  }, [])

  async function handleAdd(e: FormEvent) {
    e.preventDefault()
    if (!name.trim()) return
    setAdding(true)
    setError(null)
    try {
      await api.createCategory({ name: name.trim(), type })
      setName('')
      await load()
    } catch (err) {
      setError(err instanceof Error ? err.message : String(err))
    } finally {
      setAdding(false)
    }
  }

  const seg = (active: boolean, on: string) =>
    `rounded-lg py-2 text-sm font-semibold transition ${
      active ? `${on} text-white shadow` : 'text-white/50 hover:text-white/80'
    }`

  return (
    <div className="space-y-4">
      <form onSubmit={handleAdd} className={`${card} p-5`}>
        <h2 className="mb-4 text-sm font-semibold text-white/80">Nouvelle catégorie</h2>
        <div className="mb-4 grid grid-cols-2 gap-1 rounded-xl bg-white/[0.04] p-1">
          <button type="button" onClick={() => setType('depense')} className={seg(type === 'depense', 'bg-rose-500/90')}>
            Dépense
          </button>
          <button type="button" onClick={() => setType('revenu')} className={seg(type === 'revenu', 'bg-emerald-500/90')}>
            Revenu
          </button>
        </div>
        <div className="flex gap-2">
          <input className={field} placeholder="Nom de la catégorie" value={name} onChange={(e) => setName(e.target.value)} />
          <button
            type="submit"
            disabled={adding}
            className="inline-flex shrink-0 items-center gap-2 rounded-xl bg-gradient-to-r from-violet-500 to-violet-600 px-4 text-sm font-semibold text-white shadow-lg shadow-violet-500/25 transition hover:from-violet-400 hover:to-violet-500 disabled:opacity-50"
          >
            <Plus size={16} strokeWidth={2.5} />
            Ajouter
          </button>
        </div>
        {error && <div className="mt-3 text-sm text-rose-300">{error}</div>}
      </form>

      <CategoryGroup
        title="Dépenses"
        categories={cats.filter((c) => c.type === 'depense')}
        loading={loading}
        onChanged={load}
        onError={setError}
      />
      <CategoryGroup
        title="Revenus"
        categories={cats.filter((c) => c.type === 'revenu')}
        loading={loading}
        onChanged={load}
        onError={setError}
      />
    </div>
  )
}

function CategoryGroup({
  title,
  categories,
  loading,
  onChanged,
  onError,
}: {
  title: string
  categories: Category[]
  loading: boolean
  onChanged: () => void
  onError: (m: string) => void
}) {
  return (
    <section className={`${card} overflow-hidden`}>
      <div className="flex items-center justify-between px-5 py-4">
        <h2 className="text-sm font-semibold text-white/80">{title}</h2>
        {!loading && (
          <span className="rounded-full bg-white/[0.06] px-2 py-0.5 text-xs font-medium text-white/50">
            {categories.length}
          </span>
        )}
      </div>
      {loading ? (
        <div className="px-5 pb-5 text-sm text-white/40">Chargement…</div>
      ) : categories.length === 0 ? (
        <div className="px-5 pb-5 text-sm text-white/40">Aucune catégorie.</div>
      ) : (
        <ul className="divide-y divide-white/[0.05]">
          {categories.map((c) => (
            <CatRow key={c.id} cat={c} onChanged={onChanged} onError={onError} />
          ))}
        </ul>
      )}
    </section>
  )
}

function CatRow({
  cat,
  onChanged,
  onError,
}: {
  cat: Category
  onChanged: () => void
  onError: (m: string) => void
}) {
  const [editing, setEditing] = useState(false)
  const [name, setName] = useState(cat.name)
  const [busy, setBusy] = useState(false)
  const hue = catHue(cat.name)

  async function save() {
    if (!name.trim()) return
    setBusy(true)
    try {
      await api.updateCategory(cat.id, { name: name.trim(), type: cat.type })
      setEditing(false)
      onChanged()
    } catch (e) {
      onError(e instanceof Error ? e.message : String(e))
    } finally {
      setBusy(false)
    }
  }

  async function remove() {
    setBusy(true)
    try {
      await api.deleteCategory(cat.id)
      onChanged()
    } catch (e) {
      onError(e instanceof Error ? e.message : String(e))
    } finally {
      setBusy(false)
    }
  }

  return (
    <li className="flex items-center gap-3 px-5 py-3">
      <span className="h-2.5 w-2.5 shrink-0 rounded-full" style={{ background: `hsl(${hue} 65% 60%)` }} />
      {editing ? (
        <input
          autoFocus
          className={`${field} flex-1`}
          value={name}
          onChange={(e) => setName(e.target.value)}
          onKeyDown={(e) => {
            if (e.key === 'Enter') save()
            if (e.key === 'Escape') {
              setEditing(false)
              setName(cat.name)
            }
          }}
        />
      ) : (
        <span className="flex-1 truncate text-sm text-white/90">{cat.name}</span>
      )}
      <div className="flex shrink-0 items-center gap-1">
        {editing ? (
          <>
            <IconBtn onClick={save} disabled={busy} label="Enregistrer">
              <Check size={16} />
            </IconBtn>
            <IconBtn
              onClick={() => {
                setEditing(false)
                setName(cat.name)
              }}
              label="Annuler"
            >
              <X size={16} />
            </IconBtn>
          </>
        ) : (
          <>
            <IconBtn onClick={() => setEditing(true)} label="Modifier">
              <Pencil size={15} />
            </IconBtn>
            <IconBtn onClick={remove} disabled={busy} label="Supprimer" danger>
              <Trash2 size={15} />
            </IconBtn>
          </>
        )}
      </div>
    </li>
  )
}

function IconBtn({
  children,
  onClick,
  disabled,
  label,
  danger,
}: {
  children: ReactNode
  onClick: () => void
  disabled?: boolean
  label: string
  danger?: boolean
}) {
  return (
    <button
      type="button"
      onClick={onClick}
      disabled={disabled}
      aria-label={label}
      className={`grid h-8 w-8 place-items-center rounded-lg text-white/50 transition hover:bg-white/[0.06] disabled:opacity-40 ${
        danger ? 'hover:text-rose-300' : 'hover:text-white'
      }`}
    >
      {children}
    </button>
  )
}
