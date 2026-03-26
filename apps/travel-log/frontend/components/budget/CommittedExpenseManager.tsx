'use client'

import { useState, useEffect } from 'react'
import { CreditCard, Check, Trash2, PlusCircle, ChevronDown, ChevronUp, AlertTriangle } from 'lucide-react'
import ConfirmDeleteModal from '@/components/ui/ConfirmDeleteModal'
import {
  getCommittedExpenses,
  createCommittedExpense,
  deleteCommittedExpense,
  markCommittedExpenseCharged,
} from '@/lib/api'
import type { CommittedExpense } from '@/lib/types'

const CATEGORIES = ['hotel', 'flight', 'transport', 'activity', 'other'] as const
const CATEGORY_ICONS: Record<string, string> = {
  hotel: '🏨',
  flight: '✈️',
  transport: '🚆',
  activity: '🎫',
  other: '📌',
}

interface Props {
  tripId: string
  totalBudget: number
  baseCurrency: string
}

const emptyForm = {
  name: '',
  category: 'hotel',
  amount: '',
  currency_code: 'EUR',
  due_date: '',
  destination: '',
  confirmation_code: '',
  payment_method: 'wise',
  notes: '',
  status: 'pending',
}

export default function CommittedExpenseManager({ tripId, totalBudget, baseCurrency }: Props) {
  const [items, setItems] = useState<CommittedExpense[]>([])
  const [loading, setLoading] = useState(true)
  const [showForm, setShowForm] = useState(false)
  const [form, setForm] = useState(emptyForm)
  const [saving, setSaving] = useState(false)
  const [showCharged, setShowCharged] = useState(false)
  const [confirmItem, setConfirmItem] = useState<CommittedExpense | null>(null)
  const [deleting, setDeleting] = useState(false)

  const load = async () => {
    try {
      const data = await getCommittedExpenses(tripId)
      setItems(data)
    } catch { /* ignore */ } finally {
      setLoading(false)
    }
  }

  useEffect(() => { load() }, [tripId])

  const pending = items.filter(i => i.status === 'pending')
  const charged = items.filter(i => i.status === 'charged')

  const totalPending = pending.reduce((s, i) => s + (i.amount_in_base ?? i.amount), 0)
  const totalCharged = charged.reduce((s, i) => s + (i.amount_in_base ?? i.amount), 0)
  const available = totalBudget - totalPending - totalCharged

  const availableColor =
    available > 1500 ? 'text-emerald-600 dark:text-emerald-400' :
    available > 800  ? 'text-amber-600 dark:text-amber-400' :
                       'text-red-600 dark:text-red-400'

  const handleMarkCharged = async (id: string) => {
    try {
      const updated = await markCommittedExpenseCharged(id)
      setItems(prev => prev.map(i => i.id === id ? updated : i))
    } catch { alert('Failed to mark as charged') }
  }

  const handleDelete = async () => {
    if (!confirmItem) return
    setDeleting(true)
    try {
      await deleteCommittedExpense(confirmItem.id)
      setItems(prev => prev.filter(i => i.id !== confirmItem.id))
      setConfirmItem(null)
    } catch {
      alert('Falha ao deletar')
    } finally {
      setDeleting(false)
    }
  }

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault()
    setSaving(true)
    try {
      const amount = parseFloat(form.amount)
      const created = await createCommittedExpense(tripId, {
        ...form,
        amount,
        amount_in_base: amount,
        status: form.status as 'pending' | 'charged' | 'cancelled',
        due_date: form.due_date || undefined,
        destination: form.destination || undefined,
        confirmation_code: form.confirmation_code || undefined,
        notes: form.notes || undefined,
      })
      setItems(prev => [...prev, created].sort((a, b) => a.due_date.localeCompare(b.due_date)))
      setForm(emptyForm)
      setShowForm(false)
    } catch (err) {
      alert(err instanceof Error ? err.message : 'Failed to save')
    } finally {
      setSaving(false)
    }
  }

  const set = (k: keyof typeof form) =>
    (e: React.ChangeEvent<HTMLInputElement | HTMLSelectElement | HTMLTextAreaElement>) =>
      setForm(prev => ({ ...prev, [k]: e.target.value }))

  const inputCls = "w-full px-3 py-2 rounded-lg border border-gray-300 dark:border-gray-700 bg-white dark:bg-gray-800 text-sm focus:ring-2 focus:ring-primary-500 focus:outline-none"

  if (loading) return null

  return (
    <>
    <ConfirmDeleteModal
      open={!!confirmItem}
      title="Remover despesa comprometida?"
      description={confirmItem ? `${confirmItem.name}${confirmItem.destination ? ` — ${confirmItem.destination}` : ''} · ${confirmItem.currency_code} ${confirmItem.amount.toFixed(2)}` : undefined}
      confirmLabel="Sim, remover"
      loading={deleting}
      onConfirm={handleDelete}
      onCancel={() => setConfirmItem(null)}
    />
    <div className="bg-white dark:bg-gray-900 rounded-xl border border-gray-200 dark:border-gray-800 overflow-hidden">
      {/* Header */}
      <div className="px-4 py-3 border-b border-gray-100 dark:border-gray-800 flex items-center justify-between">
        <div className="flex items-center gap-2">
          <CreditCard size={16} className="text-blue-600 dark:text-blue-400" />
          <h2 className="text-sm font-semibold text-gray-900 dark:text-white">💳 Wise Card — Scheduled Charges</h2>
        </div>
        <button
          onClick={() => setShowForm(v => !v)}
          className="flex items-center gap-1 text-xs text-primary-600 dark:text-primary-400 hover:underline"
        >
          <PlusCircle size={13} /> Add
        </button>
      </div>

      {/* Summary */}
      <div className="px-4 py-3 bg-gray-50 dark:bg-gray-800/50 border-b border-gray-100 dark:border-gray-800 space-y-1.5">
        <div className="grid grid-cols-3 gap-3 text-center">
          <div>
            <p className="text-xs text-gray-500 dark:text-gray-400">Cobranças pendentes</p>
            <p className="text-sm font-bold text-amber-600 dark:text-amber-400">
              {baseCurrency} {totalPending.toLocaleString('pt-BR', { minimumFractionDigits: 2 })}
            </p>
          </div>
          <div>
            <p className="text-xs text-gray-500 dark:text-gray-400">Já cobrado</p>
            <p className="text-sm font-bold text-gray-500 dark:text-gray-400">
              {baseCurrency} {totalCharged.toLocaleString('pt-BR', { minimumFractionDigits: 2 })}
            </p>
          </div>
          <div>
            <p className="text-xs text-gray-500 dark:text-gray-400">Disponível no final</p>
            <p className={`text-sm font-bold ${availableColor}`}>
              {baseCurrency} {available.toLocaleString('pt-BR', { minimumFractionDigits: 2 })}
            </p>
          </div>
        </div>

        {/* Color warning */}
        {available < 800 && (
          <div className="flex items-center gap-1.5 text-xs text-red-600 dark:text-red-400 bg-red-50 dark:bg-red-900/20 rounded-lg px-2.5 py-1.5">
            <AlertTriangle size={11} /> Available budget after charges is critically low!
          </div>
        )}
      </div>

      {/* Strategy tip — computed from live data */}
      <div className="px-4 py-2.5 bg-blue-50 dark:bg-blue-900/20 border-b border-gray-100 dark:border-gray-800">
        <p className="text-xs text-blue-700 dark:text-blue-300">
          💡 <strong>Estratégia:</strong>{' '}
          {pending.length === 0
            ? 'Nenhuma cobrança programada. Saldo disponível intacto.'
            : available < 0
            ? `Atenção: cobranças programadas excedem o orçamento em ${baseCurrency} ${Math.abs(available).toFixed(2)}. Revise suas reservas.`
            : available < totalPending * 0.2
            ? `Saldo apertado. Mantenha ${baseCurrency} ${totalPending.toFixed(2)} reservado no cartão até os débitos.`
            : `Você tem ${baseCurrency} ${totalPending.toFixed(2)} comprometido em cobranças futuras. Mantenha esse valor reservado no cartão até as datas de débito.`
          }
        </p>
      </div>

      {/* Add form */}
      {showForm && (
        <form onSubmit={handleSubmit} className="px-4 py-3 border-b border-gray-100 dark:border-gray-800 space-y-3 bg-gray-50 dark:bg-gray-800/30">
          <div className="grid grid-cols-2 gap-3">
            <div>
              <label className="block text-xs font-medium text-gray-600 dark:text-gray-400 mb-1">Category</label>
              <select value={form.category} onChange={set('category')} className={inputCls}>
                {CATEGORIES.map(c => <option key={c} value={c}>{CATEGORY_ICONS[c]} {c}</option>)}
              </select>
            </div>
            <div>
              <label className="block text-xs font-medium text-gray-600 dark:text-gray-400 mb-1">Status</label>
              <select value={form.status} onChange={set('status')} className={inputCls}>
                <option value="pending">Pending</option>
                <option value="charged">Charged</option>
              </select>
            </div>
          </div>
          <div>
            <label className="block text-xs font-medium text-gray-600 dark:text-gray-400 mb-1">Name *</label>
            <input required type="text" value={form.name} onChange={set('name')} placeholder="e.g. The Bridge Hotel" className={inputCls} />
          </div>
          <div className="grid grid-cols-3 gap-3">
            <div>
              <label className="block text-xs font-medium text-gray-600 dark:text-gray-400 mb-1">Amount *</label>
              <input required type="number" step="0.01" min="0" value={form.amount} onChange={set('amount')} placeholder="0.00" className={inputCls} />
            </div>
            <div>
              <label className="block text-xs font-medium text-gray-600 dark:text-gray-400 mb-1">Currency</label>
              <input type="text" value={form.currency_code} onChange={set('currency_code')} placeholder="EUR" className={inputCls} />
            </div>
            <div>
              <label className="block text-xs font-medium text-gray-600 dark:text-gray-400 mb-1">Due date *</label>
              <input required type="date" value={form.due_date} onChange={set('due_date')} className={inputCls} />
            </div>
          </div>
          <div className="grid grid-cols-2 gap-3">
            <div>
              <label className="block text-xs font-medium text-gray-600 dark:text-gray-400 mb-1">Destination</label>
              <input type="text" value={form.destination} onChange={set('destination')} placeholder="City name" className={inputCls} />
            </div>
            <div>
              <label className="block text-xs font-medium text-gray-600 dark:text-gray-400 mb-1">Confirmation</label>
              <input type="text" value={form.confirmation_code} onChange={set('confirmation_code')} placeholder="Booking code" className={inputCls} />
            </div>
          </div>
          <div className="flex gap-2 pt-1">
            <button type="submit" disabled={saving}
              className="flex-1 py-2 bg-primary-600 text-white text-sm rounded-lg hover:bg-primary-700 disabled:opacity-60 font-medium">
              {saving ? 'Saving…' : 'Add Expense'}
            </button>
            <button type="button" onClick={() => { setShowForm(false); setForm(emptyForm) }}
              className="px-4 py-2 border border-gray-300 dark:border-gray-700 text-sm rounded-lg hover:bg-gray-50 dark:hover:bg-gray-800">
              Cancel
            </button>
          </div>
        </form>
      )}

      {/* Pending items */}
      <div className="divide-y divide-gray-100 dark:divide-gray-800">
        {pending.length === 0 ? (
          <p className="px-4 py-3 text-xs text-gray-400 italic">No pending charges.</p>
        ) : (
          pending.map(item => (
            <CommittedItem
              key={item.id}
              item={item}
              baseCurrency={baseCurrency}
              onMarkCharged={handleMarkCharged}
              onDelete={setConfirmItem}
            />
          ))
        )}
      </div>

      {/* Charged items (collapsible) */}
      {charged.length > 0 && (
        <div className="border-t border-gray-100 dark:border-gray-800">
          <button
            onClick={() => setShowCharged(v => !v)}
            className="w-full flex items-center justify-between px-4 py-2.5 text-xs text-gray-500 dark:text-gray-400 hover:bg-gray-50 dark:hover:bg-gray-800/50"
          >
            <span>✅ Already charged ({charged.length})</span>
            {showCharged ? <ChevronUp size={14} /> : <ChevronDown size={14} />}
          </button>
          {showCharged && (
            <div className="divide-y divide-gray-100 dark:divide-gray-800 opacity-70">
              {charged.map(item => (
                <CommittedItem
                  key={item.id}
                  item={item}
                  baseCurrency={baseCurrency}
                  onMarkCharged={handleMarkCharged}
                  onDelete={setConfirmItem}
                />
              ))}
            </div>
          )}
        </div>
      )}
    </div>
    </>
  )
}

