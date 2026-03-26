'use client'

import { useState, useEffect } from 'react'
import Link from 'next/link'
import { Briefcase, PlusCircle, ExternalLink, Check, Trash2 } from 'lucide-react'
import { getTrips, getReservations, getDestinations, deleteReservation, markReservationCharged } from '@/lib/api'
import ReservationForm from '@/components/reservations/ReservationForm'
import type { Trip, Reservation, Destination } from '@/lib/types'

const TYPE_ICONS: Record<string, string> = {
  flight: '✈️', hotel: '🏨', transport: '🚆', ticket: '🎟️', other: '📌',
}

const STATUS_COLORS: Record<string, string> = {
  BOOKED:    'bg-emerald-100 text-emerald-700 dark:bg-emerald-900/30 dark:text-emerald-300',
  PENDING:   'bg-amber-100 text-amber-700 dark:bg-amber-900/30 dark:text-amber-300',
  REQUIRED:  'bg-red-100 text-red-700 dark:bg-red-900/30 dark:text-red-300',
  CANCELLED: 'bg-gray-100 text-gray-500 dark:bg-gray-800 dark:text-gray-400',
}

const STATUS_LABELS: Record<string, string> = {
  BOOKED: 'Reservado', PENDING: 'Pendente', REQUIRED: 'Necessário', CANCELLED: 'Cancelado',
}

