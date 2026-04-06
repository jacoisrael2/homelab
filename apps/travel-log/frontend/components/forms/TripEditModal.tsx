'use client'
import { useState } from 'react'
import { updateTrip } from '@/lib/api'
import { X, Save, Loader2 } from 'lucide-react'
import type { Trip } from '@/lib/types'

interface Props {
  trip: Trip
  open: boolean
  onClose: () => void
  onUpdated: (updated: Trip) => void
}

export function TripEditModal({ trip, open, onClose, onUpdated }: Props) {
  const [form, setForm] = useState({
    name: trip.name,
    description: trip.description ?? '',
    start_date: trip.start_date,
    end_date: trip.end_date,
    total_budget: trip.total_budget,
    base_currency_code: trip.base_currency_code,
  })
  const [loading, setLoading] = useState(false)
  const [error, setError] = useState('')

  const set = (k: string, v: string | number) => setForm(p => ({ ...p, [k]: v }))

  const save = async () => {
    if (!form.name.trim()) { setError('Nome obrigatório'); return }
    const budget = Number(form.total_budget)
    if (isNaN(budget) || budget < 0) { setError('Orçamento inválido'); return }
    setLoading(true)
    setError('')
    try {
      const updated = await updateTrip(trip.id, { ...form, total_budget: budget })
      onUpdated(updated)
      onClose()
    } catch (e: unknown) {
      setError(e instanceof Error ? e.message : 'Erro ao salvar')
    } finally {
      setLoading(false)
    }
  }

  if (!open) return null

  return (
    <div className="fixed inset-0 z-50 flex items-end sm:items-center justify-center">
      <div className="absolute inset-0 bg-black/30 backdrop-blur-sm" onClick={onClose} />
      <div className="relative w-full sm:max-w-lg bg-white dark:bg-gray-900 rounded-t-3xl sm:rounded-2xl shadow-2xl max-h-[90vh] overflow-y-auto">

        {/* Header */}
        <div className="flex items-center justify-between px-6 py-4 border-b border-gray-100 dark:border-gray-800 sticky top-0 bg-white dark:bg-gray-900 rounded-t-3xl sm:rounded-t-2xl">
          <h2 className="font-bold text-gray-900 dark:text-white">Editar Viagem</h2>
          <button onClick={onClose} className="p-2 hover:bg-gray-100 dark:hover:bg-gray-800 rounded-xl transition-colors text-gray-500">
            <X size={18} />
          </button>
        </div>

        {/* Form */}
        <div className="px-6 py-5 space-y-4">
          {/* Nome */}
          <div>
            <label className="block text-sm font-medium text-gray-600 dark:text-gray-400 mb-1.5">
              Nome da viagem *
            </label>
            <input
              className="w-full px-4 py-2.5 bg-gray-50 dark:bg-gray-800 border border-gray-200 dark:border-gray-700
                rounded-xl text-sm text-gray-900 dark:text-white focus:outline-none focus:ring-2 focus:ring-blue-300"
              value={form.name}
              onChange={e => set('name', e.target.value)}
            />
          </div>

          {/* Descrição */}
          <div>
            <label className="block text-sm font-medium text-gray-600 dark:text-gray-400 mb-1.5">
              Descrição
            </label>
            <textarea
              className="w-full px-4 py-2.5 bg-gray-50 dark:bg-gray-800 border border-gray-200 dark:border-gray-700
                rounded-xl text-sm text-gray-900 dark:text-white focus:outline-none focus:ring-2 focus:ring-blue-300 resize-none"
              rows={3}
              value={form.description}
              onChange={e => set('description', e.target.value)}
            />
          </div>

          {/* Datas */}
          <div className="grid grid-cols-2 gap-3">
            <div>
              <label className="block text-sm font-medium text-gray-600 dark:text-gray-400 mb-1.5">
                Data de início
              </label>
              <input
                type="date"
                className="w-full px-4 py-2.5 bg-gray-50 dark:bg-gray-800 border border-gray-200 dark:border-gray-700
                  rounded-xl text-sm text-gray-900 dark:text-white focus:outline-none focus:ring-2 focus:ring-blue-300"
                value={form.start_date}
                onChange={e => set('start_date', e.target.value)}
              />
            </div>
            <div>
              <label className="block text-sm font-medium text-gray-600 dark:text-gray-400 mb-1.5">
                Data de fim
              </label>
              <input
                type="date"
                className="w-full px-4 py-2.5 bg-gray-50 dark:bg-gray-800 border border-gray-200 dark:border-gray-700
                  rounded-xl text-sm text-gray-900 dark:text-white focus:outline-none focus:ring-2 focus:ring-blue-300"
                value={form.end_date}
                onChange={e => set('end_date', e.target.value)}
              />
            </div>
          </div>

          {/* Budget */}
          <div className="bg-blue-50 dark:bg-blue-950 border border-blue-200 dark:border-blue-800 rounded-2xl p-4">
            <label className="block text-sm font-semibold text-blue-700 dark:text-blue-300 mb-2">
              Orçamento Total
            </label>
            <div className="flex items-center gap-3">
              <select
                className="px-3 py-2.5 bg-white dark:bg-gray-800 border border-gray-200 dark:border-gray-700
                  rounded-xl text-sm font-semibold text-gray-900 dark:text-white focus:outline-none focus:ring-2 focus:ring-blue-300"
                value={form.base_currency_code}
                onChange={e => set('base_currency_code', e.target.value)}
              >
                <option value="EUR">EUR €</option>
                <option value="USD">USD $</option>
                <option value="BRL">BRL R$</option>
                <option value="GBP">GBP £</option>
                <option value="CHF">CHF ₣</option>
              </select>
              <input
                type="number"
                min="0"
                step="100"
                className="flex-1 px-4 py-2.5 bg-white dark:bg-gray-800 border-2 border-blue-300 dark:border-blue-700
                  rounded-xl text-lg font-bold text-gray-900 dark:text-white
                  focus:outline-none focus:border-blue-500
                  [appearance:textfield]
                  [&::-webkit-outer-spin-button]:appearance-none
                  [&::-webkit-inner-spin-button]:appearance-none"
                value={form.total_budget}
                onChange={e => set('total_budget', e.target.value)}
              />
            </div>
            <p className="text-xs text-blue-500 dark:text-blue-400 mt-2">
              Você pode alterar o orçamento a qualquer momento.
            </p>
          </div>

          {/* Erro */}
          {error && (
            <p className="text-sm text-red-500 bg-red-50 dark:bg-red-950 px-4 py-2 rounded-xl">
              {error}
            </p>
          )}

          {/* Botões */}
          <div className="flex gap-3 pt-2">
            <button
              onClick={onClose}
              disabled={loading}
              className="flex-1 py-3 bg-gray-100 dark:bg-gray-800 hover:bg-gray-200 dark:hover:bg-gray-700
                text-gray-700 dark:text-gray-300 font-semibold rounded-xl transition-colors"
            >
              Cancelar
            </button>
            <button
              onClick={save}
              disabled={loading}
              className="flex-1 flex items-center justify-center gap-2 py-3
                bg-blue-500 hover:bg-blue-600 text-white font-semibold
                rounded-xl transition-colors disabled:opacity-50"
            >
              {loading
                ? <><Loader2 size={16} className="animate-spin" /> Salvando...</>
                : <><Save size={16} /> Salvar alterações</>
              }
            </button>
          </div>
        </div>
      </div>
    </div>
  )
}
