'use client'
import { useState, useRef, useEffect } from 'react'
import { Pencil, Check, X, Loader2 } from 'lucide-react'
import { updateTrip } from '@/lib/api'
import type { Trip } from '@/lib/types'

interface Props {
  trip: Trip
  onUpdated: (updated: Trip) => void
}

export function EditableBudget({ trip, onUpdated }: Props) {
  const [editing, setEditing] = useState(false)
  const [value, setValue] = useState(String(trip.total_budget))
  const [loading, setLoading] = useState(false)
  const [error, setError] = useState('')
  const inputRef = useRef<HTMLInputElement>(null)

  useEffect(() => {
    if (!editing) setValue(String(trip.total_budget))
  }, [trip.total_budget, editing])

  useEffect(() => {
    if (editing && inputRef.current) {
      inputRef.current.focus()
      inputRef.current.select()
    }
  }, [editing])

  const fmt = (v: number) =>
    new Intl.NumberFormat('pt-BR', {
      minimumFractionDigits: 2,
      maximumFractionDigits: 2,
    }).format(v)

  const handleSave = async () => {
    const parsed = parseFloat(value.replace(',', '.'))
    if (isNaN(parsed) || parsed < 0) {
      setError('Valor inválido')
      return
    }
    if (parsed === trip.total_budget) {
      setEditing(false)
      return
    }
    setLoading(true)
    setError('')
    try {
      const updated = await updateTrip(trip.id, { total_budget: parsed })
      onUpdated(updated)
      setEditing(false)
    } catch (e: unknown) {
      setError(e instanceof Error ? e.message : 'Erro ao salvar')
    } finally {
      setLoading(false)
    }
  }

  const handleKeyDown = (e: React.KeyboardEvent) => {
    if (e.key === 'Enter') handleSave()
    if (e.key === 'Escape') { setEditing(false); setValue(String(trip.total_budget)) }
  }

  const handleCancel = () => {
    setEditing(false)
    setValue(String(trip.total_budget))
    setError('')
  }

  if (!editing) {
    return (
      <div className="flex items-center gap-2 group">
        <span className="font-bold text-gray-900 dark:text-white">
          {trip.base_currency_code} {fmt(trip.total_budget)}
        </span>
        <button
          onClick={() => setEditing(true)}
          title="Editar orçamento"
          className="opacity-0 group-hover:opacity-100 p-1 rounded-lg
            text-gray-400 hover:text-gray-600 dark:hover:text-gray-200 hover:bg-gray-100 dark:hover:bg-gray-800
            transition-all duration-150 flex-shrink-0"
        >
          <Pencil size={13} />
        </button>
      </div>
    )
  }

  return (
    <div className="flex flex-col gap-1">
      <div className="flex items-center gap-2">
        <span className="text-gray-400 text-xs font-medium">{trip.base_currency_code}</span>
        <input
          ref={inputRef}
          type="number"
          min="0"
          step="100"
          value={value}
          onChange={e => { setValue(e.target.value); setError('') }}
          onKeyDown={handleKeyDown}
          className="w-32 px-2 py-1 bg-white dark:bg-gray-800 border-2 border-blue-400
            rounded-lg text-sm font-bold text-gray-900 dark:text-white
            focus:outline-none focus:border-blue-500
            [appearance:textfield]
            [&::-webkit-outer-spin-button]:appearance-none
            [&::-webkit-inner-spin-button]:appearance-none"
        />
        <button
          onClick={handleSave}
          disabled={loading}
          className="p-1.5 bg-emerald-500 hover:bg-emerald-600 text-white rounded-lg transition-colors disabled:opacity-50"
          title="Salvar (Enter)"
        >
          {loading ? <Loader2 size={13} className="animate-spin" /> : <Check size={13} />}
        </button>
        <button
          onClick={handleCancel}
          disabled={loading}
          className="p-1.5 bg-gray-100 dark:bg-gray-800 hover:bg-gray-200 dark:hover:bg-gray-700 text-gray-600 dark:text-gray-300 rounded-lg transition-colors disabled:opacity-50"
          title="Cancelar (Esc)"
        >
          <X size={13} />
        </button>
      </div>
      {error && <p className="text-xs text-red-500">{error}</p>}
    </div>
  )
}
