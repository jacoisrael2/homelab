'use client'

import { useState, useEffect, useMemo } from 'react'
import { NotebookPen, Plus, Pencil, Trash2, CheckCircle2, Circle, MapPin, Tag, X } from 'lucide-react'
import { getTrips, getDestinations, getNotes, createNote, updateNote, toggleNote, deleteNote } from '@/lib/api'
import type { Trip, Destination, TravelNote, NoteCategory, NotePriority } from '@/lib/types'

const CATEGORY_META: Record<string, { label: string; emoji: string; color: string }> = {
  general:     { label: 'Geral',             emoji: '📝', color: 'border-l-slate-400'   },
  sightseeing: { label: 'Pontos Turísticos', emoji: '🏛️', color: 'border-l-sky-400'    },
  restaurant:  { label: 'Restaurantes',      emoji: '🍽️', color: 'border-l-orange-400' },
  tip:         { label: 'Dicas',             emoji: '💡', color: 'border-l-yellow-400'  },
  memory:      { label: 'Memórias',          emoji: '📸', color: 'border-l-pink-400'    },
  todo:        { label: 'A Fazer',           emoji: '✅', color: 'border-l-emerald-400' },
  transport:   { label: 'Transporte',        emoji: '🚆', color: 'border-l-violet-400'  },
  emergency:   { label: 'Emergência',        emoji: '🆘', color: 'border-l-red-400'     },
}

const PRIORITY_META: Record<string, { label: string; bg: string; text: string }> = {
  low:    { label: 'Baixa', bg: 'bg-emerald-50', text: 'text-emerald-600' },
  medium: { label: 'Média', bg: 'bg-amber-50',   text: 'text-amber-600'   },
  high:   { label: 'Alta',  bg: 'bg-rose-50',    text: 'text-rose-600'    },
}

const CATEGORIES = Object.entries(CATEGORY_META).map(([value, m]) => ({ value, label: `${m.emoji} ${m.label}` }))
const PRIORITIES = Object.entries(PRIORITY_META).map(([value, m]) => ({ value, label: m.label }))

interface NoteFormProps {
  tripId: string
  destinations: Destination[]
  initial?: TravelNote
  onSaved: (note: TravelNote) => void
  onCancel: () => void
}

