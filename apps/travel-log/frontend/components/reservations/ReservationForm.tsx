'use client'

import { useState, useEffect } from 'react'
import { getCurrencies } from '@/lib/api'
import { createReservation, updateReservation } from '@/lib/api'
import type { Reservation, Destination, Currency } from '@/lib/types'

const TYPES = ['flight', 'hotel', 'transport', 'ticket', 'other'] as const
const STATUSES = ['BOOKED', 'PENDING', 'REQUIRED', 'CANCELLED'] as const

interface Props {
  tripId: string
  destinations: Destination[]
  reservation?: Reservation
  onSaved: () => void
  onCancel: () => void
}

export default function ReservationForm({ tripId, destinations, reservation, onSaved, onCancel }: Props) {
  const [currencies, setCurrencies] = useState<Currency[]>([])
  const [loading, setLoading] = useState(false)
  const [error, setError] = useState('')

  const [form, setForm] = useState({
    type:              reservation?.type              ?? 'flight',
    name:              reservation?.name              ?? '',
    location:          reservation?.location          ?? '',
    address:           reservation?.address           ?? '',
    date:              reservation?.date              ?? '',
    time:              reservation?.time              ?? '',
    confirmation_code: reservation?.confirmation_code ?? '',
    amount:            reservation?.amount?.toString() ?? '',
    currency_code:     reservation?.currency_code     ?? 'EUR',
    card_charge_date:  reservation?.card_charge_date  ?? '',
    notes:             reservation?.notes             ?? '',
    url:               reservation?.url               ?? '',
    status:            reservation?.status            ?? 'PENDING',
    destination_id:    reservation?.destination_id    ?? '',
  })

  useEffect(() => {
    getCurrencies().then(setCurrencies).catch(() => {})
  }, [])

  const set = (key: keyof typeof form) =>
    (e: React.ChangeEvent<HTMLInputElement | HTMLTextAreaElement | HTMLSelectElement>) =>
      setForm(prev => ({ ...prev, [key]: e.target.value }))

  const clean = (v: string | undefined): string | undefined =>
    (!v || v.trim() === '') ? undefined : v.trim()

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault()
    setLoading(true)
    setError('')
    try {
      const payload: Partial<Reservation> = {
        type:              form.type as Reservation['type'],
        name:              form.name,
        location:          clean(form.location),
        address:           clean(form.address),
        date:              form.date,
        time:              clean(form.time),
        confirmation_code: clean(form.confirmation_code),
        amount:            form.amount ? parseFloat(form.amount) : undefined,
        currency_code:     clean(form.currency_code) ?? 'EUR',
        card_charge_date:  clean(form.card_charge_date),
        notes:             clean(form.notes),
        url:               clean(form.url),
        status:            form.status as Reservation['status'],
        destination_id:    clean(form.destination_id),
      }
      if (reservation) {
        await updateReservation(reservation.id, payload)
      } else {
        await createReservation(tripId, payload)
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

      {/* Type + Status */}
      <div className="grid grid-cols-2 gap-4">
        <div>
          <label className={labelCls}>Type <span className="text-red-500">*</span></label>
          <select value={form.type} onChange={set('type')} className={inputCls}>
            {TYPES.map(t => <option key={t} value={t}>{t.charAt(0).toUpperCase() + t.slice(1)}</option>)}
          </select>
        </div>
        <div>
          <label className={labelCls}>Status</label>
          <select value={form.status} onChange={set('status')} className={inputCls}>
            {STATUSES.map(s => <option key={s} value={s}>{s}</option>)}
          </select>
        </div>
      </div>

      {/* Name */}
      <div>
        <label className={labelCls}>Name <span className="text-red-500">*</span></label>
        <input type="text" required value={form.name} onChange={set('name')}
          placeholder="e.g. Vatican Museums, Hotel Roma, TAP TP1234"
          className={inputCls} />
      </div>

      {/* Date + Time */}
      <div className="grid grid-cols-2 gap-4">
        <div>
          <label className={labelCls}>Date <span className="text-red-500">*</span></label>
          <input type="date" required value={form.date} onChange={set('date')} className={inputCls} />
        </div>
        <div>
          <label className={labelCls}>Time</label>
          <input type="time" value={form.time} onChange={set('time')} className={inputCls} />
        </div>
      </div>

      {/* Location + Destination */}
      <div className="grid grid-cols-2 gap-4">
        <div>
          <label className={labelCls}>Location</label>
          <input type="text" value={form.location} onChange={set('location')}
            placeholder="Venue or address name"
            className={inputCls} />
        </div>
        <div>
          <label className={labelCls}>City</label>
          <select value={form.destination_id} onChange={set('destination_id')} className={inputCls}>
            <option value="">— any city —</option>
            {destinations.map(d => (
              <option key={d.id} value={d.id}>{d.city}, {d.country}</option>
            ))}
          </select>
        </div>
      </div>

      {/* Address */}
      <div>
        <label className={labelCls}>Address</label>
        <input type="text" value={form.address} onChange={set('address')}
          placeholder="Full street address"
          className={inputCls} />
      </div>

      {/* Amount + Currency */}
      <div className="grid grid-cols-2 gap-4">
        <div>
          <label className={labelCls}>Amount</label>
          <input type="number" min="0" step="0.01" value={form.amount} onChange={set('amount')}
            placeholder="0.00"
            className={inputCls} />
        </div>
        <div>
          <label className={labelCls}>Currency</label>
          <select value={form.currency_code} onChange={set('currency_code')} className={inputCls}>
            {currencies.map(c => (
              <option key={c.code} value={c.code}>{c.code} — {c.name}</option>
            ))}
          </select>
        </div>
      </div>

      {/* Confirmation + Card charge date */}
      <div className="grid grid-cols-2 gap-4">
        <div>
          <label className={labelCls}>Confirmation Code</label>
          <input type="text" value={form.confirmation_code} onChange={set('confirmation_code')}
            placeholder="ABC123"
            className={inputCls} />
        </div>
        <div>
          <label className={labelCls}>Card Charge Date</label>
          <input type="date" value={form.card_charge_date} onChange={set('card_charge_date')} className={inputCls} />
        </div>
      </div>

      {/* URL */}
      <div>
        <label className={labelCls}>Booking URL</label>
        <input type="url" value={form.url} onChange={set('url')}
          placeholder="https://…"
          className={inputCls} />
      </div>

      {/* Notes */}
      <div>
        <label className={labelCls}>Notes</label>
        <textarea rows={2} value={form.notes} onChange={set('notes')}
          className={`${inputCls} resize-none`} />
      </div>

      <div className="flex gap-3 pt-1">
        <button type="submit" disabled={loading}
          className="flex-1 py-2.5 bg-primary-600 text-white rounded-lg hover:bg-primary-700 disabled:opacity-60 text-sm font-medium">
          {loading ? 'Saving…' : reservation ? 'Update' : 'Add Reservation'}
        </button>
        <button type="button" onClick={onCancel}
          className="px-4 py-2.5 border border-gray-300 dark:border-gray-700 rounded-lg text-sm font-medium hover:bg-gray-50 dark:hover:bg-gray-800">
          Cancel
        </button>
      </div>
    </form>
  )
}
