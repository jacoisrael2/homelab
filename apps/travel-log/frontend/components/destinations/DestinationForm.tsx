'use client'

import { useState } from 'react'
import { createDestination, updateDestination } from '@/lib/api'
import type { Destination } from '@/lib/types'

const TRANSPORT_OPTIONS = ['flight', 'train', 'bus', 'car', 'ferry', 'other']
const STATUS_OPTIONS = ['upcoming', 'current', 'completed']

interface DestinationFormProps {
  tripId: string
  destination?: Destination
  onSaved: () => void
  onCancel: () => void
}

export default function DestinationForm({ tripId, destination, onSaved, onCancel }: DestinationFormProps) {
  const [loading, setLoading] = useState(false)
  const [error, setError] = useState('')
  const [form, setForm] = useState({
    city: destination?.city ?? '',
    country: destination?.country ?? '',
    arrival_date: destination?.arrival_date ?? '',
    departure_date: destination?.departure_date ?? '',
    accommodation_name: destination?.accommodation_name ?? '',
    accommodation_address: destination?.accommodation_address ?? '',
    transport_type: destination?.transport_type ?? '',
    notes: destination?.notes ?? '',
    status: destination?.status ?? 'upcoming',
    sort_order: destination?.sort_order ?? 0,
  })

  const set = (key: keyof typeof form) => (
    e: React.ChangeEvent<HTMLInputElement | HTMLTextAreaElement | HTMLSelectElement>
  ) => setForm(prev => ({ ...prev, [key]: e.target.value }))

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault()
    setLoading(true)
    setError('')
    try {
      if (destination) {
        await updateDestination(destination.id, form)
      } else {
        await createDestination(tripId, form)
      }
      onSaved()
    } catch (err: unknown) {
      setError(err instanceof Error ? err.message : 'Something went wrong')
    } finally {
      setLoading(false)
    }
  }

  return (
    <form onSubmit={handleSubmit} className="space-y-4">
      {error && (
        <p className="text-sm text-red-600 dark:text-red-400 bg-red-50 dark:bg-red-900/20 p-3 rounded-lg">{error}</p>
      )}
      <div className="grid grid-cols-2 gap-4">
        {(['city', 'country'] as const).map(field => (
          <div key={field}>
            <label className="block text-sm font-medium text-gray-700 dark:text-gray-300 mb-1 capitalize">
              {field} <span className="text-red-500">*</span>
            </label>
            <input
              type="text"
              required
              value={form[field]}
              onChange={set(field)}
              className="w-full px-3 py-2 rounded-lg border border-gray-300 dark:border-gray-700 bg-white dark:bg-gray-800 text-sm focus:ring-2 focus:ring-primary-500 focus:outline-none"
            />
          </div>
        ))}
      </div>

      <div className="grid grid-cols-2 gap-4">
        <div>
          <label className="block text-sm font-medium text-gray-700 dark:text-gray-300 mb-1">
            Arrival <span className="text-red-500">*</span>
          </label>
          <input type="date" required value={form.arrival_date} onChange={set('arrival_date')}
            className="w-full px-3 py-2 rounded-lg border border-gray-300 dark:border-gray-700 bg-white dark:bg-gray-800 text-sm focus:ring-2 focus:ring-primary-500 focus:outline-none" />
        </div>
        <div>
          <label className="block text-sm font-medium text-gray-700 dark:text-gray-300 mb-1">
            Departure <span className="text-red-500">*</span>
          </label>
          <input type="date" required value={form.departure_date} onChange={set('departure_date')}
            className="w-full px-3 py-2 rounded-lg border border-gray-300 dark:border-gray-700 bg-white dark:bg-gray-800 text-sm focus:ring-2 focus:ring-primary-500 focus:outline-none" />
        </div>
      </div>

      <div>
        <label className="block text-sm font-medium text-gray-700 dark:text-gray-300 mb-1">Accommodation Name</label>
        <input type="text" value={form.accommodation_name} onChange={set('accommodation_name')}
          className="w-full px-3 py-2 rounded-lg border border-gray-300 dark:border-gray-700 bg-white dark:bg-gray-800 text-sm focus:ring-2 focus:ring-primary-500 focus:outline-none" />
      </div>

      <div className="grid grid-cols-2 gap-4">
        <div>
          <label className="block text-sm font-medium text-gray-700 dark:text-gray-300 mb-1">Transport Type</label>
          <select value={form.transport_type} onChange={set('transport_type')}
            className="w-full px-3 py-2 rounded-lg border border-gray-300 dark:border-gray-700 bg-white dark:bg-gray-800 text-sm focus:ring-2 focus:ring-primary-500 focus:outline-none">
            <option value="">— none —</option>
            {TRANSPORT_OPTIONS.map(o => <option key={o} value={o}>{o.charAt(0).toUpperCase() + o.slice(1)}</option>)}
          </select>
        </div>
        <div>
          <label className="block text-sm font-medium text-gray-700 dark:text-gray-300 mb-1">Status</label>
          <select value={form.status} onChange={set('status')}
            className="w-full px-3 py-2 rounded-lg border border-gray-300 dark:border-gray-700 bg-white dark:bg-gray-800 text-sm focus:ring-2 focus:ring-primary-500 focus:outline-none">
            {STATUS_OPTIONS.map(o => <option key={o} value={o}>{o.charAt(0).toUpperCase() + o.slice(1)}</option>)}
          </select>
        </div>
      </div>

      <div>
        <label className="block text-sm font-medium text-gray-700 dark:text-gray-300 mb-1">Notes</label>
        <textarea rows={2} value={form.notes} onChange={set('notes')}
          className="w-full px-3 py-2 rounded-lg border border-gray-300 dark:border-gray-700 bg-white dark:bg-gray-800 text-sm focus:ring-2 focus:ring-primary-500 focus:outline-none resize-none" />
      </div>

      <div className="flex gap-3 pt-1">
        <button type="submit" disabled={loading}
          className="flex-1 py-2.5 bg-primary-600 text-white rounded-lg hover:bg-primary-700 disabled:opacity-60 text-sm font-medium">
          {loading ? 'Saving…' : destination ? 'Update' : 'Add Destination'}
        </button>
        <button type="button" onClick={onCancel}
          className="px-4 py-2.5 border border-gray-300 dark:border-gray-700 rounded-lg text-sm font-medium hover:bg-gray-50 dark:hover:bg-gray-800">
          Cancel
        </button>
      </div>
    </form>
  )
}
