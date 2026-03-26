'use client'

import { useState, useEffect } from 'react'
import Link from 'next/link'
import { Receipt, PlusCircle, ExternalLink } from 'lucide-react'
import { getTrips, getExpenses, getDestinations, getExpenseCategories, deleteExpense } from '@/lib/api'
import ExpenseForm from '@/components/expenses/ExpenseForm'
import type { Trip, Expense, Destination, ExpenseCategory } from '@/lib/types'

const PAYMENT_METHOD_LABELS: Record<string, string> = {
  wise: 'Wise',
  nubank: 'Nubank',
  cash: 'Dinheiro',
  credit_card: 'Cartão',
  crypto: 'Cripto',
  other: 'Outro',
}

export default function ExpensesPage() {
  const [trips, setTrips] = useState<Trip[]>([])
  const [selectedTripId, setSelectedTripId] = useState('')
  const [expenses, setExpenses] = useState<Expense[]>([])
  const [destinations, setDestinations] = useState<Destination[]>([])
  const [categories, setCategories] = useState<ExpenseCategory[]>([])
  const [loading, setLoading] = useState(false)
  const [showForm, setShowForm] = useState(false)
  const [editing, setEditing] = useState<Expense | null>(null)
  const [baseCurrency, setBaseCurrency] = useState('EUR')

  useEffect(() => {
    getTrips().then(t => {
      setTrips(t)
      if (t.length > 0) {
        setSelectedTripId(t[0].id)
        setBaseCurrency(t[0].base_currency_code)
      }
    })
    getExpenseCategories().then(setCategories).catch(() => {})
  }, [])

  useEffect(() => {
    if (!selectedTripId) return
    const trip = trips.find(t => t.id === selectedTripId)
    if (trip) setBaseCurrency(trip.base_currency_code)
    setLoading(true)
    Promise.all([
      getExpenses(selectedTripId),
      getDestinations(selectedTripId),
    ]).then(([exps, dests]) => {
      setExpenses(exps)
      setDestinations(dests)
    }).finally(() => setLoading(false))
  }, [selectedTripId, trips])

  const handleSaved = () => {
    setShowForm(false)
    setEditing(null)
    if (selectedTripId) {
      getExpenses(selectedTripId).then(setExpenses)
    }
  }

  const handleDelete = async (id: string) => {
    if (!confirm('Remover este gasto?')) return
    await deleteExpense(id)
    setExpenses(prev => prev.filter(e => e.id !== id))
  }

  const total = expenses.reduce((sum, e) => sum + e.amount_in_base, 0)
  const fmt = (n: number) => n.toLocaleString('pt-BR', { minimumFractionDigits: 2 })

  return (
    <div className="max-w-3xl mx-auto space-y-6">
      {/* Header */}
      <div className="flex items-center justify-between">
        <div className="flex items-center gap-3">
          <div className="w-10 h-10 bg-amber-100 dark:bg-amber-900/30 rounded-xl flex items-center justify-center">
            <Receipt size={20} className="text-amber-600 dark:text-amber-400" />
          </div>
          <div>
            <h1 className="text-xl font-bold text-gray-900 dark:text-white">Gastos</h1>
            <p className="text-sm text-gray-500 dark:text-gray-400">Controle de despesas por viagem</p>
          </div>
        </div>
        <button
          onClick={() => { setShowForm(true); setEditing(null) }}
          disabled={!selectedTripId}
          className="flex items-center gap-2 px-4 py-2 bg-primary-600 text-white rounded-lg hover:bg-primary-700 text-sm font-medium min-h-[44px] disabled:opacity-50"
        >
          <PlusCircle size={16} /> Novo Gasto
        </button>
      </div>

      {/* Trip selector */}
      <div className="bg-white dark:bg-gray-900 rounded-xl border border-gray-200 dark:border-gray-800 p-4">
        <label className="text-xs font-medium text-gray-500 dark:text-gray-400 block mb-1">Viagem</label>
        <div className="flex items-center gap-2">
          <select
            value={selectedTripId}
            onChange={e => setSelectedTripId(e.target.value)}
            className="flex-1 text-sm border border-gray-200 dark:border-gray-700 rounded-lg px-3 py-2 bg-white dark:bg-gray-800 text-gray-900 dark:text-white focus:outline-none focus:ring-2 focus:ring-primary-500"
          >
            {trips.map(t => (
              <option key={t.id} value={t.id}>{t.name}</option>
            ))}
          </select>
          {selectedTripId && (
            <Link
              href={`/trips/${selectedTripId}/expenses`}
              className="flex items-center gap-1 px-3 py-2 text-xs text-primary-600 dark:text-primary-400 border border-primary-200 dark:border-primary-800 rounded-lg hover:bg-primary-50 dark:hover:bg-primary-900/20"
            >
              <ExternalLink size={12} /> Ver completo
            </Link>
          )}
        </div>
      </div>

      {/* Form */}
      {(showForm || editing) && selectedTripId && (
        <div className="bg-white dark:bg-gray-900 rounded-xl border border-gray-200 dark:border-gray-800 p-5">
          <h2 className="text-base font-semibold text-gray-900 dark:text-white mb-4">
            {editing ? 'Editar Gasto' : 'Novo Gasto'}
          </h2>
          <ExpenseForm
            tripId={selectedTripId}
            baseCurrency={baseCurrency}
            destinations={destinations}
            expense={editing ?? undefined}
            onSaved={handleSaved}
            onCancel={() => { setShowForm(false); setEditing(null) }}
          />
        </div>
      )}

      {/* Summary */}
      {expenses.length > 0 && (
        <div className="bg-white dark:bg-gray-900 rounded-xl border border-gray-200 dark:border-gray-800 p-4 flex items-center justify-between">
          <span className="text-sm text-gray-500 dark:text-gray-400">{expenses.length} gastos</span>
          <span className="text-sm font-semibold text-gray-900 dark:text-white">
            Total: {baseCurrency} {fmt(total)}
          </span>
        </div>
      )}

      {/* Expenses list */}
      {loading ? (
        <div className="space-y-2">
          {[1, 2, 3].map(i => (
            <div key={i} className="h-16 bg-gray-100 dark:bg-gray-800 rounded-xl animate-pulse" />
          ))}
        </div>
      ) : expenses.length === 0 && !showForm ? (
        <div className="text-center py-16 bg-white dark:bg-gray-900 rounded-xl border border-dashed border-gray-300 dark:border-gray-700">
          <Receipt size={40} className="mx-auto text-gray-300 dark:text-gray-600 mb-3" />
          <p className="text-gray-500 dark:text-gray-400">Nenhum gasto registrado.</p>
          <button
            onClick={() => setShowForm(true)}
            className="mt-3 text-sm text-primary-600 dark:text-primary-400 hover:underline"
          >
            Adicionar primeiro gasto
          </button>
        </div>
      ) : (
        <div className="divide-y divide-gray-100 dark:divide-gray-800 bg-white dark:bg-gray-900 rounded-xl border border-gray-200 dark:border-gray-800 overflow-hidden">
          {expenses.map(exp => {
            const cat = categories.find(c => c.id === exp.category_id)
            const dest = destinations.find(d => d.id === exp.destination_id)
            return (
              <div key={exp.id} className="flex items-center gap-3 px-4 py-3">
                <span className="text-lg shrink-0">{cat?.icon ?? '💰'}</span>
                <div className="flex-1 min-w-0">
                  <p className="text-sm font-medium text-gray-900 dark:text-white truncate">
                    {exp.description || cat?.name || 'Sem descrição'}
                  </p>
                  <div className="flex items-center gap-2 mt-0.5 flex-wrap">
                    <span className="text-xs text-gray-400">
                      {new Date(exp.expense_date + 'T00:00:00').toLocaleDateString('pt-BR')}
                    </span>
                    {dest && <span className="text-xs text-gray-400">📍 {dest.city}</span>}
                    {exp.payment_method && (
                      <span className="text-xs px-1.5 py-0.5 rounded-full bg-gray-100 dark:bg-gray-800 text-gray-500 dark:text-gray-400">
                        {PAYMENT_METHOD_LABELS[exp.payment_method] ?? exp.payment_method}
                      </span>
                    )}
                  </div>
                </div>
                <div className="text-right shrink-0">
                  <p className="text-sm font-semibold text-gray-900 dark:text-white">
                    {exp.currency_code} {exp.amount.toLocaleString('pt-BR', { minimumFractionDigits: 2 })}
                  </p>
                  {exp.currency_code !== baseCurrency && (
                    <p className="text-xs text-gray-400">
                      ≈ {baseCurrency} {exp.amount_in_base.toLocaleString('pt-BR', { minimumFractionDigits: 2 })}
                    </p>
                  )}
                  <div className="flex justify-end gap-1 mt-1">
                    <button
                      onClick={() => { setEditing(exp); setShowForm(false) }}
                      className="text-xs text-gray-400 hover:text-primary-600 dark:hover:text-primary-400 px-1"
                    >
                      ✏️
                    </button>
                    <button
                      onClick={() => handleDelete(exp.id)}
                      className="text-xs text-gray-400 hover:text-red-600 dark:hover:text-red-400 px-1"
                    >
                      🗑️
                    </button>
                  </div>
                </div>
              </div>
            )
          })}
        </div>
      )}
    </div>
  )
}