export default function ReservationsPage() {
  const [trips, setTrips] = useState<Trip[]>([])
  const [selectedTripId, setSelectedTripId] = useState('')
  const [reservations, setReservations] = useState<Reservation[]>([])
  const [destinations, setDestinations] = useState<Destination[]>([])
  const [loading, setLoading] = useState(false)
  const [showForm, setShowForm] = useState(false)
  const [editing, setEditing] = useState<Reservation | null>(null)
  const [filter, setFilter] = useState<'all' | 'flight' | 'hotel' | 'transport' | 'ticket' | 'other'>('all')

  useEffect(() => {
    getTrips().then(t => {
      setTrips(t)
      if (t.length > 0) setSelectedTripId(t[0].id)
    })
  }, [])

  const load = () => {
    if (!selectedTripId) return
    setLoading(true)
    Promise.all([
      getReservations(selectedTripId),
      getDestinations(selectedTripId),
    ]).then(([res, dests]) => {
      setReservations(res)
      setDestinations(dests)
    }).finally(() => setLoading(false))
  }

  useEffect(() => { load() }, [selectedTripId])

  const handleSaved = () => {
    setShowForm(false)
    setEditing(null)
    load()
  }

  const handleDelete = async (id: string) => {
    if (!confirm('Remover esta reserva?')) return
    await deleteReservation(id)
    setReservations(prev => prev.filter(r => r.id !== id))
  }

  const handleMarkCharged = async (id: string) => {
    const updated = await markReservationCharged(id)
    setReservations(prev => prev.map(r => r.id === id ? updated : r))
  }

  const filtered = filter === 'all' ? reservations : reservations.filter(r => r.type === filter)
  const scheduledPending = reservations.filter(r => r.is_scheduled_charge && !r.already_charged)

  return (
    <div className="max-w-3xl mx-auto space-y-6">
      {/* Header */}
      <div className="flex items-center justify-between">
        <div className="flex items-center gap-3">
          <div className="w-10 h-10 bg-blue-100 dark:bg-blue-900/30 rounded-xl flex items-center justify-center">
            <Briefcase size={20} className="text-blue-600 dark:text-blue-400" />
          </div>
          <div>
            <h1 className="text-xl font-bold text-gray-900 dark:text-white">Reservas</h1>
            <p className="text-sm text-gray-500 dark:text-gray-400">Passagens, hotéis e ingressos</p>
          </div>
        </div>
        <button
          onClick={() => { setShowForm(true); setEditing(null) }}
          disabled={!selectedTripId}
          className="flex items-center gap-2 px-4 py-2 bg-primary-600 text-white rounded-lg hover:bg-primary-700 text-sm font-medium min-h-[44px] disabled:opacity-50"
        >
          <PlusCircle size={16} /> Nova Reserva
        </button>
      </div>

      {/* Trip selector */}
      <div className="bg-white dark:bg-gray-900 rounded-xl border border-gray-200 dark:border-gray-800 p-4">
        <label className="text-xs font-medium text-gray-500 dark:text-gray-400 block mb-1">Viagem</label>
        <div className="flex items-center gap-2">
          <select
            value={selectedTripId}
            onChange={e => setSelectedTripId(e.target.value)}
            className="flex-1 text-sm border border-gray-200 dark:border-gray-700 rounded-lg px-3 py-2 bg-white dark:bg-gray-800 text-gray-900 dark:text-white focus:outline-none focus:ring-2 focus:ring-primary-500"
          >
            {trips.map(t => (
              <option key={t.id} value={t.id}>{t.name}</option>
            ))}
          </select>
          {selectedTripId && (
            <Link
              href={`/trips/${selectedTripId}/reservations`}
              className="flex items-center gap-1 px-3 py-2 text-xs text-primary-600 dark:text-primary-400 border border-primary-200 dark:border-primary-800 rounded-lg hover:bg-primary-50 dark:hover:bg-primary-900/20"
            >
              <ExternalLink size={12} /> Ver completo
            </Link>
          )}
        </div>
      </div>

      {/* Scheduled charges alert */}
      {scheduledPending.length > 0 && (
        <div className="bg-amber-50 dark:bg-amber-900/20 border border-amber-200 dark:border-amber-800 rounded-xl p-4">
          <p className="text-sm font-medium text-amber-800 dark:text-amber-200">
            💳 {scheduledPending.length} cobrança{scheduledPending.length > 1 ? 's' : ''} programada{scheduledPending.length > 1 ? 's' : ''} pendente{scheduledPending.length > 1 ? 's' : ''}
          </p>
          <p className="text-xs text-amber-600 dark:text-amber-400 mt-0.5">
            Total: {reservations[0]?.currency_code ?? 'EUR'}{' '}
            {scheduledPending.reduce((s, r) => s + (r.amount ?? 0), 0).toLocaleString('pt-BR', { minimumFractionDigits: 2 })}
          </p>
        </div>
      )}

      {/* Form */}
      {(showForm || editing) && selectedTripId && (
        <div className="bg-white dark:bg-gray-900 rounded-xl border border-gray-200 dark:border-gray-800 p-5">
          <h2 className="text-base font-semibold text-gray-900 dark:text-white mb-4">
            {editing ? 'Editar Reserva' : 'Nova Reserva'}
          </h2>
          <ReservationForm
            tripId={selectedTripId}
            destinations={destinations}
            reservation={editing ?? undefined}
            onSaved={handleSaved}
            onCancel={() => { setShowForm(false); setEditing(null) }}
          />
        </div>
      )}

      {/* Filter tabs */}
      {!loading && reservations.length > 0 && (
        <div className="flex gap-1 flex-wrap">
          {(['all', 'flight', 'hotel', 'transport', 'ticket', 'other'] as const).map(f => (
            <button
              key={f}
              onClick={() => setFilter(f)}
              className={`px-3 py-1.5 text-xs font-medium rounded-lg transition-colors ${
                filter === f
                  ? 'bg-primary-600 text-white'
                  : 'bg-gray-100 dark:bg-gray-800 text-gray-600 dark:text-gray-300 hover:bg-gray-200 dark:hover:bg-gray-700'
              }`}
            >
              {f === 'all' ? 'Todos' : TYPE_ICONS[f] + ' ' + f.charAt(0).toUpperCase() + f.slice(1)}
            </button>
          ))}
        </div>
      )}

      {/* List */}
      {loading ? (
        <div className="space-y-2">
          {[1, 2, 3].map(i => (
            <div key={i} className="h-20 bg-gray-100 dark:bg-gray-800 rounded-xl animate-pulse" />
          ))}
        </div>
      ) : filtered.length === 0 && !showForm ? (
        <div className="text-center py-16 bg-white dark:bg-gray-900 rounded-xl border border-dashed border-gray-300 dark:border-gray-700">
          <Briefcase size={40} className="mx-auto text-gray-300 dark:text-gray-600 mb-3" />
          <p className="text-gray-500 dark:text-gray-400">Nenhuma reserva encontrada.</p>
          <button
            onClick={() => setShowForm(true)}
            className="mt-3 text-sm text-primary-600 dark:text-primary-400 hover:underline"
          >
            Adicionar primeira reserva
          </button>
        </div>
      ) : (
        <div className="divide-y divide-gray-100 dark:divide-gray-800 bg-white dark:bg-gray-900 rounded-xl border border-gray-200 dark:border-gray-800 overflow-hidden">
          {filtered.map(r => (
            <div key={r.id} className={`flex items-center gap-3 px-4 py-3 ${r.already_charged ? 'opacity-60' : ''}`}>
              <span className="text-xl shrink-0">{TYPE_ICONS[r.type] ?? '📌'}</span>
              <div className="flex-1 min-w-0">
                <div className="flex items-center gap-2 flex-wrap">
                  <span className="text-sm font-medium text-gray-900 dark:text-white truncate">{r.name}</span>
                  <span className={`text-xs px-1.5 py-0.5 rounded-full font-medium ${STATUS_COLORS[r.status]}`}>
                    {STATUS_LABELS[r.status]}
                  </span>
                  {r.is_scheduled_charge && !r.already_charged && (
                    <span className="text-xs px-1.5 py-0.5 rounded-full bg-blue-100 dark:bg-blue-900/30 text-blue-700 dark:text-blue-300">
                      💳 Agendado
                    </span>
                  )}
                  {r.already_charged && (
                    <span className="text-xs px-1.5 py-0.5 rounded-full bg-gray-100 dark:bg-gray-800 text-gray-500 dark:text-gray-400">
                      ✅ Cobrado
                    </span>
                  )}
                </div>
                <div className="flex items-center gap-2 mt-0.5 flex-wrap">
                  <span className="text-xs text-gray-400">
                    {new Date(r.date + 'T00:00:00').toLocaleDateString('pt-BR')}
                  </span>
                  {r.location && <span className="text-xs text-gray-400">📍 {r.location}</span>}
                  {r.confirmation_code && (
                    <span className="text-xs font-mono text-gray-400">{r.confirmation_code}</span>
                  )}
                </div>
              </div>
              <div className="text-right shrink-0">
                {r.amount && (
                  <p className="text-sm font-semibold text-gray-900 dark:text-white">
                    {r.currency_code} {r.amount.toLocaleString('pt-BR', { minimumFractionDigits: 2 })}
                  </p>
                )}
                <div className="flex items-center gap-1 mt-1 justify-end">
                  {r.is_scheduled_charge && !r.already_charged && (
                    <button
                      onClick={() => handleMarkCharged(r.id)}
                      title="Marcar como cobrado"
                      className="p-1 text-emerald-500 hover:text-emerald-700 hover:bg-emerald-50 dark:hover:bg-emerald-900/20 rounded"
                    >
                      <Check size={12} />
                    </button>
                  )}
                  <button
                    onClick={() => { setEditing(r); setShowForm(false) }}
                    className="p-1 text-gray-400 hover:text-primary-600 rounded"
                  >
                    ✏️
                  </button>
                  <button
                    onClick={() => handleDelete(r.id)}
                    className="p-1 text-gray-400 hover:text-red-500 rounded"
                  >
                    <Trash2 size={12} />
                  </button>
                </div>
              </div>
            </div>
          ))}
        </div>
      )}
    </div>
  )
}
