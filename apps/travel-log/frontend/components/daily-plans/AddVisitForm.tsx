'use client'

import { useState } from 'react'
import { addVisit } from '@/lib/api'
import type { PlanVisit } from '@/lib/types'

const CATEGORIES = [
  { value: 'church', label: '⛪ Church' },
  { value: 'museum', label: '🏛️ Museum' },
  { value: 'monument', label: '🗿 Monument' },
  { value: 'restaurant', label: '🍽️ Restaurant' },
  { value: 'transport', label: '🚆 Transport' },
  { value: 'other', label: '📍 Other' },
]

interface Props {
  planId: string
  nextOrder: number
  onAdded: (visit: PlanVisit) => void
  onCancel: () => void
}

export default function AddVisitForm({ planId, nextOrder, onAdded, onCancel }: Props) {
  const [saving, setSaving] = useState(false)
  const [form, setForm] = useState({
    name: '',
    category: 'church',
    address: '',
    estimated_duration_minutes: '',
    opening_time: '',
    closing_time: '',
    ticket_required: false,
    ticket_price: '',
    ticket_currency: 'EUR',
    notes: '',
  })

  const set = (k: string, v: string | boolean) => setForm(f => ({ ...f, [k]: v }))

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault()
    if (!form.name.trim()) return
    setSaving(true)
    try {
      const visit = await addVisit(planId, {
        name: form.name.trim(),
        category: form.category || undefined,
        address: form.address || undefined,
        visit_order: nextOrder,
        estimated_duration_minutes: form.estimated_duration_minutes ? parseInt(form.estimated_duration_minutes) : undefined,
        opening_time: form.opening_time || undefined,
        closing_time: form.closing_time || undefined,
        ticket_required: form.ticket_required,
        ticket_price: form.ticket_price ? parseFloat(form.ticket_price) : undefined,
        ticket_currency: form.ticket_required ? (form.ticket_currency || 'EUR') : undefined,
        notes: form.notes || undefined,
      })
      onAdded(visit)
    } catch {
      alert('Failed to add visit')
      setSaving(false)
    }
  }

  return (
    <form onSubmit={handleSubmit} className="border border-dashed border-gray-200 dark:border-gray-700 rounded-lg p-3 space-y-3 bg-gray-50 dark:bg-gray-800/40">
      <div className="grid grid-cols-1 sm:grid-cols-2 gap-2">
        <div className="sm:col-span-2">
          <input
            value={form.name}
            onChange={e => set('name', e.target.value)}
            placeholder="Place name *"
            required
            className="w-full px-3 py-1.5 text-sm bg-white dark:bg-gray-900 border border-gray-200 dark:border-gray-700 rounded-lg focus:outline-none focus:ring-2 focus:ring-primary-500"
          />
        </div>

        <select
          value={form.category}
          onChange={e => set('category', e.target.value)}
          className="px-3 py-1.5 text-sm bg-white dark:bg-gray-900 border border-gray-200 dark:border-gray-700 rounded-lg focus:outline-none focus:ring-2 focus:ring-primary-500"
        >
          {CATEGORIES.map(c => (
            <option key={c.value} value={c.value}>{c.label}</option>
          ))}
        </select>

        <input
          value={form.estimated_duration_minutes}
          onChange={e => set('estimated_duration_minutes', e.target.value)}
          type="number"
          min="5"
          placeholder="Duration (min)"
          className="px-3 py-1.5 text-sm bg-white dark:bg-gray-900 border border-gray-200 dark:border-gray-700 rounded-lg focus:outline-none focus:ring-2 focus:ring-primary-500"
        />

        <input
          value={form.address}
          onChange={e => set('address', e.target.value)}
          placeholder="Address (optional)"
          className="px-3 py-1.5 text-sm bg-white dark:bg-gray-900 border border-gray-200 dark:border-gray-700 rounded-lg focus:outline-none focus:ring-2 focus:ring-primary-500"
        />

        <div className="flex gap-2">
          <input
            value={form.opening_time}
            onChange={e => set('opening_time', e.target.value)}
            type="time"
            placeholder="Opens"
            className="flex-1 px-3 py-1.5 text-sm bg-white dark:bg-gray-900 border border-gray-200 dark:border-gray-700 rounded-lg focus:outline-none focus:ring-2 focus:ring-primary-500"
          />
          <input
            value={form.closing_time}
            onChange={e => set('closing_time', e.target.value)}
            type="time"
            placeholder="Closes"
            className="flex-1 px-3 py-1.5 text-sm bg-white dark:bg-gray-900 border border-gray-200 dark:border-gray-700 rounded-lg focus:outline-none focus:ring-2 focus:ring-primary-500"
          />
        </div>

        <div className="sm:col-span-2 flex items-center gap-2">
          <label className="flex items-center gap-2 text-sm text-gray-600 dark:text-gray-400 cursor-pointer">
            <input
              type="checkbox"
              checked={form.ticket_required}
              onChange={e => set('ticket_required', e.target.checked)}
              className="rounded"
            />
            Ticket required
          </label>
          {form.ticket_required && (
            <div className="flex gap-2 ml-2">
              <input
                value={form.ticket_price}
                onChange={e => set('ticket_price', e.target.value)}
                type="number"
                min="0"
                step="0.01"
                placeholder="Price"
                className="w-24 px-2 py-1 text-sm bg-white dark:bg-gray-900 border border-gray-200 dark:border-gray-700 rounded-lg"
              />
              <input
                value={form.ticket_currency}
                onChange={e => set('ticket_currency', e.target.value)}
                placeholder="EUR"
                maxLength={4}
                className="w-16 px-2 py-1 text-sm bg-white dark:bg-gray-900 border border-gray-200 dark:border-gray-700 rounded-lg"
              />
            </div>
          )}
        </div>

        <textarea
          value={form.notes}
          onChange={e => set('notes', e.target.value)}
          placeholder="Notes (optional)"
          rows={2}
          className="sm:col-span-2 w-full px-3 py-1.5 text-sm bg-white dark:bg-gray-900 border border-gray-200 dark:border-gray-700 rounded-lg focus:outline-none focus:ring-2 focus:ring-primary-500 resize-none"
        />
      </div>

      <div className="flex gap-2 justify-end">
        <button type="button" onClick={onCancel}
          className="px-3 py-1.5 text-xs text-gray-500 hover:text-gray-700 dark:hover:text-gray-200">
          Cancel
        </button>
        <button type="submit" disabled={saving || !form.name.trim()}
          className="px-4 py-1.5 text-xs font-medium bg-primary-600 text-white rounded-lg hover:bg-primary-700 disabled:opacity-50">
          {saving ? 'Adding…' : 'Add Visit'}
        </button>
      </div>
    </form>
  )
}
