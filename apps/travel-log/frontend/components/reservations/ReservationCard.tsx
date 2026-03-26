'use client'

import { useState } from 'react'
import { Trash2, Edit2, ExternalLink, Check } from 'lucide-react'
import { deleteReservation, markReservationCharged } from '@/lib/api'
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

const STATUS_LABELS: Record<string, string> = {
  BOOKED: 'Reservado', PENDING: 'Pendente', REQUIRED: 'Necessário', CANCELLED: 'Cancelado',
}

interface Props {
  reservation: Reservation
  onEdit: () => void
  onDeleted: () => void
  onUpdated?: (r: Reservation) => void
}

export default function ReservationCard({ reservation: r, onEdit, onDeleted, onUpdated }: Props) {
  const [deleting, setDeleting] = useState(false)
  const [confirmOpen, setConfirmOpen] = useState(false)
  const [charging, setCharging] = useState(false)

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

  const handleMarkCharged = async () => {
    setCharging(true)
    try {
      const updated = await markReservationCharged(r.id)
      onUpdated?.(updated)
    } catch { /* ignore */ } finally {
      setCharging(false)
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
        <div className="flex items-center gap-1 shrink-0 flex-wrap justify-end">
          <span className={`text-xs font-medium px-2 py-0.5 rounded-full ${STATUS_STYLES[r.status] ?? STATUS_STYLES.PENDING}`}>
            {STATUS_LABELS[r.status] ?? r.status}
          </span>
          {r.is_scheduled_charge && !r.already_charged && (
            <span className="text-xs font-medium px-2 py-0.5 rounded-full bg-blue-100 dark:bg-blue-900/30 text-blue-700 dark:text-blue-300">
              💳 Agendado
            </span>
          )}
          {r.already_charged && (
            <span className="text-xs font-medium px-2 py-0.5 rounded-full bg-gray-100 dark:bg-gray-800 text-gray-500 dark:text-gray-400">
              ✅ Cobrado
            </span>
          )}
        </div>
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
          <p>💳 {r.currency_code} {Number(r.amount).toLocaleString('pt-BR', { minimumFractionDigits: 2 })}</p>
        )}
        {r.card_charge_date && (
          <p>🗓 Débito previsto: {new Date(r.card_charge_date + 'T00:00:00').toLocaleDateString('pt-BR')}</p>
        )}
        {r.payment_method && (
          <p>💳 {r.payment_method}</p>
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
          {r.is_scheduled_charge && !r.already_charged && (
            <button onClick={handleMarkCharged} disabled={charging}
              className="flex items-center gap-1 text-xs text-emerald-600 dark:text-emerald-400 hover:underline disabled:opacity-50">
              <Check size={11} /> {charging ? 'Marcando…' : 'Marcar cobrado'}
            </button>
          )}
          <button onClick={onEdit}
            className="flex items-center gap-1 text-xs text-primary-600 dark:text-primary-400 hover:underline">
            <Edit2 size={11} /> Editar
          </button>
          <button onClick={() => setConfirmOpen(true)} disabled={deleting}
            className="flex items-center gap-1 text-xs text-red-500 hover:underline disabled:opacity-50">
            <Trash2 size={11} /> {deleting ? 'Removendo…' : 'Remover'}
          </button>
        </div>
        {r.url && (
          <a href={r.url} target="_blank" rel="noopener noreferrer"
            className="flex items-center gap-1 text-xs text-gray-400 hover:text-primary-600">
            <ExternalLink size={11} /> Ver reserva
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
