'use client'

import { useState } from 'react'
import { Trash2, Edit2, ExternalLink } from 'lucide-react'
import { deleteReservation } from '@/lib/api'
import type { Reservation } from '@/lib/types'
import ConfirmDeleteModal from '@/components/ui/ConfirmDeleteModal'

const TYPE_ICONS: Record<string, string> = {
  flight:    '✈️',
  hotel:     '🏨',
  transport: '🚆',
  ticket:    '🎟️',
  other:     '📌',
}

const STATUS_STYLES: Record<string, string> = {
  BOOKED:    'bg-emerald-100 dark:bg-emerald-900/30 text-emerald-700 dark:text-emerald-300',
  PENDING:   'bg-amber-100 dark:bg-amber-900/30 text-amber-700 dark:text-amber-300',
  REQUIRED:  'bg-red-100 dark:bg-red-900/30 text-red-700 dark:text-red-300',
  CANCELLED: 'bg-gray-100 dark:bg-gray-800 text-gray-500 dark:text-gray-400',
}

interface Props {
  reservation: Reservation
  onEdit: () => void
  onDeleted: () => void
}

export default function ReservationCard({ reservation: r, onEdit, onDeleted }: Props) {
  const [deleting, setDeleting] = useState(false)
  const [confirmOpen, setConfirmOpen] = useState(false)

  const handleDelete = async () => {
    setDeleting(true)
    try {
      await deleteReservation(r.id)
      setConfirmOpen(false)
      onDeleted()
    } catch {
      alert('Falha ao deletar reserva')
      setDeleting(false)
    }
  }

  const timeStr = r.time ? r.time.slice(0, 5) : null

  return (
    <div className="bg-white dark:bg-gray-900 rounded-xl border border-gray-200 dark:border-gray-800 p-4">
      {/* Header row */}
      <div className="flex items-start justify-between gap-2 mb-2">
        <div className="flex items-center gap-2 min-w-0">
          <span className="text-xl shrink-0">{TYPE_ICONS[r.type] ?? '📌'}</span>
          <div className="min-w-0">
            <h3 className="font-semibold text-gray-900 dark:text-white truncate">{r.name}</h3>
            {r.location && (
              <p className="text-xs text-gray-500 dark:text-gray-400">{r.location}</p>
            )}
          </div>
        </div>
        <span className={`shrink-0 text-xs font-medium px-2 py-0.5 rounded-full ${STATUS_STYLES[r.status] ?? STATUS_STYLES.PENDING}`}>
          {r.status}
        </span>
      </div>

      {/* Date / time */}
      <p className="text-xs text-gray-500 dark:text-gray-400 mb-2">
        📅 {r.date}{timeStr ? ` · ${timeStr}` : ''}
      </p>

      {/* Details grid */}
      <div className="space-y-1 text-xs text-gray-500 dark:text-gray-400">
        {r.confirmation_code && (
          <p>🔑 <span className="font-mono text-gray-700 dark:text-gray-300">{r.confirmation_code}</span></p>
        )}
        {r.amount != null && r.currency_code && (
          <p>💳 {r.currency_code} {Number(r.amount).toLocaleString('en-US', { minimumFractionDigits: 2 })}</p>
        )}
        {r.card_charge_date && (
          <p>🗓 Charge date: {r.card_charge_date}</p>
        )}
        {r.address && (
          <p>📍 {r.address}</p>
        )}
        {r.notes && (
          <p className="italic">📝 {r.notes}</p>
        )}
      </div>

      {/* Footer actions */}
      <div className="flex items-center justify-between mt-3 pt-2 border-t border-gray-100 dark:border-gray-800">
        <div className="flex gap-3">
          <button onClick={onEdit}
            className="flex items-center gap-1 text-xs text-primary-600 dark:text-primary-400 hover:underline">
            <Edit2 size={11} /> Edit
          </button>
          <button onClick={() => setConfirmOpen(true)} disabled={deleting}
            className="flex items-center gap-1 text-xs text-red-500 hover:underline disabled:opacity-50">
            <Trash2 size={11} /> {deleting ? 'Deletando…' : 'Deletar'}
          </button>
        </div>
        {r.url && (
          <a href={r.url} target="_blank" rel="noopener noreferrer"
            className="flex items-center gap-1 text-xs text-gray-400 hover:text-primary-600">
            <ExternalLink size={11} /> Booking
          </a>
        )}
      </div>

      <ConfirmDeleteModal
        open={confirmOpen}
        title={`Deletar reserva "${r.name}"?`}
        description={r.confirmation_code ? `Código de confirmação: ${r.confirmation_code}` : undefined}
        confirmLabel="Sim, deletar reserva"
        loading={deleting}
        onConfirm={handleDelete}
        onCancel={() => setConfirmOpen(false)}
      />
    </div>
  )
}
