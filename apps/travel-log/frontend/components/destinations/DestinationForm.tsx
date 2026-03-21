'use client'

import { useState } from 'react'
import { ChevronDown, ChevronUp } from 'lucide-react'
import { createDestination, updateDestination, getCurrencies } from '@/lib/api'
import type { Destination } from '@/lib/types'
import CountrySelector from './CountrySelector'
import CityAutocomplete from './CityAutocomplete'
import { useEffect } from 'react'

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
  const [showAccom, setShowAccom] = useState(
    !!(destination?.accommodation_name || destination?.accommodation_checkin_date)
  )
  const [currencies, setCurrencies] = useState<{ code: string; name: string }[]>([])

  const [form, setForm] = useState({
    city:                        destination?.city                        ?? '',
    country:                     destination?.country                     ?? '',
    country_code:                '',
    arrival_date:                destination?.arrival_date                ?? '',
    departure_date:              destination?.departure_date              ?? '',
    transport_type:              destination?.transport_type              ?? '',
    notes:                       destination?.notes                       ?? '',
    status:                      destination?.status                      ?? 'upcoming',
    sort_order:                  destination?.sort_order                  ?? 0,
    latitude:                    destination?.latitude                    ?? null as number | null,
    longitude:                   destination?.longitude                   ?? null as number | null,
    // Accommodation
    accommodation_name:          destination?.accommodation_name          ?? '',
    accommodation_address:       destination?.accommodation_address       ?? '',
    accommodation_checkin_date:  destination?.accommodation_checkin_date  ?? '',
    accommodation_checkin_time:  destination?.accommodation_checkin_time  ?? '',
    accommodation_checkout_date: destination?.accommodation_checkout_date ?? '',
    accommodation_checkout_time: destination?.accommodation_checkout_time ?? '',
    accommodation_confirmation:  destination?.accommodation_confirmation  ?? '',
    accommodation_url:           destination?.accommodation_url           ?? '',
    accommodation_price:         destination?.accommodation_price?.toString() ?? '',
    accommodation_currency:      destination?.accommodation_currency      ?? 'EUR',
  })

  useEffect(() => {
    getCurrencies().then(setCurrencies).catch(() => {})
  }, [])

  const set = (key: keyof typeof form) => (
    e: React.ChangeEvent<HTMLInputElement | HTMLTextAreaElement | HTMLSelectElement>
  ) => setForm(prev => ({ ...prev, [key]: e.target.value }))

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault()
    setLoading(true)
    setError('')
    try {
      const payload = {
        city:                        form.city,
        country:                     form.country,
        arrival_date:                form.arrival_date,
        departure_date:              form.departure_date,
        transport_type:              form.transport_type              || undefined,
        notes:                       form.notes                       || undefined,
        status:                      form.status,
        sort_order:                  Number(form.sort_order),
        latitude:                    form.latitude  ?? undefined,
        longitude:                   form.longitude ?? undefined,
        accommodation_name:          form.accommodation_name          || undefined,
        accommodation_address:       form.accommodation_address       || undefined,
        accommodation_checkin_date:  form.accommodation_checkin_date  || undefined,
        accommodation_checkin_time:  form.accommodation_checkin_time  || undefined,
        accommodation_checkout_date: form.accommodation_checkout_date || undefined,
        accommodation_checkout_time: form.accommodation_checkout_time || undefined,
        accommodation_confirmation:  form.accommodation_confirmation  || undefined,
        accommodation_url:           form.accommodation_url           || undefined,
        accommodation_price:         form.accommodation_price ? parseFloat(form.accommodation_price) : undefined,
        accommodation_currency:      form.accommodation_currency      || undefined,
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
  const labelCls = "block text-sm font-medium text-gray-700 dark:text-gray-300 mb-1"

  return (
    <form onSubmit={handleSubmit} className="space-y-4">
      {error && (
        <p className="text-sm text-red-600 dark:text-red-400 bg-red-50 dark:bg-red-900/20 p-3 rounded-lg">{error}</p>
      )}

      {/* Country */}
      <div>
        <label className={labelCls}>Country <span className="text-red-500">*</span></label>
        <CountrySelector
          value={form.country}
          className={inputCls}
          onChange={(code, name) => setForm(f => ({
            ...f, country: name, country_code: code, city: '', latitude: null, longitude: null,
          }))}
        />
      </div>

      {/* City */}
      <div>
        <label className={labelCls}>City <span className="text-red-500">*</span></label>
        <CityAutocomplete
          countryCode={form.country_code}
          value={form.city}
          disabled={!form.country_code}
          className={inputCls}
          onChange={(city, lat, lng) => setForm(f => ({ ...f, city, latitude: lat, longitude: lng }))}
        />
      </div>

      {/* Dates */}
      <div className="grid grid-cols-2 gap-4">
        <div>
          <label className={labelCls}>Arrival <span className="text-red-500">*</span></label>
          <input type="date" required value={form.arrival_date} onChange={set('arrival_date')} className={inputCls} />
        </div>
        <div>
          <label className={labelCls}>Departure <span className="text-red-500">*</span></label>
          <input type="date" required value={form.departure_date} onChange={set('departure_date')} className={inputCls} />
        </div>
      </div>

      {/* Transport + Status */}
      <div className="grid grid-cols-2 gap-4">
        <div>
          <label className={labelCls}>Transport Type</label>
          <select value={form.transport_type} onChange={set('transport_type')} className={inputCls}>
            <option value="">— none —</option>
            {TRANSPORT_OPTIONS.map(o => <option key={o} value={o}>{o.charAt(0).toUpperCase() + o.slice(1)}</option>)}
          </select>
        </div>
        <div>
          <label className={labelCls}>Status</label>
          <select value={form.status} onChange={set('status')} className={inputCls}>
            {STATUS_OPTIONS.map(o => <option key={o} value={o}>{o.charAt(0).toUpperCase() + o.slice(1)}</option>)}
          </select>
        </div>
      </div>

      {/* Notes */}
      <div>
        <label className={labelCls}>Notes</label>
        <textarea rows={2} value={form.notes} onChange={set('notes')} className={`${inputCls} resize-none`} />
      </div>

      {/* ── Accommodation Details (collapsible) ── */}
      <div className="border border-gray-200 dark:border-gray-700 rounded-lg overflow-hidden">
        <button
          type="button"
          onClick={() => setShowAccom(v => !v)}
          className="w-full flex items-center justify-between px-4 py-2.5 bg-gray-50 dark:bg-gray-800/60 text-sm font-medium text-gray-700 dark:text-gray-300 hover:bg-gray-100 dark:hover:bg-gray-800"
        >
          <span>🏨 Accommodation Details</span>
          {showAccom ? <ChevronUp size={15} /> : <ChevronDown size={15} />}
        </button>

        {showAccom && (
          <div className="p-4 space-y-4">
            {/* Name */}
            <div>
              <label className={labelCls}>Hotel / Accommodation Name</label>
              <input type="text" value={form.accommodation_name} onChange={set('accommodation_name')}
                placeholder="e.g. Hotel Roma" className={inputCls} />
            </div>

            {/* Address */}
            <div>
              <label className={labelCls}>Address</label>
              <input type="text" value={form.accommodation_address} onChange={set('accommodation_address')}
                placeholder="Full street address" className={inputCls} />
            </div>

            {/* Check-in */}
            <div className="grid grid-cols-2 gap-4">
              <div>
                <label className={labelCls}>Check-in Date</label>
                <input type="date" value={form.accommodation_checkin_date} onChange={set('accommodation_checkin_date')} className={inputCls} />
              </div>
              <div>
                <label className={labelCls}>Check-in Time</label>
                <input type="time" value={form.accommodation_checkin_time} onChange={set('accommodation_checkin_time')} className={inputCls} />
              </div>
            </div>

            {/* Check-out */}
            <div className="grid grid-cols-2 gap-4">
              <div>
                <label className={labelCls}>Check-out Date</label>
                <input type="date" value={form.accommodation_checkout_date} onChange={set('accommodation_checkout_date')} className={inputCls} />
              </div>
              <div>
                <label className={labelCls}>Check-out Time</label>
                <input type="time" value={form.accommodation_checkout_time} onChange={set('accommodation_checkout_time')} className={inputCls} />
              </div>
            </div>

            {/* Price + Currency */}
            <div className="grid grid-cols-2 gap-4">
              <div>
                <label className={labelCls}>Price / Night</label>
                <input type="number" min="0" step="0.01" value={form.accommodation_price}
                  onChange={set('accommodation_price')} placeholder="0.00" className={inputCls} />
              </div>
              <div>
                <label className={labelCls}>Currency</label>
                <select value={form.accommodation_currency} onChange={set('accommodation_currency')} className={inputCls}>
                  {currencies.length > 0
                    ? currencies.map(c => <option key={c.code} value={c.code}>{c.code} — {c.name}</option>)
                    : <option value="EUR">EUR</option>
                  }
                </select>
              </div>
            </div>

            {/* Confirmation */}
            <div>
              <label className={labelCls}>Confirmation Number</label>
              <input type="text" value={form.accommodation_confirmation} onChange={set('accommodation_confirmation')}
                placeholder="ABC123456" className={inputCls} />
            </div>

            {/* URL */}
            <div>
              <label className={labelCls}>Booking URL</label>
              <input type="url" value={form.accommodation_url} onChange={set('accommodation_url')}
                placeholder="https://…" className={inputCls} />
            </div>
          </div>
        )}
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