function NoteFormModal({ tripId, destinations, initial, onSaved, onCancel }: NoteFormProps) {
  const [title, setTitle] = useState(initial?.title ?? '')
  const [content, setContent] = useState(initial?.content ?? '')
  const [category, setCategory] = useState<NoteCategory>(initial?.category ?? 'general')
  const [priority, setPriority] = useState<NotePriority>(initial?.priority ?? 'medium')
  const [tags, setTags] = useState(initial?.tags ?? '')
  const [destinationId, setDestinationId] = useState(initial?.destination_id ?? '')
  const [loading, setLoading] = useState(false)

  const submit = async () => {
    if (!title.trim() || !content.trim()) return
    setLoading(true)
    try {
      const payload = {
        trip_id: tripId,
        title: title.trim(),
        content: content.trim(),
        category,
        priority,
        tags: tags.trim() || undefined,
        destination_id: destinationId || undefined,
        is_done: initial?.is_done ?? false,
        order_index: initial?.order_index ?? 0,
      }
      const saved = initial
        ? await updateNote(initial.id, payload)
        : await createNote(payload)
      onSaved(saved)
    } finally {
      setLoading(false)
    }
  }

  return (
    <div className="fixed inset-0 z-50 flex items-center justify-center p-4 bg-black/50">
      <div className="bg-white dark:bg-gray-900 rounded-2xl w-full max-w-lg shadow-xl border border-gray-200 dark:border-gray-700 overflow-hidden">
        <div className="flex items-center justify-between px-5 py-4 border-b border-gray-100 dark:border-gray-800">
          <h2 className="font-semibold text-gray-900 dark:text-white">
            {initial ? 'Editar nota' : 'Nova nota'}
          </h2>
          <button onClick={onCancel} className="p-1 hover:bg-gray-100 dark:hover:bg-gray-800 rounded-lg">
            <X size={18} />
          </button>
        </div>

        <div className="p-5 space-y-4 max-h-[75vh] overflow-y-auto">
          <div>
            <label className="text-xs font-medium text-gray-500 block mb-1">Título *</label>
            <input
              className="w-full text-sm border border-gray-200 dark:border-gray-700 rounded-lg px-3 py-2 bg-white dark:bg-gray-800 text-gray-900 dark:text-white focus:outline-none focus:ring-2 focus:ring-violet-500"
              value={title}
              onChange={e => setTitle(e.target.value)}
              placeholder="Ex: Museus para visitar em Roma"
              autoFocus
            />
          </div>

          <div>
            <label className="text-xs font-medium text-gray-500 block mb-1">Nota *</label>
            <textarea
              className="w-full text-sm border border-gray-200 dark:border-gray-700 rounded-lg px-3 py-2 bg-white dark:bg-gray-800 text-gray-900 dark:text-white focus:outline-none focus:ring-2 focus:ring-violet-500 resize-none min-h-[100px]"
              value={content}
              onChange={e => setContent(e.target.value)}
              placeholder="Escreva sua nota aqui..."
            />
          </div>

          <div className="grid grid-cols-2 gap-3">
            <div>
              <label className="text-xs font-medium text-gray-500 block mb-1">Categoria</label>
              <select
                className="w-full text-sm border border-gray-200 dark:border-gray-700 rounded-lg px-3 py-2 bg-white dark:bg-gray-800 text-gray-900 dark:text-white focus:outline-none focus:ring-2 focus:ring-violet-500"
                value={category}
                onChange={e => setCategory(e.target.value as NoteCategory)}
              >
                {CATEGORIES.map(c => (
                  <option key={c.value} value={c.value}>{c.label}</option>
                ))}
              </select>
            </div>
            <div>
              <label className="text-xs font-medium text-gray-500 block mb-1">Prioridade</label>
              <select
                className="w-full text-sm border border-gray-200 dark:border-gray-700 rounded-lg px-3 py-2 bg-white dark:bg-gray-800 text-gray-900 dark:text-white focus:outline-none focus:ring-2 focus:ring-violet-500"
                value={priority}
                onChange={e => setPriority(e.target.value as NotePriority)}
              >
                {PRIORITIES.map(p => (
                  <option key={p.value} value={p.value}>{p.label}</option>
                ))}
              </select>
            </div>
          </div>

          {destinations.length > 0 && (
            <div>
              <label className="text-xs font-medium text-gray-500 block mb-1">Cidade do itinerário</label>
              <select
                className="w-full text-sm border border-gray-200 dark:border-gray-700 rounded-lg px-3 py-2 bg-white dark:bg-gray-800 text-gray-900 dark:text-white focus:outline-none focus:ring-2 focus:ring-violet-500"
                value={destinationId}
                onChange={e => setDestinationId(e.target.value)}
              >
                <option value="">Nota geral da viagem</option>
                {destinations.map(d => (
                  <option key={d.id} value={d.id}>{d.city}, {d.country}</option>
                ))}
              </select>
            </div>
          )}

          <div>
            <label className="text-xs font-medium text-gray-500 block mb-1">
              Tags <span className="font-normal text-gray-400">(separe por vírgula)</span>
            </label>
            <input
              className="w-full text-sm border border-gray-200 dark:border-gray-700 rounded-lg px-3 py-2 bg-white dark:bg-gray-800 text-gray-900 dark:text-white focus:outline-none focus:ring-2 focus:ring-violet-500"
              value={tags}
              onChange={e => setTags(e.target.value)}
              placeholder="museu, obrigatório, arte"
            />
          </div>

          <div className="flex gap-2 pt-1">
            <button
              onClick={onCancel}
              className="flex-1 py-2.5 text-sm font-medium text-gray-600 dark:text-gray-400 border border-gray-200 dark:border-gray-700 rounded-lg hover:bg-gray-50 dark:hover:bg-gray-800 min-h-[44px]"
            >
              Cancelar
            </button>
            <button
              onClick={submit}
              disabled={loading || !title.trim() || !content.trim()}
              className="flex-1 py-2.5 text-sm font-medium text-white bg-violet-500 hover:bg-violet-600 rounded-lg disabled:opacity-50 disabled:cursor-not-allowed min-h-[44px]"
            >
              {loading ? 'Salvando...' : initial ? 'Salvar alterações' : 'Criar nota'}
            </button>
          </div>
        </div>
      </div>
    </div>
  )
}

