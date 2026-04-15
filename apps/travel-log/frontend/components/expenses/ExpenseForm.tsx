'use client'

import { useState, useEffect, useCallback } from 'react'
import { createExpense, updateExpense, getCurrencies, getExpenseCategories, convertAmount } from '@/lib/api'
import CurrencySelector from '@/components/currency/CurrencySelector'
import type { Currency, ExpenseCategory, Expense, Destination } from '@/lib/types'

interface ExpenseFormProps {
  tripId: string
  baseCurrency: string
  destinations: Destination[]
  expense?: Expense
  onSaved: () => void
  onCancel: () => void
}

export default function ExpenseForm({
  tripId, baseCurrency, destinations, expense, onSaved, onCancel,
}: ExpenseFormProps) {
  const [currencies, setCurrencies] = useState<Currency[]>([])
  const [categories, setCategories] = useState<ExpenseCategory[]>([])
  const [loading, setLoading] = useState(false)
  const [error, setError] = useState('')

  const [form, setForm] = useState({
    destination_id: expense?.destination_id ?? '',
    category_id: expense?.category_id?.toString() ?? '',
    amount: expense?.amount?.toString() ?? '',
    currency_code: expense?.currency_code ?? baseCurrency,
    description: expense?.description ?? '',
    expense_date: expense?.expense_date ?? new Date().toISOString().split('T')[0],
    payment_method: expense?.payment_method ?? '',
  })

  // Live conversion preview
  const [preview, setPreview] = useState<{ converted: number; rate: number } | null>(null)
  const [previewLoading, setPreviewLoading] = useState(false)

  useEffect(() => {
    getCurrencies().then(setCurrencies).catch(() => {})
    getExpenseCategories().then(setCategories).catch(() => {})
  }, [])

  const fetchPreview = useCallback(async () => {
    const amt = parseFloat(form.amount)
    if (!amt || form.currency_code === baseCurrency) {
      setPreview(null)
      return
    }
    setPreviewLoading(true)
    try {
      const res = await convertAmount(amt, form.currency_code, baseCurrency, tripId)
      setPreview({ converted: res.converted_amount, rate: res.rate_used })
    } catch {
      setPreview(null)
    } finally {
      setPreviewLoading(false)
    }
  }, [form.amount, form.currency_code, baseCurrency, tripId])

  // Debounce preview fetch
  useEffect(() => {
    const t = setTimeout(fetchPreview, 500)
    return () => clearTimeout(t)
  }, [fetchPreview])

  const set = (key: keyof typeof form) => (
    e: React.ChangeEvent<HTMLInputElement | HTMLTextAreaElement | HTMLSelectElement>
  ) => setForm(prev => ({ ...prev, [key]: e.target.value }))

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault()
    setLoading(true)
    setError('')
    try {
      const payload = {
        ...form,
        category_id: parseInt(form.category_id),
        amount: parseFloat(form.amount),
        destination_id: form.destination_id || undefined,
        payment_method: form.payment_method || undefined,
      }
      if (expense) {
        await updateExpense(expense.id, payload)
      } else {
        await createExpense(tripId, payload)
      }
      onSaved()
    } catch (err: unknown) {
      setError(err instanceof Error ? err.message : 'Something went wrong')
    } finally {
      setLoading(false)
    }
  }

  return (
    <form onSubmit={handleSubmit} className="space-y-4">
      {error && (
        <p className="text-sm text-red-600 dark:text-red-400 bg-red-50 dark:bg-red-900/20 p-3 rounded-lg">{error}</p>
      )}

      {/* Category */}
      <div>
        <label className="block text-sm font-medium text-gray-700 dark:text-gray-300 mb-1">
          Categoria <span className="text-red-500">*</span>
        </label>
        {(() => {
          const sorted = [...categories].sort((a, b) => (a.sort_order ?? 0) - (b.sort_order ?? 0))
          const groups: Record<string, typeof categories> = {}
          for (const cat of sorted) {
            const g = cat.group_name ?? 'Outros'
            if (!groups[g]) groups[g] = []
            groups[g].push(cat)
          }
          return (
            <div className="space-y-3">
              {Object.entries(groups).map(([group, cats]) => (
                <div key={group}>
                  <p className="text-xs font-semibold text-gray-400 dark:text-gray-500 uppercase tracking-wider mb-1.5 px-0.5">
                    {group}
                  </p>
                  <div className="grid grid-cols-4 gap-1.5">
                    {cats.map(cat => (
                      <button
                        key={cat.id}
                        type="button"
                        onClick={() => setForm(prev => ({ ...prev, category_id: cat.id.toString() }))}
                        className={`flex flex-col items-center gap-1 py-2.5 px-1 rounded-xl border-2 text-xs transition-all ${
                          form.category_id === cat.id.toString()
                            ? 'border-primary-500 bg-primary-50 dark:bg-primary-900/20 shadow-sm'
                            : 'border-gray-200 dark:border-gray-700 hover:border-gray-300 dark:hover:border-gray-600'
                        }`}
                      >
                        <span className="text-xl leading-none">{cat.icon}</span>
                        <span className="text-gray-600 dark:text-gray-400 leading-tight text-center" style={{ fontSize: '10px' }}>
                          {cat.name}
                        </span>
                      </button>
                    ))}
                  </div>
                </div>
              ))}
            </div>
          )
        })()}
      </div>

      {/* Amount + Currency */}
      <div className="grid grid-cols-2 gap-4">
        <div>
          <label className="block text-sm font-medium text-gray-700 dark:text-gray-300 mb-1">
            Amount <span className="text-red-500">*</span>
          </label>
          <input
            type="number"
            required
            min="0.01"
            step="0.01"
            value={form.amount}
            onChange={set('amount')}
            placeholder="0.00"
            className="w-full px-3 py-2 rounded-lg border border-gray-300 dark:border-gray-700 bg-white dark:bg-gray-800 text-sm focus:ring-2 focus:ring-primary-500 focus:outline-none"
          />
        </div>
        <CurrencySelector
          currencies={currencies}
          value={form.currency_code}
          onChange={val => setForm(prev => ({ ...prev, currency_code: val }))}
          label="Currency"
          id="expense_currency"
        />
      </div>

      {/* Live conversion preview */}
      {form.amount && form.currency_code !== baseCurrency && (
        <div className="p-3 bg-gray-50 dark:bg-gray-800 rounded-lg text-sm">
          {previewLoading ? (
            <span className="text-gray-400">Calculating…</span>
          ) : preview ? (
            <div className="flex justify-between">
              <span className="text-gray-500 dark:text-gray-400">
                ≈ {baseCurrency} <strong className="text-gray-900 dark:text-white">{preview.converted.toLocaleString('pt-BR', { minimumFractionDigits: 2 })}</strong>
              </span>
              <span className="text-xs text-gray-400">rate: {preview.rate.toFixed(4)}</span>
            </div>
          ) : null}
        </div>
      )}

      {/* Date */}
      <div>
        <label className="block text-sm font-medium text-gray-700 dark:text-gray-300 mb-1">
          Date <span className="text-red-500">*</span>
        </label>
        <input
          type="date"
          required
          value={form.expense_date}
          onChange={set('expense_date')}
          className="w-full px-3 py-2 rounded-lg border border-gray-300 dark:border-gray-700 bg-white dark:bg-gray-800 text-sm focus:ring-2 focus:ring-primary-500 focus:outline-none"
        />
      </div>

      {/* Destination (optional) */}
      <div>
        <label className="block text-sm font-medium text-gray-700 dark:text-gray-300 mb-1">
          City (optional)
        </label>
        <select value={form.destination_id} onChange={set('destination_id')}
          className="w-full px-3 py-2 rounded-lg border border-gray-300 dark:border-gray-700 bg-white dark:bg-gray-800 text-sm focus:ring-2 focus:ring-primary-500 focus:outline-none">
          <option value="">— Trip-level expense —</option>
          {destinations.map(d => (
            <option key={d.id} value={d.id}>{d.city}, {d.country}</option>
          ))}
        </select>
      </div>

      {/* Description */}
      <div>
        <label className="block text-sm font-medium text-gray-700 dark:text-gray-300 mb-1">Notes</label>
        <textarea rows={2} value={form.description} onChange={set('description')} placeholder="Optional description"
          className="w-full px-3 py-2 rounded-lg border border-gray-300 dark:border-gray-700 bg-white dark:bg-gray-800 text-sm focus:ring-2 focus:ring-primary-500 focus:outline-none resize-none" />
      </div>

      {/* Payment Method */}
      <div>
        <label className="block text-sm font-medium text-gray-700 dark:text-gray-300 mb-1">
          Payment Method
        </label>
        <select value={form.payment_method} onChange={set('payment_method')}
          className="w-full px-3 py-2 rounded-lg border border-gray-300 dark:border-gray-700 bg-white dark:bg-gray-800 text-sm focus:ring-2 focus:ring-primary-500 focus:outline-none">
          <option value="">Selecione...</option>
          <option value="wise">Wise Card</option>
          <option value="nubank">Nubank</option>
          <option value="cash">Dinheiro</option>
          <option value="credit_card">Cartão de Crédito</option>
          <option value="crypto">Cripto</option>
          <option value="other">Outro</option>
        </select>
      </div>

      <div className="flex gap-3 pt-1">
        <button type="submit" disabled={loading || !form.category_id}
          className="flex-1 py-2.5 bg-primary-600 text-white rounded-lg hover:bg-primary-700 disabled:opacity-60 text-sm font-medium">
          {loading ? 'Saving…' : expense ? 'Update Expense' : 'Log Expense'}
        </button>
        <button type="button" onClick={onCancel}
          className="px-4 py-2.5 border border-gray-300 dark:border-gray-700 rounded-lg text-sm font-medium hover:bg-gray-50 dark:hover:bg-gray-800">
          Cancel
        </button>
      </div>
    </form>
  )
}
