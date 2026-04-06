'use client'

import Link from 'next/link'
import { useState } from 'react'
import { Trash2, Calendar, Settings } from 'lucide-react'
import { deleteTrip } from '@/lib/api'
import { formatDateRange, progressColor } from '@/lib/utils'
import type { Trip } from '@/lib/types'
import ConfirmDeleteModal from '@/components/ui/ConfirmDeleteModal'
import { EditableBudget } from '@/components/ui/EditableBudget'
import { TripEditModal } from '@/components/forms/TripEditModal'

interface TripCardProps {
  trip: Trip
  spent?: number
  onDeleted?: () => void
}

export default function TripCard({ trip: initialTrip, spent = 0, onDeleted }: TripCardProps) {
  const [trip, setTrip] = useState<Trip>(initialTrip)
  const [deleting, setDeleting] = useState(false)
  const [confirmOpen, setConfirmOpen] = useState(false)
  const [editOpen, setEditOpen] = useState(false)
  const pct = Math.min((spent / trip.total_budget) * 100, 100)

  const handleDelete = async () => {
    setDeleting(true)
    try {
      await deleteTrip(trip.id)
      setConfirmOpen(false)
      onDeleted?.()
    } catch {
      alert('Falha ao deletar a viagem')
      setDeleting(false)
    }
  }

  return (
    <>
      <div className="group bg-white dark:bg-gray-900 rounded-xl border border-gray-200 dark:border-gray-800 hover:border-primary-300 dark:hover:border-primary-700 transition-colors overflow-hidden">
        <Link href={`/trips/${trip.id}`} className="block p-5">
          <div className="flex items-start justify-between gap-2 mb-3">
            <div className="min-w-0">
              <h3 className="font-semibold text-gray-900 dark:text-white truncate">{trip.name}</h3>
              {trip.description && (
                <p className="text-xs text-gray-500 dark:text-gray-400 mt-0.5 line-clamp-1">
                  {trip.description}
                </p>
              )}
            </div>
            <span className="shrink-0 text-xs font-medium px-2 py-1 bg-gray-100 dark:bg-gray-800 text-gray-600 dark:text-gray-300 rounded-full">
              {trip.base_currency_code}
            </span>
          </div>

          <div className="flex items-center gap-1.5 text-xs text-gray-500 dark:text-gray-400 mb-4">
            <Calendar size={12} />
            {formatDateRange(trip.start_date, trip.end_date)}
          </div>

          {/* Budget progress */}
          <div className="space-y-1.5">
            <div className="flex justify-between text-xs">
              <span className="text-gray-500 dark:text-gray-400">
                Spent: {trip.base_currency_code} {spent.toLocaleString()}
              </span>
              <span className="font-medium text-gray-700 dark:text-gray-300">
                Budget: {trip.base_currency_code} {trip.total_budget.toLocaleString()}
              </span>
            </div>
            <div className="h-1.5 bg-gray-100 dark:bg-gray-800 rounded-full overflow-hidden">
              <div
                className={`h-full rounded-full transition-all ${progressColor(pct)}`}
                style={{ width: `${pct}%` }}
              />
            </div>
            <p className="text-xs text-gray-400 dark:text-gray-500 text-right">{pct.toFixed(1)}% used</p>
          </div>
        </Link>

        {/* Actions */}
        <div className="px-5 pb-4 flex items-center justify-between">
          <div className="flex items-center gap-3">
            <button
              onClick={(e) => { e.preventDefault(); setEditOpen(true) }}
              className="flex items-center gap-1 text-xs text-blue-500 hover:text-blue-700 dark:hover:text-blue-300 font-medium transition-colors"
            >
              <Settings size={12} />
              Editar
            </button>
            <button
              onClick={(e) => { e.preventDefault(); setConfirmOpen(true) }}
              disabled={deleting}
              className="text-xs text-red-500 hover:text-red-700 flex items-center gap-1"
            >
              <Trash2 size={12} />
              {deleting ? 'Deletando…' : 'Deletar'}
            </button>
          </div>

          {/* Inline budget edit */}
          <div onClick={e => e.preventDefault()}>
            <EditableBudget
              trip={trip}
              onUpdated={setTrip}
            />
          </div>
        </div>
      </div>

      <ConfirmDeleteModal
        open={confirmOpen}
        title={`Deletar viagem "${trip.name}"?`}
        description="Todos os destinos, despesas, reservas e planos diários serão removidos permanentemente."
        confirmLabel="Sim, deletar viagem"
        loading={deleting}
        onConfirm={handleDelete}
        onCancel={() => setConfirmOpen(false)}
      />

      <TripEditModal
        trip={trip}
        open={editOpen}
        onClose={() => setEditOpen(false)}
        onUpdated={setTrip}
      />
    </>
  )
}