function NoteCard({
  note,
  onToggle,
  onEdit,
  onDelete,
}: {
  note: TravelNote
  onToggle: () => void
  onEdit: () => void
  onDelete: () => void
}) {
  const cat = CATEGORY_META[note.category] ?? CATEGORY_META.general
  const pri = PRIORITY_META[note.priority] ?? PRIORITY_META.medium
  const tags = note.tags ? note.tags.split(',').map(t => t.trim()).filter(Boolean) : []

  return (
    <div className={`bg-white dark:bg-gray-900 rounded-xl border border-gray-200 dark:border-gray-700 border-l-4 ${cat.color} p-4 space-y-2 ${note.is_done ? 'opacity-60' : ''}`}>
      <div className="flex items-start gap-2">
        <button onClick={onToggle} className="mt-0.5 shrink-0 text-gray-400 hover:text-violet-500 transition-colors">
          {note.is_done
            ? <CheckCircle2 size={18} className="text-emerald-500" />
            : <Circle size={18} />
          }
        </button>
        <div className="flex-1 min-w-0">
          <p className={`text-sm font-medium text-gray-900 dark:text-white ${note.is_done ? 'line-through text-gray-400' : ''}`}>
            {note.title}
          </p>
          <p className="text-xs text-gray-500 dark:text-gray-400 mt-1 line-clamp-2">{note.content}</p>
        </div>
        <div className="flex gap-1 shrink-0">
          <button onClick={onEdit} className="p-1.5 text-gray-400 hover:text-gray-600 dark:hover:text-gray-200 hover:bg-gray-100 dark:hover:bg-gray-800 rounded-lg">
            <Pencil size={13} />
          </button>
          <button onClick={onDelete} className="p-1.5 text-gray-400 hover:text-red-500 hover:bg-red-50 dark:hover:bg-red-900/20 rounded-lg">
            <Trash2 size={13} />
          </button>
        </div>
      </div>

      <div className="flex flex-wrap items-center gap-1.5 pl-6">
        <span className="text-xs">{cat.emoji} {cat.label}</span>
        <span className={`text-xs px-1.5 py-0.5 rounded-full font-medium ${pri.bg} ${pri.text}`}>
          {pri.label}
        </span>
        {note.destination_city && (
          <span className="flex items-center gap-0.5 text-xs text-gray-400">
            <MapPin size={10} /> {note.destination_city}
          </span>
        )}
        {tags.map(tag => (
          <span key={tag} className="flex items-center gap-0.5 text-xs text-gray-400">
            <Tag size={10} /> {tag}
          </span>
        ))}
      </div>
    </div>
  )
}

