'use client'

import { useEffect, useState } from 'react'
import Link from 'next/link'
import { ArrowLeft, PlusCircle } from 'lucide-react'
import ExpenseList from '@/components/expenses/ExpenseList'
import ExpenseForm from '@/components/expenses/ExpenseForm'
import { getExpenses, getTrip, getDestinations } from '@/lib/api'
import type { Expense, Trip, Destination } from '@/lib/types'

export default function ExpensesPage({ params }: { params: { id: string } }) {
  const tripId = params.id
  const [trip, setTrip] = useState<Trip | null>(null)
  const [destinations, setDestinations] = useState<Destination[]>([])
  const [expenses, setExpenses] = useState<Expense[]>([])
  const [loading, setLoading] = useState(true)
  const [showForm, setShowForm] = useState(false)
  const [editing, setEditing] = useState<Expense | null>(null)

  const load = async () => {
    try {
      const [t, dests, exps] = await Promise.all([
        getTrip(tripId),
        getDestinations(tripId),
        getExpenses(tripId),
      ])
      setTrip(t)
      setDestinations(dests)
      setExpenses(exps)
    } catch { /* ignore */ }
    finally { setLoading(false) }
  }

  useEffect(() => { load() }, [tripId])

  const totalBase = expenses.reduce((s, e) => s + e.amount_in_base, 0)

  if (loading) return <div className="max-w-2xl mx-auto"><div className="h-64 bg-gray-100 dark:bg-gray-800 rounded-xl animate-pulse" /></div>
  if (!trip) return null

  return (
    <div className="max-w-2xl mx-auto space-y-5">
      <div className="flex items-center justify-between">
        <Link href={`/trips/${tripId}`} className="inline-flex items-center gap-1.5 text-sm text-gray-500 hover:text-gray-700 dark:hover:text-gray-200">
          <ArrowLeft size={14} /> Back to trip
        </Link>
        <button onClick={() => { setShowForm(true); setEditing(null) }}
          className="flex items-center gap-2 px-3 py-2 bg-primary-600 text-white rounded-lg hover:bg-primary-700 text-sm font-medium">
          <PlusCircle size={15} /> Log Expense
        </button>
      </div>

      <div className="flex items-center justify-between">
        <h1 className="text-xl font-bold text-gray-900 dark:text-white">Expenses</h1>
        <div className="text-sm font-medium text-gray-700 dark:text-gray-300">
          Total: <span className="text-primary-600 dark:text-primary-400">
            {trip.base_currency_code} {totalBase.toLocaleString('en-US', { minimumFractionDigits: 2 })}
          </span>
        </div>
      </div>

      {/* Form */}
      {(showForm || editing) && (
        <div className="bg-white dark:bg-gray-900 rounded-xl border border-gray-200 dark:border-gray-800 p-5">
          <h2 className="text-base font-semibold text-gray-900 dark:text-white mb-4">
            {editing ? 'Edit Expense' : 'Log Expense'}
          </h2>
          <ExpenseForm
            tripId={tripId}
            baseCurrency={trip.base_currency_code}
            destinations={destinations}
            expense={editing ?? undefined}
            onSaved={() => { setShowForm(false); setEditing(null); load() }}
            onCancel={() => { setShowForm(false); setEditing(null) }}
          />
        </div>
      )}

      <ExpenseList
        expenses={expenses}
        baseCurrency={trip.base_currency_code}
        onEdit={e => { setEditing(e); setShowForm(false) }}
        onDeleted={load}
      />
    </div>
  )
}
