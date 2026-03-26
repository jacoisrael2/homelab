'use client'

import { useState } from 'react'
import Link from 'next/link'
import { Trash2, Edit2, Calendar, Activity, ChevronDown, ChevronUp, ExternalLink, MapPin } from 'lucide-react'
import { deleteDestination } from '@/lib/api'
import { formatDateRange, getStatusColor, getStatusDot } from '@/lib/utils'
import { cn } from '@/lib/utils'
import type { Destination } from '@/lib/types'
import ConfirmDeleteModal from '@/components/ui/ConfirmDeleteModal'

const TRANSPORT_ICONS: Record<string, string> = {
  flight: '✈️', train: '🚆', bus: '🚌', car: '🚗', ferry: '⛴️', other: '🚶',
}

interface DestinationCardProps {
  destination: Destination
  tripId: string
  onEdit: () => void
  onDeleted: () => void
}

export default function DestinationCard({ destination: dest, tripId, onEdit, onDeleted }: DestinationCardProps) {
  const [deleting, setDeleting] = useState(false)
  const [confirmOpen, setConfirmOpen] = useState(false)
  const [expanded, setExpanded] = useState(false)

  const hasAccom = !!(
    dest.accommodation_name ||
    dest.accommodation_checkin_date ||
    dest.accommodation_confirmation ||
    dest.accommodation_url
  )

  const handleDelete = async () => {
    setDeleting(true)
    try {
      await deleteDestination(dest.id)
      setConfirmOpen(false)
      onDeleted()
    } catch {
      alert('Falha ao remover destino')
      setDeleting(false)
    }
  }

  return (
    <div className="bg-white dark:bg-gray-900 rounded-xl border border-gray-200 dark:border-gray-800 overflow-hidden">
      <div className="p-4">
        {/* Header */}
        <div className="flex items-start justify-between gap-2 mb-3">
          <div className="flex items-center gap-2 min-w-0">
            <div className={cn('w-2.5 h-2.5 rounded-full shrink-0', getStatusDot(dest.status))} />
            <div className="min-w-0">
              <h3 className="font-semibold text-gray-900 dark:text-white truncate">{dest.city}</h3>
              <p className="text-xs text-gray-500 dark:text-gray-400">{dest.country}</p>
            </div>
          </div>
          <div className="flex items-center gap-2 shrink-0">
            <span className={cn('text-xs px-2 py-0.5 rounded-full font-medium', getStatusColor(dest.status))}>
              {dest.status}
            </span>
            {dest.transport_type && (
              <span title={dest.transport_type} className="text-base">
                {TRANSPORT_ICONS[dest.transport_type] ?? '🚶'}
              </span>
            )}
          </div>
        </div>

        {/* Summary */}
        <div className="space-y-1.5 text-xs text-gray-500 dark:text-gray-400">
          <div className="flex items-center gap-1.5">
            <Calendar size={11} />
            {formatDateRange(dest.arrival_date, dest.departure_date)}
          </div>
          {dest.accommodation_name && (
            <div className="flex items-center gap-1.5">
              🏨 <span>{dest.accommodation_name}</span>
            </div>
          )}
          {(dest.activities?.length ?? 0) > 0 && (
            <div className="flex items-center gap-1.5">
              <Activity size={11} />
              {dest.activities!.length} activit{dest.activities!.length === 1 ? 'y' : 'ies'}
            </div>
          )}
        </div>

        {/* Actions */}
        <div className="flex items-center justify-between mt-3">
          <div className="flex gap-3">
            <Link href={`/trips/${tripId}/destinations/${dest.id}`}
              className="flex items-center gap-1 text-xs text-primary-600 dark:text-primary-400 hover:underline">
              <MapPin size={11} /> Plans
            </Link>
            <button onClick={onEdit}
              className="flex items-center gap-1 text-xs text-gray-500 dark:text-gray-400 hover:underline">
              <Edit2 size={11} /> Edit
            </button>
            <button onClick={() => setConfirmOpen(true)} disabled={deleting}
              className="flex items-center gap-1 text-xs text-red-500 hover:underline disabled:opacity-50">
              <Trash2 size={11} /> {deleting ? 'Removendo…' : 'Remover'}
            </button>
          </div>
          {hasAccom && (
            <button
              onClick={() => setExpanded(v => !v)}
              className="flex items-center gap-1 text-xs text-gray-400 hover:text-gray-600 dark:hover:text-gray-200"
            >
              {expanded ? <><ChevronUp size={11} /> Less</> : <><ChevronDown size={11} /> Accommodation</>}
            </button>
          )}
        </div>
      </div>

      <ConfirmDeleteModal
        open={confirmOpen}
        title={`Remover ${dest.city} desta viagem?`}
        description="Todas as atividades e planos diários deste destino também serão removidos."
        confirmLabel="Sim, remover destino"
        loading={deleting}
        onConfirm={handleDelete}
        onCancel={() => setConfirmOpen(false)}
      />

      {/* Expanded accommodation details */}
      {expanded && hasAccom && (
        <div className="border-t border-gray-100 dark:border-gray-800 bg-gray-50 dark:bg-gray-800/40 px-4 py-3 space-y-2 text-xs text-gray-600 dark:text-gray-400">
          {dest.accommodation_name && (
            <p className="font-medium text-gray-800 dark:text-gray-200">🏨 {dest.accommodation_name}</p>
          )}
          {dest.accommodation_address && (
            <p>📍 {dest.accommodation_address}</p>
          )}
          {(dest.accommodation_checkin_date || dest.accommodation_checkin_time) && (
            <p>
              Check-in: <span className="text-gray-800 dark:text-gray-200 font-medium">
                {dest.accommodation_checkin_date ?? ''}
                {dest.accommodation_checkin_time ? ` · ${dest.accommodation_checkin_time}` : ''}
              </span>
            </p>
          )}
          {(dest.accommodation_checkout_date || dest.accommodation_checkout_time) && (
            <p>
              Check-out: <span className="text-gray-800 dark:text-gray-200 font-medium">
                {dest.accommodation_checkout_date ?? ''}
                {dest.accommodation_checkout_time ? ` · ${dest.accommodation_checkout_time}` : ''}
              </span>
            </p>
          )}
          {dest.accommodation_price != null && dest.accommodation_currency && (
            <p>💳 {dest.accommodation_currency} {Number(dest.accommodation_price).toLocaleString('pt-BR', { minimumFractionDigits: 2 })} / night</p>
          )}
          {dest.accommodation_confirmation && (
            <p>🔑 <span className="font-mono text-gray-700 dark:text-gray-300">{dest.accommodation_confirmation}</span></p>
          )}
          {dest.accommodation_url && (
            <a href={dest.accommodation_url} target="_blank" rel="noopener noreferrer"
              className="flex items-center gap-1 text-primary-600 dark:text-primary-400 hover:underline">
              <ExternalLink size={10} /> View booking
            </a>
          )}
        </div>
      )}
    </div>
  )
}