export default function NotesPage() {
  const [trips, setTrips] = useState<Trip[]>([])
  const [selectedTripId, setSelectedTripId] = useState('')
  const [notes, setNotes] = useState<TravelNote[]>([])
  const [destinations, setDestinations] = useState<Destination[]>([])
  const [loading, setLoading] = useState(false)
  const [showForm, setShowForm] = useState(false)
  const [editing, setEditing] = useState<TravelNote | null>(null)
  const [filterCat, setFilterCat] = useState('')
  const [filterDest, setFilterDest] = useState('')
  const [filterDone, setFilterDone] = useState<'all' | 'pending' | 'done'>('all')

  useEffect(() => {
    getTrips().then(t => {
      setTrips(t)
      if (t.length > 0) setSelectedTripId(t[0].id)
    })
  }, [])

  useEffect(() => {
    if (!selectedTripId) return
    setLoading(true)
    Promise.all([getNotes(selectedTripId), getDestinations(selectedTripId)])
      .then(([n, d]) => { setNotes(n); setDestinations(d) })
      .finally(() => setLoading(false))
  }, [selectedTripId])

  const filtered = useMemo(() => notes.filter(n => {
    if (filterCat && n.category !== filterCat) return false
    if (filterDest && n.destination_id !== filterDest) return false
    if (filterDone === 'pending' && n.is_done) return false
    if (filterDone === 'done' && !n.is_done) return false
    return true
  }), [notes, filterCat, filterDest, filterDone])

  const handleToggle = async (note: TravelNote) => {
    const updated = await toggleNote(note.id)
    setNotes(prev => prev.map(n => n.id === updated.id ? updated : n))
  }

  const handleDelete = async (id: number) => {
    if (!confirm('Remover esta nota?')) return
    await deleteNote(id)
    setNotes(prev => prev.filter(n => n.id !== id))
  }

  const handleSaved = (saved: TravelNote) => {
    setNotes(prev => {
      const idx = prev.findIndex(n => n.id === saved.id)
      return idx >= 0
        ? prev.map(n => n.id === saved.id ? saved : n)
        : [saved, ...prev]
    })
    setShowForm(false)
    setEditing(null)
  }

  const doneCount = notes.filter(n => n.is_done).length

  return (
    <div className="max-w-3xl mx-auto space-y-6">
      {/* Header */}
      <div className="flex items-center justify-between">
        <div className="flex items-center gap-3">
          <div className="w-10 h-10 bg-violet-100 dark:bg-violet-900/30 rounded-xl flex items-center justify-center">
            <NotebookPen size={20} className="text-violet-600 dark:text-violet-400" />
          </div>
          <div>
            <h1 className="text-xl font-bold text-gray-900 dark:text-white">Notas de Viagem</h1>
            <p className="text-sm text-gray-500 dark:text-gray-400">Dicas, memórias e lembretes</p>
          </div>
        </div>
        <button
          onClick={() => { setEditing(null); setShowForm(true) }}
          disabled={!selectedTripId}
          className="flex items-center gap-2 px-4 py-2 bg-violet-500 text-white rounded-lg text-sm font-medium hover:bg-violet-600 disabled:opacity-50 disabled:cursor-not-allowed min-h-[44px]"
        >
          <Plus size={16} /> Nova nota
        </button>
      </div>

      {/* Trip selector + filters */}
      <div className="bg-white dark:bg-gray-900 rounded-xl border border-gray-200 dark:border-gray-700 p-4 space-y-3">
        <div className="flex flex-col sm:flex-row gap-3">
          <div className="flex-1">
            <label className="text-xs font-medium text-gray-500 dark:text-gray-400 block mb-1">Viagem</label>
            <select
              value={selectedTripId}
              onChange={e => setSelectedTripId(e.target.value)}
              className="w-full text-sm border border-gray-200 dark:border-gray-700 rounded-lg px-3 py-2 bg-white dark:bg-gray-800 text-gray-900 dark:text-white focus:outline-none focus:ring-2 focus:ring-violet-500"
            >
              {trips.map(t => <option key={t.id} value={t.id}>{t.name}</option>)}
            </select>
          </div>

          {destinations.length > 0 && (
            <div className="flex-1">
              <label className="text-xs font-medium text-gray-500 dark:text-gray-400 block mb-1">Cidade</label>
              <select
                value={filterDest}
                onChange={e => setFilterDest(e.target.value)}
                className="w-full text-sm border border-gray-200 dark:border-gray-700 rounded-lg px-3 py-2 bg-white dark:bg-gray-800 text-gray-900 dark:text-white focus:outline-none focus:ring-2 focus:ring-violet-500"
              >
                <option value="">Todas as cidades</option>
                {destinations.map(d => (
                  <option key={d.id} value={d.id}>{d.city}, {d.country}</option>
                ))}
              </select>
            </div>
          )}
        </div>

        {/* Category tabs */}
        <div className="flex gap-1 flex-wrap">
          <button
            onClick={() => setFilterCat('')}
            className={`px-3 py-1.5 text-xs font-medium rounded-lg transition-colors ${!filterCat ? 'bg-violet-500 text-white' : 'bg-gray-100 dark:bg-gray-800 text-gray-600 dark:text-gray-400 hover:bg-gray-200 dark:hover:bg-gray-700'}`}
          >
            Todas
          </button>
          {CATEGORIES.map(c => (
            <button
              key={c.value}
              onClick={() => setFilterCat(filterCat === c.value ? '' : c.value)}
              className={`px-3 py-1.5 text-xs font-medium rounded-lg transition-colors ${filterCat === c.value ? 'bg-violet-500 text-white' : 'bg-gray-100 dark:bg-gray-800 text-gray-600 dark:text-gray-400 hover:bg-gray-200 dark:hover:bg-gray-700'}`}
            >
              {c.label}
            </button>
          ))}
        </div>

        {/* Done filter */}
        <div className="flex gap-1">
          {(['all', 'pending', 'done'] as const).map(v => (
            <button
              key={v}
              onClick={() => setFilterDone(v)}
              className={`px-3 py-1 text-xs font-medium rounded-lg transition-colors ${filterDone === v ? 'bg-violet-500 text-white' : 'bg-gray-100 dark:bg-gray-800 text-gray-600 dark:text-gray-400 hover:bg-gray-200 dark:hover:bg-gray-700'}`}
            >
              {v === 'all' ? 'Todas' : v === 'pending' ? 'Pendentes' : 'Concluídas'}
            </button>
          ))}
          {notes.length > 0 && (
            <span className="ml-auto text-xs text-gray-400 self-center">
              {doneCount}/{notes.length} concluídas
            </span>
          )}
        </div>
      </div>

      {/* Notes list */}
      {loading ? (
        <div className="space-y-3">
          {Array.from({ length: 3 }).map((_, i) => (
            <div key={i} className="bg-white dark:bg-gray-900 rounded-xl border border-gray-200 dark:border-gray-700 p-4 animate-pulse">
              <div className="h-3 bg-gray-100 dark:bg-gray-800 rounded w-2/3 mb-2" />
              <div className="h-3 bg-gray-100 dark:bg-gray-800 rounded w-full" />
            </div>
          ))}
        </div>
      ) : filtered.length > 0 ? (
        <div className="space-y-3">
          {filtered.map(note => (
            <NoteCard
              key={note.id}
              note={note}
              onToggle={() => handleToggle(note)}
              onEdit={() => { setEditing(note); setShowForm(true) }}
              onDelete={() => handleDelete(note.id)}
            />
          ))}
        </div>
      ) : (
        <div className="text-center py-16 text-gray-400 dark:text-gray-600">
          <NotebookPen size={40} className="mx-auto mb-3 opacity-30" />
          <p className="font-medium text-gray-500 dark:text-gray-400">
            {filterCat || filterDest || filterDone !== 'all' ? 'Nenhuma nota encontrada' : 'Nenhuma nota ainda'}
          </p>
          {!filterCat && !filterDest && filterDone === 'all' && (
            <p className="text-sm mt-1">Clique em &quot;Nova nota&quot; para começar</p>
          )}
        </div>
      )}

      {/* Form modal */}
      {showForm && selectedTripId && (
        <NoteFormModal
          tripId={selectedTripId}
          destinations={destinations}
          initial={editing ?? undefined}
          onSaved={handleSaved}
          onCancel={() => { setShowForm(false); setEditing(null) }}
        />
      )}
    </div>
  )
}
