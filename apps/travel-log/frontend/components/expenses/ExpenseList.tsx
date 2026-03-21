'use client'

import { useState } from 'react'
import { Trash2, Edit2 } from 'lucide-react'
import { deleteExpense } from '@/lib/api'
import { formatDate } from '@/lib/utils'
import type { Expense } from '@/lib/types'

interface ExpenseListProps {
  expenses: Expense[]
  baseCurrency: string
  onEdit: (expense: Expense) => void
  onDeleted: () => void
}

export default function ExpenseList({ expenses, baseCurrency, onEdit, onDeleted }: ExpenseListProps) {
  const [deletingId, setDeletingId] = useState<string | null>(null)

  const handleDelete = async (id: string) => {
    if (!confirm('Delete this expense?')) return
    setDeletingId(id)
    try {
      await deleteExpense(id)
      onDeleted()
    } catch {
      alert('Failed to delete')
    } finally {
      setDeletingId(null)
    }
  }

  if (expenses.length === 0) {
    return (
      <div className="text-center py-8 text-gray-400 dark:text-gray-600 text-sm">
        No expenses logged yet.
      </div>
    )
  }

  return (
    <div className="space-y-2">
      {expenses.map(exp => (
        <div key={exp.id}
          className="group flex items-center gap-3 p-3 bg-white dark:bg-gray-900 rounded-xl border border-gray-200 dark:border-gray-800 hover:border-gray-300 dark:hover:border-gray-700">
          {/* Category icon */}
          <div
            className="w-9 h-9 rounded-lg flex items-center justify-center text-lg shrink-0"
            style={{ backgroundColor: (exp.category?.color ?? '#6b7280') + '20' }}
          >
            {exp.category?.icon ?? '💰'}
          </div>

          {/* Details */}
          <div className="flex-1 min-w-0">
            <p className="text-sm font-medium text-gray-900 dark:text-white truncate">
              {exp.description || exp.category?.name}
            </p>
            <p className="text-xs text-gray-400">{formatDate(exp.expense_date)}</p>
          </div>

          {/* Amount */}
          <div className="text-right shrink-0">
            <p className="text-sm font-semibold text-gray-900 dark:text-white">
              {exp.currency_code} {exp.amount.toLocaleString('en-US', { minimumFractionDigits: 2 })}
            </p>
            {exp.currency_code !== baseCurrency && (
              <p className="text-xs text-gray-400">
                ≈ {baseCurrency} {exp.amount_in_base.toLocaleString('en-US', { minimumFractionDigits: 2 })}
              </p>
            )}
          </div>

          {/* Actions */}
          <div className="flex gap-1 opacity-0 group-hover:opacity-100 transition-opacity shrink-0">
            <button onClick={() => onEdit(exp)}
              className="p-1.5 rounded-lg hover:bg-gray-100 dark:hover:bg-gray-800 text-gray-400 hover:text-primary-600">
              <Edit2 size={13} />
            </button>
            <button onClick={() => handleDelete(exp.id)} disabled={deletingId === exp.id}
              className="p-1.5 rounded-lg hover:bg-red-50 dark:hover:bg-red-900/20 text-gray-400 hover:text-red-600 disabled:opacity-50">
              <Trash2 size={13} />
            </button>
          </div>
        </div>
      ))}
    </div>
  )
}
