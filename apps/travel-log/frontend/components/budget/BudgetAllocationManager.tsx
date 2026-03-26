'use client'

import { useState, useEffect } from 'react'
import { useRouter } from 'next/navigation'
import { Plus, Pencil, Trash2, Check, X } from 'lucide-react'
import { getCurrencies, createTripBudget, updateTripBudget, deleteTripBudget } from '@/lib/api'
import { progressColor } from '@/lib/utils'
import type { BudgetAllocationSummary, Currency } from '@/lib/types'

interface Props {
  tripId: string
  allocations: BudgetAllocationSummary[]
}

export default function BudgetAllocationManager({ tripId, allocations }: Props) {
  const router = useRouter()
  const [currencies, setCurrencies] = useState<Currency[]>([])
  const [adding, setAdding] = useState(false)
  const [editingCode, setEditingCode] = useState<string | null>(null)
  const [newCode, setNewCode] = useState('')
  const [newAmount, setNewAmount] = useState('')
  const [editAmount, setEditAmount] = useState('')
  const [saving, setSaving] = useState(false)
  const [error, setError] = useState('')

  useEffect(() => {
    getCurrencies().then(setCurrencies).catch(() => {})
  }, [])

  const allocatedCodes = new Set(allocations.map(a => a.currency_code))
  const availableCurrencies = currencies.filter(c => !allocatedCodes.has(c.code))

  const handleAdd = async () => {
    if (!newCode || !newAmount) return
    setSaving(true)
    setError('')
    try {
      await createTripBudget(tripId, { currency_code: newCode, amount: parseFloat(newAmount) })
      setAdding(false)
      setNewCode('')
      setNewAmount('')
      router.refresh()
    } catch (err: unknown) {
      setError(err instanceof Error ? err.message : 'Failed to add budget')
    } finally {
      setSaving(false)
    }
  }

  const handleUpdate = async (code: string) => {
    if (!editAmount) return
    setSaving(true)
    setError('')
    try {
      await updateTripBudget(tripId, code, parseFloat(editAmount))
      setEditingCode(null)
      setEditAmount('')
      router.refresh()
    } catch (err: unknown) {
      setError(err instanceof Error ? err.message : 'Failed to update budget')
    } finally {
      setSaving(false)
    }
  }

  const handleDelete = async (code: string) => {
    setSaving(true)
    setError('')
    try {
      await deleteTripBudget(tripId, code)
      router.refresh()
    } catch (err: unknown) {
      setError(err instanceof Error ? err.message : 'Failed to delete budget')
    } finally {
      setSaving(false)
    }
  }

  const startEdit = (alloc: BudgetAllocationSummary) => {
    setEditingCode(alloc.currency_code)
    setEditAmount(alloc.allocated.toString())
    setAdding(false)
  }

  return (
    <div className="bg-white dark:bg-gray-900 rounded-xl border border-gray-200 dark:border-gray-800 p-4">
      <div className="flex items-center justify-between mb-3">
        <h2 className="text-sm font-semibold text-gray-700 dark:text-gray-300 uppercase tracking-wide">
          Budget Allocations
        </h2>
        {!adding && availableCurrencies.length > 0 && (
          <button
            onClick={() => { setAdding(true); setEditingCode(null) }}
            className="inline-flex items-center gap-1 text-xs text-primary-600 dark:text-primary-400 hover:underline"
          >
            <Plus size={12} /> + Adicionar moeda
          </button>
        )}
      </div>

      {error && (
        <p className="text-xs text-red-600 dark:text-red-400 mb-2">{error}</p>
      )}

      {allocations.length === 0 && !adding && (
        <p className="text-xs text-gray-400 dark:text-gray-500 italic">
          No budget allocations yet. Add a per-currency budget to track spending limits.
        </p>
      )}

      <div className="space-y-3">
        {allocations.map(alloc => {
          const pct = Math.min(alloc.percent_spent, 100)
          const isEditing = editingCode === alloc.currency_code

          return (
            <div key={alloc.currency_code}>
              <div className="flex items-center justify-between mb-1">
                <div className="flex items-center gap-1.5">
                  <span className="text-sm font-medium text-gray-900 dark:text-white">
                    {alloc.currency_code}
                  </span>
                  <span className="text-xs text-gray-400">{alloc.symbol}</span>
                </div>

                {isEditing ? (
                  <div className="flex items-center gap-1">
                    <input
                      type="number"
                      min="0"
                      step="0.01"
                      value={editAmount}
                      onChange={e => setEditAmount(e.target.value)}
                      className="w-24 px-2 py-0.5 text-xs rounded border border-gray-300 dark:border-gray-600 bg-white dark:bg-gray-800 text-gray-900 dark:text-white focus:outline-none focus:ring-1 focus:ring-primary-500"
                    />
                    <button
                      onClick={() => handleUpdate(alloc.currency_code)}
                      disabled={saving}
                      className="p-0.5 text-emerald-600 hover:text-emerald-700 disabled:opacity-50"
                    >
                      <Check size={14} />
                    </button>
                    <button
                      onClick={() => { setEditingCode(null); setEditAmount('') }}
                      className="p-0.5 text-gray-400 hover:text-gray-600"
                    >
                      <X size={14} />
                    </button>
                  </div>
                ) : (
                  <div className="flex items-center gap-2">
                    <div className="text-right">
                      <span className={`text-xs font-medium ${alloc.remaining >= 0 ? 'text-emerald-600 dark:text-emerald-400' : 'text-red-600 dark:text-red-400'}`}>
                        {alloc.symbol} {alloc.remaining.toLocaleString('pt-BR', { minimumFractionDigits: 2 })} disponível
                      </span>
                      <span className="text-xs text-gray-400 ml-1">
                        / {alloc.symbol} {alloc.allocated.toLocaleString('pt-BR', { minimumFractionDigits: 2 })}
                      </span>
                    </div>
                    <button
                      onClick={() => startEdit(alloc)}
                      className="p-0.5 text-gray-400 hover:text-gray-600 dark:hover:text-gray-200"
                    >
                      <Pencil size={12} />
                    </button>
                    <button
                      onClick={() => handleDelete(alloc.currency_code)}
                      disabled={saving}
                      className="p-0.5 text-gray-400 hover:text-red-600 disabled:opacity-50"
                    >
                      <Trash2 size={12} />
                    </button>
                  </div>
                )}
              </div>

              <div className="h-1.5 bg-gray-100 dark:bg-gray-800 rounded-full overflow-hidden">
                <div
                  className={`h-full rounded-full ${progressColor(pct)}`}
                  style={{ width: `${pct}%` }}
                />
              </div>
              <div className="flex justify-between mt-0.5">
                <span className="text-xs text-gray-400">
                  {alloc.symbol} {alloc.spent.toLocaleString('pt-BR', { minimumFractionDigits: 2 })} gasto
                </span>
                <span className="text-xs text-gray-400">{pct.toFixed(1)}%</span>
              </div>
            </div>
          )
        })}

        {adding && (
          <div className="pt-2 border-t border-gray-100 dark:border-gray-800">
            <div className="flex items-center gap-2">
              <select
                value={newCode}
                onChange={e => setNewCode(e.target.value)}
                className="flex-1 px-2 py-1.5 text-xs rounded border border-gray-300 dark:border-gray-600 bg-white dark:bg-gray-800 text-gray-900 dark:text-white focus:outline-none focus:ring-1 focus:ring-primary-500"
              >
                <option value="">Moeda…</option>
                {availableCurrencies.map(c => (
                  <option key={c.code} value={c.code}>
                    {c.code} — {c.name}
                  </option>
                ))}
              </select>
              <input
                type="number"
                min="0"
                step="0.01"
                value={newAmount}
                onChange={e => setNewAmount(e.target.value)}
                placeholder="Valor"
                className="w-28 px-2 py-1.5 text-xs rounded border border-gray-300 dark:border-gray-600 bg-white dark:bg-gray-800 text-gray-900 dark:text-white focus:outline-none focus:ring-1 focus:ring-primary-500"
              />
              <button
                onClick={handleAdd}
                disabled={saving || !newCode || !newAmount}
                className="p-1.5 bg-primary-600 text-white rounded hover:bg-primary-700 disabled:opacity-50"
              >
                <Check size={13} />
              </button>
              <button
                onClick={() => { setAdding(false); setNewCode(''); setNewAmount('') }}
                className="p-1.5 text-gray-400 hover:text-gray-600 border border-gray-200 dark:border-gray-700 rounded"
              >
                <X size={13} />
              </button>
            </div>
          </div>
        )}
      </div>
    </div>
  )
}
