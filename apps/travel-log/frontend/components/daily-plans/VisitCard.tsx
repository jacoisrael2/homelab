'use client'

import { useState } from 'react'
import { Trash2, Edit2, ChevronUp, ChevronDown, Check, X } from 'lucide-react'
import { updateVisit, deleteVisit } from '@/lib/api'
import type { PlanVisit } from '@/lib/types'
import ConfirmDeleteModal from '@/components/ui/ConfirmDeleteModal'

const CATEGORY_ICONS: Record<string, string> = {
  church: '⛪',
  museum: '🏛️',
  monument: '🗿',
  restaurant: '🍽️',
  transport: '🚆',
  other: '📍',
}

const CATEGORIES = [
  { value: 'church', label: '⛪ Church' },
  { value: 'museum', label: '🏛️ Museum' },
  { value: 'monument', label: '🗿 Monument' },
  { value: 'restaurant', label: '🍽️ Restaurant' },
  { value: 'transport', label: '🚆 Transport' },
  { value: 'other', label: '📍 Other' },
]

interface Props {
  visit: PlanVisit
  isFirst: boolean
  isLast: boolean
  onMoveUp: () => void
  onMoveDown: () => void
  onUpdated: (visit: PlanVisit) => void
  onDeleted: () => void
}

export default function VisitCard({ visit, isFirst, isLast, onMoveUp, onMoveDown, onUpdated, onDeleted }: Props) {
  const [editing, setEditing] = useState(false)
  const [deleting, setDeleting] = useState(false)
  const [confirmOpen, setConfirmOpen] = useState(false)
  const [saving, setSaving] = useState(false)
  const [form, setForm] = useState({
    name: visit.name,
    category: visit.category ?? 'other',
    address: visit.address ?? '',
    estimated_duration_minutes: visit.estimated_duration_minutes?.toString() ?? '',
    opening_time: visit.opening_time ?? '',
    closing_time: visit.closing_time ?? '',
    ticket_required: visit.ticket_required,
    ticket_price: visit.ticket_price?.toString() ?? '',
    ticket_currency: visit.ticket_currency ?? 'EUR',
    notes: visit.notes ?? '',
  })

  const set = (k: string, v: string | boolean) => setForm(f => ({ ...f, [k]: v }))

  const handleSave = async () => {
    setSaving(true)
    try {
      const updated = await updateVisit(visit.id, {
        name: form.name.trim(),
        category: form.category || undefined,
        address: form.address || undefined,
        estimated_duration_minutes: form.estimated_duration_minutes ? parseInt(form.estimated_duration_minutes) : undefined,
        opening_time: form.opening_time || undefined,
        closing_time: form.closing_time || undefined,
        ticket_required: form.ticket_required,
        ticket_price: form.ticket_price ? parseFloat(form.ticket_price) : undefined,
        ticket_currency: form.ticket_required ? (form.ticket_currency || 'EUR') : undefined,
        notes: form.notes || undefined,
      })
      onUpdated(updated)
      setEditing(false)
    } catch {
      alert('Failed to save')
    } finally {
      setSaving(false)
    }
  }

  const handleDelete = async () => {
    setDeleting(true)
    try {
      await deleteVisit(visit.id)
      setConfirmOpen(false)
      onDeleted()
    } catch {
      alert('Falha ao deletar visita')
      setDeleting(false)
    }
  }

  const icon = CATEGORY_ICONS[visit.category ?? 'other'] ?? '📍'

  if (editing) {
    return (
      <div className="border border-primary-200 dark:border-primary-800 rounded-lg p-3 space-y-2 bg-white dark:bg-gray-900">
        <div className="grid grid-cols-1 sm:grid-cols-2 gap-2">
          <input value={form.name} onChange={e => set('name', e.target.value)}
            className="sm:col-span-2 w-full px-3 py-1.5 text-sm border border-gray-200 dark:border-gray-700 rounded-lg bg-white dark:bg-gray-900 focus:outline-none focus:ring-2 focus:ring-primary-500"
            placeholder="Name *" required />

          <select value={form.category} onChange={e => set('category', e.target.value)}
            className="px-3 py-1.5 text-sm border border-gray-200 dark:border-gray-700 rounded-lg bg-white dark:bg-gray-900">
            {CATEGORIES.map(c => <option key={c.value} value={c.value}>{c.label}</option>)}
          </select>

          <input value={form.estimated_duration_minutes} onChange={e => set('estimated_duration_minutes', e.target.value)}
            type="number" min="5" placeholder="Duration (min)"
            className="px-3 py-1.5 text-sm border border-gray-200 dark:border-gray-700 rounded-lg bg-white dark:bg-gray-900" />

          <input value={form.address} onChange={e => set('address', e.target.value)}
            placeholder="Address"
            className="sm:col-span-2 px-3 py-1.5 text-sm border border-gray-200 dark:border-gray-700 rounded-lg bg-white dark:bg-gray-900" />

          <div className="flex gap-2">
            <input value={form.opening_time} onChange={e => set('opening_time', e.target.value)}
              type="time" className="flex-1 px-2 py-1.5 text-sm border border-gray-200 dark:border-gray-700 rounded-lg bg-white dark:bg-gray-900" />
            <input value={form.closing_time} onChange={e => set('closing_time', e.target.value)}
              type="time" className="flex-1 px-2 py-1.5 text-sm border border-gray-200 dark:border-gray-700 rounded-lg bg-white dark:bg-gray-900" />
          </div>

          <div className="flex items-center gap-2 text-sm">
            <label className="flex items-center gap-2 text-gray-600 dark:text-gray-400 cursor-pointer">
              <input type="checkbox" checked={form.ticket_required} onChange={e => set('ticket_required', e.target.checked)} className="rounded" />
              Ticket
            </label>
            {form.ticket_required && (
              <>
                <input value={form.ticket_price} onChange={e => set('ticket_price', e.target.value)}
                  type="number" min="0" step="0.01" placeholder="Price"
                  className="w-20 px-2 py-1 text-sm border border-gray-200 dark:border-gray-700 rounded-lg bg-white dark:bg-gray-900" />
                <input value={form.ticket_currency} onChange={e => set('ticket_currency', e.target.value)}
                  maxLength={4} placeholder="EUR"
                  className="w-14 px-2 py-1 text-sm border border-gray-200 dark:border-gray-700 rounded-lg bg-white dark:bg-gray-900" />
              </>
            )}
          </div>

          <textarea value={form.notes} onChange={e => set('notes', e.target.value)}
            placeholder="Notes" rows={2}
            className="sm:col-span-2 w-full px-3 py-1.5 text-sm border border-gray-200 dark:border-gray-700 rounded-lg bg-white dark:bg-gray-900 resize-none" />
        </div>

        <div className="flex justify-end gap-2">
          <button onClick={() => setEditing(false)} className="flex items-center gap-1 px-2 py-1 text-xs text-gray-500 hover:text-gray-700">
            <X size={12} /> Cancel
          </button>
          <button onClick={handleSave} disabled={saving || !form.name.trim()}
            className="flex items-center gap-1 px-3 py-1 text-xs font-medium bg-primary-600 text-white rounded-lg hover:bg-primary-700 disabled:opacity-50">
            <Check size={12} /> {saving ? 'Saving…' : 'Save'}
          </button>
        </div>
      </div>
    )
  }

  return (
    <div className="flex items-start gap-3 p-3 rounded-lg border border-gray-100 dark:border-gray-800 bg-white dark:bg-gray-900 hover:border-gray-200 dark:hover:border-gray-700 transition-colors">
      {/* Order badge */}
      <div className="shrink-0 w-6 h-6 rounded-full bg-primary-100 dark:bg-primary-900/30 flex items-center justify-center text-xs font-bold text-primary-700 dark:text-primary-300 mt-0.5">
        {visit.visit_order}
      </div>

      {/* Content */}
      <div className="flex-1 min-w-0">
        <div className="flex items-center gap-1.5 flex-wrap">
          <span className="text-base">{icon}</span>
          <span className="font-medium text-gray-900 dark:text-white text-sm">{visit.name}</span>
          {visit.estimated_duration_minutes && (
            <span className="text-xs text-gray-400">~{visit.estimated_duration_minutes} min</span>
          )}
          {(visit.opening_time || visit.closing_time) && (
            <span className="text-xs text-gray-400">
              {visit.opening_time ?? ''}
              {visit.opening_time && visit.closing_time ? '–' : ''}
              {visit.closing_time ?? ''}
            </span>
          )}
          {visit.ticket_required && (
            <span className="text-xs px-1.5 py-0.5 rounded bg-amber-100 dark:bg-amber-900/30 text-amber-700 dark:text-amber-300 font-medium">
              🎟️{visit.ticket_price != null ? ` ${visit.ticket_currency} ${Number(visit.ticket_price).toFixed(2)}` : ''}
            </span>
          )}
        </div>
        {visit.address && (
          <p className="text-xs text-gray-400 mt-0.5 truncate">{visit.address}</p>
        )}
        {visit.notes && (
          <p className="text-xs text-gray-500 dark:text-gray-400 mt-0.5 italic">{visit.notes}</p>
        )}
      </div>

      {/* Actions */}
      <div className="shrink-0 flex items-center gap-1">
        <div className="flex flex-col">
          <button onClick={onMoveUp} disabled={isFirst}
            className="p-0.5 text-gray-300 dark:text-gray-600 hover:text-gray-500 disabled:opacity-20 disabled:cursor-not-allowed">
            <ChevronUp size={12} />
          </button>
          <button onClick={onMoveDown} disabled={isLast}
            className="p-0.5 text-gray-300 dark:text-gray-600 hover:text-gray-500 disabled:opacity-20 disabled:cursor-not-allowed">
            <ChevronDown size={12} />
          </button>
        </div>
        <button onClick={() => setEditing(true)}
          className="p-1 text-gray-400 hover:text-primary-600 dark:hover:text-primary-400">
          <Edit2 size={12} />
        </button>
        <button onClick={() => setConfirmOpen(true)} disabled={deleting}
          className="p-1 text-gray-400 hover:text-red-500 disabled:opacity-50">
          <Trash2 size={12} />
        </button>
      </div>

      <ConfirmDeleteModal
        open={confirmOpen}
        title={`Remover "${visit.name}"?`}
        description="Esta visita será removida do plano do dia."
        confirmLabel="Sim, remover"
        loading={deleting}
        onConfirm={handleDelete}
        onCancel={() => setConfirmOpen(false)}
      />
    </div>
  )
}
