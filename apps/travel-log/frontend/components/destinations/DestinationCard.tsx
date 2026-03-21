'use client'

import { useState } from 'react'
import { Trash2, Edit2, MapPin, Bed, Calendar, Activity } from 'lucide-react'
import { deleteDestination } from '@/lib/api'
import { formatDateRange, getStatusColor, getStatusDot } from '@/lib/utils'
import { cn } from '@/lib/utils'
import type { Destination } from '@/lib/types'

const TRANSPORT_ICONS: Record<string, string> = {
  flight: '✈️', train: '🚆', bus: '🚌', car: '🚗', ferry: '⛴️', other: '🚶',
}

interface DestinationCardProps {
  destination: Destination
  onEdit: () => void
  onDeleted: () => void
}

export default function DestinationCard({ destination: dest, onEdit, onDeleted }: DestinationCardProps) {
  const [deleting, setDeleting] = useState(false)

  const handleDelete = async () => {
    if (!confirm(`Remove ${dest.city} from this trip?`)) return
    setDeleting(true)
    try {
      await deleteDestination(dest.id)
      onDeleted()
    } catch {
      alert('Failed to delete destination')
      setDeleting(false)
    }
  }

  return (
    <div className="bg-white dark:bg-gray-900 rounded-xl border border-gray-200 dark:border-gray-800 p-4 group">
      <div className="flex items-start justify-between gap-2 mb-3">
        <div className="flex items-center gap-2 min-w-0">
          <div className={cn('w-2.5 h-2.5 rounded-full shrink-0', getStatusDot(dest.status))} />
          <div className="min-w-0">
            <h3 className="font-semibold text-gray-900 dark:text-white truncate">
              {dest.city}
            </h3>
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

      <div className="space-y-1.5 text-xs text-gray-500 dark:text-gray-400">
        <div className="flex items-center gap-1.5">
          <Calendar size={11} />
          {formatDateRange(dest.arrival_date, dest.departure_date)}
        </div>
        {dest.accommodation_name && (
          <div className="flex items-center gap-1.5">
            <Bed size={11} />
            {dest.accommodation_name}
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
      <div className="flex gap-3 mt-3 opacity-0 group-hover:opacity-100 transition-opacity">
        <button
          onClick={onEdit}
          className="flex items-center gap-1 text-xs text-primary-600 dark:text-primary-400 hover:underline"
        >
          <Edit2 size={11} /> Edit
        </button>
        <button
          onClick={handleDelete}
          disabled={deleting}
          className="flex items-center gap-1 text-xs text-red-500 hover:underline"
        >
          <Trash2 size={11} /> {deleting ? 'Removing…' : 'Remove'}
        </button>
      </div>
    </div>
  )
}
