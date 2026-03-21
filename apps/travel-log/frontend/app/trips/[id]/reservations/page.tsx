'use client'

import { useEffect, useState } from 'react'
import Link from 'next/link'
import { ArrowLeft, PlusCircle } from 'lucide-react'
import { getReservations, getDestinations } from '@/lib/api'
import ReservationCard from '@/components/reservations/ReservationCard'
import ReservationForm from '@/components/reservations/ReservationForm'
import type { Reservation, Destination } from '@/lib/types'

type Filter = 'all' | 'flight' | 'hotel' | 'transport' | 'ticket' | 'other'

const FILTERS: { key: Filter; label: string }[] = [
  { key: 'all',       label: 'All' },
  { key: 'flight',    label: '✈️ Flights' },
  { key: 'hotel',     label: '🏨 Hotels' },
  { key: 'transport', label: '🚆 Transport' },
  { key: 'ticket',    label: '🎟️ Tickets' },
  { key: 'other',     label: '📌 Other' },
]

export default function ReservationsPage({ params }: { params: { id: string } }) {
  const tripId = params.id
  const [reservations, setReservations] = useState<Reservation[]>([])
  const [destinations, setDestinations] = useState<Destination[]>([])
  const [loading, setLoading] = useState(true)
  const [showForm, setShowForm] = useState(false)
  const [editing, setEditing] = useState<Reservation | null>(null)
  const [filter, setFilter] = useState<Filter>('all')

  const load = async () => {
    try {
      const [res, dests] = await Promise.all([
        getReservations(tripId),
        getDestinations(tripId),
      ])
      setReservations(res)
      setDestinations(dests)
    } catch { /* ignore */ }
    finally { setLoading(false) }
  }

  useEffect(() => { load() }, [tripId])

  const handleSaved = () => {
    setShowForm(false)
    setEditing(null)
    load()
  }

  const filtered = filter === 'all'
    ? reservations
    : reservations.filter(r => r.type === filter)

  return (
    <div className="max-w-2xl mx-auto space-y-5">
      <div className="flex items-center justify-between">
        <Link href={`/trips/${tripId}`} className="inline-flex items-center gap-1.5 text-sm text-gray-500 hover:text-gray-700 dark:hover:text-gray-200">
          <ArrowLeft size={14} /> Back to trip
        </Link>
        <button
          onClick={() => { setShowForm(true); setEditing(null) }}
          className="flex items-center gap-2 px-3 py-2 bg-primary-600 text-white rounded-lg hover:bg-primary-700 text-sm font-medium"
        >
          <PlusCircle size={15} /> Add Reservation
        </button>
      </div>

      <h1 className="text-xl font-bold text-gray-900 dark:text-white">Reservations</h1>

      {/* Form */}
      {(showForm || editing) && (
        <div className="bg-white dark:bg-gray-900 rounded-xl border border-gray-200 dark:border-gray-800 p-5">
          <h2 className="text-base font-semibold text-gray-900 dark:text-white mb-4">
            {editing ? 'Edit Reservation' : 'New Reservation'}
          </h2>
          <ReservationForm
            tripId={tripId}
            destinations={destinations}
            reservation={editing ?? undefined}
            onSaved={handleSaved}
            onCancel={() => { setShowForm(false); setEditing(null) }}
          />
        </div>
      )}

      {/* Filter tabs */}
      {!loading && reservations.length > 0 && (
        <div className="flex gap-1 overflow-x-auto pb-1">
          {FILTERS.map(f => (
            <button
              key={f.key}
              onClick={() => setFilter(f.key)}
              className={`shrink-0 px-3 py-1.5 rounded-lg text-xs font-medium transition-colors ${
                filter === f.key
                  ? 'bg-primary-600 text-white'
                  : 'bg-gray-100 dark:bg-gray-800 text-gray-600 dark:text-gray-300 hover:bg-gray-200 dark:hover:bg-gray-700'
              }`}
            >
              {f.label}
            </button>
          ))}
        </div>
      )}

      {/* List */}
      {loading ? (
        <div className="space-y-3">
          {[1, 2, 3].map(i => (
            <div key={i} className="h-28 bg-gray-100 dark:bg-gray-800 rounded-xl animate-pulse" />
          ))}
        </div>
      ) : filtered.length === 0 && !showForm ? (
        <div className="text-center py-12 bg-white dark:bg-gray-900 rounded-xl border border-dashed border-gray-300 dark:border-gray-700">
          <p className="text-2xl mb-2">🎟️</p>
          <p className="text-sm text-gray-400 dark:text-gray-500">
            {filter === 'all' ? 'No reservations yet. Add your first one.' : `No ${filter} reservations.`}
          </p>
        </div>
      ) : (
        <div className="space-y-3">
          {filtered.map(r => (
            <ReservationCard
              key={r.id}
              reservation={r}
              onEdit={() => { setEditing(r); setShowForm(false) }}
              onDeleted={load}
            />
          ))}
        </div>
      )}
    </div>
  )
}