function CommittedItem({
  item,
  baseCurrency,
  onMarkCharged,
  onDelete,
}: {
  item: CommittedExpense
  baseCurrency: string
  onMarkCharged: (id: string) => void
  onDelete: (item: CommittedExpense) => void
}) {
  const icon = CATEGORY_ICONS[item.category] ?? '📌'
  const isPending = item.status === 'pending'

  return (
    <div className="flex items-center gap-3 px-4 py-3">
      <span className="text-base shrink-0">{icon}</span>
      <div className="flex-1 min-w-0">
        <div className="flex items-baseline gap-2 flex-wrap">
          <span className="text-sm font-medium text-gray-900 dark:text-white truncate">{item.name}</span>
          {item.destination && (
            <span className="text-xs text-gray-400">{item.destination}</span>
          )}
        </div>
        <div className="flex items-center gap-2 mt-0.5 flex-wrap">
          <span className="text-xs text-gray-400">
            📅 {new Date(item.due_date + 'T00:00:00').toLocaleDateString('pt-BR', { day: 'numeric', month: 'short' })}
          </span>
          <span className="text-xs px-1.5 py-0.5 rounded-full bg-blue-100 dark:bg-blue-900/30 text-blue-700 dark:text-blue-300">
            💳 Wise
          </span>
          {item.confirmation_code && (
            <span className="text-xs text-gray-400 font-mono">{item.confirmation_code}</span>
          )}
        </div>
      </div>
      <div className="text-right shrink-0">
        <p className="text-sm font-semibold text-gray-900 dark:text-white">
          {item.currency_code} {item.amount.toLocaleString('pt-BR', { minimumFractionDigits: 2 })}
        </p>
        <div className="flex items-center gap-1 mt-1 justify-end">
          {isPending && (
            <button
              onClick={() => onMarkCharged(item.id)}
              title="Mark as charged"
              className="p-1 text-emerald-500 hover:text-emerald-700 hover:bg-emerald-50 dark:hover:bg-emerald-900/20 rounded"
            >
              <Check size={12} />
            </button>
          )}
          <button
            onClick={() => onDelete(item)}
            title="Remover"
            className="p-1 text-gray-300 hover:text-red-500 hover:bg-red-50 dark:hover:bg-red-900/20 rounded"
          >
            <Trash2 size={12} />
          </button>
        </div>
      </div>
    </div>
  )
}
