'use client'

import { useState, useEffect } from 'react'
import { createDestination, updateDestination, getWorldCountries } from '@/lib/api'
import type { Destination, WorldCountry, WorldCity } from '@/lib/types'
import CityAutocomplete from './CityAutocomplete'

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
  const [countries, setCountries] = useState<WorldCountry[]>([])
  const [form, setForm] = useState({
    city:                  destination?.city                  ?? '',
    country:               destination?.country               ?? '',
    country_code:          '',
    arrival_date:          destination?.arrival_date          ?? '',
    departure_date:        destination?.departure_date        ?? '',
    accommodation_name:    destination?.accommodation_name    ?? '',
    accommodation_address: destination?.accommodation_address ?? '',
    transport_type:        destination?.transport_type        ?? '',
    notes:                 destination?.notes                 ?? '',
    status:                destination?.status                ?? 'upcoming',
    sort_order:            destination?.sort_order            ?? 0,
    latitude:              destination?.latitude              ?? null as number | null,
    longitude:             destination?.longitude             ?? null as number | null,
  })

  useEffect(() => {
    getWorldCountries().then(setCountries).catch(() => {})
  }, [])

  const set = (key: keyof typeof form) => (
    e: React.ChangeEvent<HTMLInputElement | HTMLTextAreaElement | HTMLSelectElement>
  ) => setForm(prev => ({ ...prev, [key]: e.target.value }))

  const handleCountryChange = (e: React.ChangeEvent<HTMLSelectElement>) => {
    const code = e.target.value
    const found = countries.find(c => c.code === code)
    setForm(prev => ({
      ...prev,
      country_code: code,
      country: found?.name ?? prev.country,
      city: '',
      latitude: null,
      longitude: null,
    }))
  }

  const handleCitySelect = (result: WorldCity) => {
    setForm(prev => ({
      ...prev,
      city: result.city,
      country: result.country,
      country_code: result.country_code,
      latitude: result.latitude,
      longitude: result.longitude,
    }))
  }

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault()
    setLoading(true)
    setError('')
    try {
      const payload = {
        city:                  form.city,
        country:               form.country,
        arrival_date:          form.arrival_date,
        departure_date:        form.departure_date,
        accommodation_name:    form.accommodation_name   || undefined,
        accommodation_address: form.accommodation_address || undefined,
        transport_type:        form.transport_type        || undefined,
        notes:                 form.notes                 || undefined,
        status:                form.status,
        sort_order:            Number(form.sort_order),
        latitude:              form.latitude  ?? undefined,
        longitude:             form.longitude ?? undefined,
      }
      if (destination) {
        await updateDestination(destination.id, payload)
      } else {
        await createDestination(tripId, payload)
      }
      onSaved()
    } catch (err: unknown) {
      setError(err instanceof Error ? err.message : 'Something went wrong')
    } finally {
      setLoading(false)
    }
  }

  const inputCls = "w-full px-3 py-2 rounded-lg border border-gray-300 dark:border-gray-700 bg-white dark:bg-gray-800 text-gray-900 dark:text-white text-sm focus:ring-2 focus:ring-primary-500 focus:outline-none"

  return (
    <form onSubmit={handleSubmit} className="space-y-4">
      {error && (
        <p className="text-sm text-red-600 dark:text-red-400 bg-red-50 dark:bg-red-900/20 p-3 rounded-lg">{error}</p>
      )}

      {/* Country selector */}
      <div>
        <label className="block text-sm font-medium text-gray-700 dark:text-gray-300 mb-1">
          Country <span className="text-red-500">*</span>
        </label>
        {countries.length > 0 ? (
          <select
            value={form.country_code}
            onChange={handleCountryChange}
            className={inputCls}
          >
            <option value="">— select country —</option>
            {countries.map(c => (
              <option key={c.code} value={c.code}>{c.emoji} {c.name}</option>
            ))}
          </select>
        ) : (
          <input
            type="text"
            required
            value={form.country}
            onChange={set('country')}
            placeholder="Country name"
            className={inputCls}
          />
        )}
      </div>

      {/* City autocomplete */}
      <div>
        <label className="block text-sm font-medium text-gray-700 dark:text-gray-300 mb-1">
          City <span className="text-red-500">*</span>
        </label>
        <CityAutocomplete
          countryCode={form.country_code}
          value={form.city}
          onChange={city => setForm(prev => ({ ...prev, city }))}
          onSelect={handleCitySelect}
          required
          placeholder={form.country_code ? 'Type city name…' : 'Type to search globally…'}
          className={inputCls}
        />
        {form.latitude && form.longitude && (
          <p className="text-xs text-gray-400 mt-0.5">
            {form.latitude.toFixed(4)}, {form.longitude.toFixed(4)}
          </p>
        )}
      </div>

      {/* Dates */}
      <div className="grid grid-cols-2 gap-4">
        <div>
          <label className="block text-sm font-medium text-gray-700 dark:text-gray-300 mb-1">
            Arrival <span className="text-red-500">*</span>
          </label>
          <input type="date" required value={form.arrival_date} onChange={set('arrival_date')} className={inputCls} />
        </div>
        <div>
          <label className="block text-sm font-medium text-gray-700 dark:text-gray-300 mb-1">
            Departure <span className="text-red-500">*</span>
          </label>
          <input type="date" required value={form.departure_date} onChange={set('departure_date')} className={inputCls} />
        </div>
      </div>

      {/* Accommodation */}
      <div>
        <label className="block text-sm font-medium text-gray-700 dark:text-gray-300 mb-1">Accommodation Name</label>
        <input type="text" value={form.accommodation_name} onChange={set('accommodation_name')} className={inputCls} />
      </div>

      {/* Transport + Status */}
      <div className="grid grid-cols-2 gap-4">
        <div>
          <label className="block text-sm font-medium text-gray-700 dark:text-gray-300 mb-1">Transport Type</label>
          <select value={form.transport_type} onChange={set('transport_type')} className={inputCls}>
            <option value="">— none —</option>
            {TRANSPORT_OPTIONS.map(o => <option key={o} value={o}>{o.charAt(0).toUpperCase() + o.slice(1)}</option>)}
          </select>
        </div>
        <div>
          <label className="block text-sm font-medium text-gray-700 dark:text-gray-300 mb-1">Status</label>
          <select value={form.status} onChange={set('status')} className={inputCls}>
            {STATUS_OPTIONS.map(o => <option key={o} value={o}>{o.charAt(0).toUpperCase() + o.slice(1)}</option>)}
          </select>
        </div>
      </div>

      {/* Notes */}
      <div>
        <label className="block text-sm font-medium text-gray-700 dark:text-gray-300 mb-1">Notes</label>
        <textarea rows={2} value={form.notes} onChange={set('notes')}
          className={`${inputCls} resize-none`} />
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
