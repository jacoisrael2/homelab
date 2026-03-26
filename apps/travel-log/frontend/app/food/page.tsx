'use client'

import { useState, useEffect } from 'react'
import { UtensilsCrossed, RefreshCw, Loader2, AlertTriangle, CheckCircle } from 'lucide-react'
import { getTrips, getDestinations, getFoodSuggestions, generateFoodSuggestions } from '@/lib/api'
import type { Trip, Destination, FoodSuggestion, FoodDish } from '@/lib/types'

type Filter = 'all' | 'safe' | 'warning'

function SpicyLevel({ level }: { level: number }) {
  return (
    <span className="text-sm">
      {Array.from({ length: 5 }).map((_, i) => (
        <span key={i} className={i < level ? 'opacity-100' : 'opacity-20'}>🌶️</span>
      ))}
    </span>
  )
}

function DishCard({ dish }: { dish: FoodDish }) {
  return (
    <div className="bg-white rounded-xl border border-gray-200 p-4 flex flex-col gap-2">
      <div className="flex items-start justify-between gap-2">
        <div>
          <h3 className="font-semibold text-gray-900 text-sm">{dish.name}</h3>
          {dish.local_name && (
            <p className="text-xs text-gray-400 italic">{dish.local_name}</p>
          )}
        </div>
        {dish.is_safe ? (
          <span className="shrink-0 flex items-center gap-1 text-xs font-medium text-emerald-700 bg-emerald-50 px-2 py-0.5 rounded-full">
            <CheckCircle size={10} /> Seguro
          </span>
        ) : (
          <span className="shrink-0 flex items-center gap-1 text-xs font-medium text-red-700 bg-red-50 px-2 py-0.5 rounded-full">
            <AlertTriangle size={10} /> Atenção
          </span>
        )}
      </div>

      <p className="text-xs text-gray-600 leading-relaxed">{dish.description}</p>

      {dish.warning && (
        <div className="bg-red-50 border border-red-100 rounded-lg p-2">
          <p className="text-xs text-red-700">⚠️ {dish.warning}</p>
        </div>
      )}

      <div className="mt-auto pt-2 border-t border-gray-100 space-y-1">
        {dish.where_to_find && (
          <p className="text-xs text-gray-500">📍 {dish.where_to_find}</p>
        )}
        {dish.price_range_eur && (
          <p className="text-xs text-gray-500">💰 {dish.price_range_eur}</p>
        )}
        <SpicyLevel level={dish.spicy_level} />
      </div>
    </div>
  )
}

function SkeletonCard() {
  return (
    <div className="bg-white rounded-xl border border-gray-200 p-4 animate-pulse">
      <div className="h-4 bg-gray-200 rounded w-2/3 mb-2" />
      <div className="h-3 bg-gray-100 rounded w-1/3 mb-3" />
      <div className="space-y-1.5">
        <div className="h-3 bg-gray-100 rounded w-full" />
        <div className="h-3 bg-gray-100 rounded w-4/5" />
      </div>
    </div>
  )
}

export default function FoodPage() {
  const [trips, setTrips] = useState<Trip[]>([])
  const [selectedTripId, setSelectedTripId] = useState('')
  const [destinations, setDestinations] = useState<Destination[]>([])
  const [selectedDestId, setSelectedDestId] = useState('')
  const [suggestion, setSuggestion] = useState<FoodSuggestion | null>(null)
  const [loading, setLoading] = useState(false)
  const [generating, setGenerating] = useState(false)
  const [filter, setFilter] = useState<Filter>('all')
  const [error, setError] = useState('')

  useEffect(() => {
    getTrips().then(t => {
      setTrips(t)
      if (t.length > 0) setSelectedTripId(t[0].id)
    })
  }, [])

  useEffect(() => {
    if (!selectedTripId) return
    setDestinations([])
    setSelectedDestId('')
    setSuggestion(null)
    getDestinations(selectedTripId).then(d => {
      setDestinations(d)
      if (d.length > 0) setSelectedDestId(d[0].id)
    })
  }, [selectedTripId])

  useEffect(() => {
    if (!selectedTripId || !selectedDestId) return
    setLoading(true)
    getFoodSuggestions(selectedTripId).then(suggestions => {
      const found = suggestions.find(s => s.destination_id === selectedDestId)
      setSuggestion(found || null)
    }).finally(() => setLoading(false))
  }, [selectedTripId, selectedDestId])

  const handleGenerate = async (forceRefresh = false) => {
    if (!selectedTripId || !selectedDestId) return
    setGenerating(true)
    setError('')
    try {
      const result = await generateFoodSuggestions(selectedTripId, selectedDestId, forceRefresh)
      setSuggestion(result)
    } catch (e: unknown) {
      setError(e instanceof Error ? e.message : 'Erro ao gerar sugestões')
    } finally {
      setGenerating(false)
    }
  }

  const filteredDishes = suggestion?.dishes.filter(d => {
    if (filter === 'safe') return d.is_safe
    if (filter === 'warning') return !d.is_safe
    return true
  }) || []

  return (
    <div className="max-w-3xl mx-auto space-y-6">
      {/* Header */}
      <div className="flex items-center gap-3">
        <div className="w-10 h-10 bg-amber-100 rounded-xl flex items-center justify-center">
          <UtensilsCrossed size={20} className="text-amber-600" />
        </div>
        <div>
          <h1 className="text-xl font-bold text-gray-900">Comidas Típicas</h1>
          <p className="text-sm text-gray-500">Sugestões gastronômicas por cidade do roteiro</p>
        </div>
      </div>

      {/* Selectors */}
      <div className="bg-white rounded-xl border border-gray-200 p-4 space-y-3">
        <div className="grid grid-cols-2 gap-3">
          <div>
            <label className="text-xs font-medium text-gray-500 block mb-1">Viagem</label>
            <select
              value={selectedTripId}
              onChange={e => setSelectedTripId(e.target.value)}
              className="w-full text-sm border border-gray-200 rounded-lg px-3 py-2 bg-white text-gray-900 focus:outline-none focus:ring-2 focus:ring-amber-500"
            >
              {trips.map(t => (
                <option key={t.id} value={t.id}>{t.name}</option>
              ))}
            </select>
          </div>
          <div>
            <label className="text-xs font-medium text-gray-500 block mb-1">Destino</label>
            <select
              value={selectedDestId}
              onChange={e => setSelectedDestId(e.target.value)}
              className="w-full text-sm border border-gray-200 rounded-lg px-3 py-2 bg-white text-gray-900 focus:outline-none focus:ring-2 focus:ring-amber-500"
            >
              {destinations.map(d => (
                <option key={d.id} value={d.id}>{d.city}, {d.country}</option>
              ))}
            </select>
          </div>
        </div>

        <div className="flex gap-2">
          <button
            onClick={() => handleGenerate(false)}
            disabled={generating || !selectedDestId}
            className="flex items-center gap-2 px-4 py-2 bg-amber-500 text-white rounded-lg text-sm font-medium hover:bg-amber-600 disabled:opacity-50 disabled:cursor-not-allowed min-h-[44px]"
          >
            {generating ? <Loader2 size={16} className="animate-spin" /> : <UtensilsCrossed size={16} />}
            {suggestion ? 'Carregar sugestões' : 'Gerar sugestões'}
          </button>
          {suggestion && (
            <button
              onClick={() => handleGenerate(true)}
              disabled={generating}
              className="flex items-center gap-2 px-3 py-2 border border-gray-200 text-gray-600 rounded-lg text-sm font-medium hover:bg-gray-50 disabled:opacity-50 min-h-[44px]"
            >
              <RefreshCw size={14} />
              Atualizar IA
            </button>
          )}
        </div>

        {error && (
          <div className="bg-red-50 border border-red-200 rounded-lg p-3">
            <p className="text-sm text-red-700">{error}</p>
          </div>
        )}
      </div>

      {/* Filter tabs */}
      {suggestion && (
        <div className="flex gap-1 bg-gray-100 p-1 rounded-lg">
          {([['all', 'Todos'], ['safe', 'Seguros'], ['warning', 'Com Atenção']] as [Filter, string][]).map(([key, label]) => (
            <button
              key={key}
              onClick={() => setFilter(key)}
              className={`flex-1 py-1.5 text-xs font-medium rounded-md transition-colors ${
                filter === key
                  ? 'bg-white text-gray-900 shadow-sm'
                  : 'text-gray-600 hover:text-gray-900'
              }`}
            >
              {label}
            </button>
          ))}
        </div>
      )}

      {/* Results */}
      {loading || generating ? (
        <div className="grid grid-cols-2 md:grid-cols-3 gap-4">
          {Array.from({ length: 6 }).map((_, i) => <SkeletonCard key={i} />)}
        </div>
      ) : suggestion ? (
        <>
          <div className="flex items-center justify-between">
            <p className="text-sm text-gray-500">
              {suggestion.city} · {filteredDishes.length} pratos
              {suggestion.cached && <span className="ml-2 text-xs text-gray-400">(cache)</span>}
            </p>
          </div>
          <div className="grid grid-cols-2 md:grid-cols-3 gap-4">
            {filteredDishes.map((dish, i) => (
              <DishCard key={i} dish={dish} />
            ))}
          </div>
          {filteredDishes.length === 0 && (
            <div className="text-center py-12 text-gray-400">
              <UtensilsCrossed size={32} className="mx-auto mb-2 opacity-40" />
              <p className="text-sm">Nenhum prato nesta categoria</p>
            </div>
          )}
        </>
      ) : selectedDestId ? (
        <div className="text-center py-16 text-gray-400">
          <UtensilsCrossed size={40} className="mx-auto mb-3 opacity-30" />
          <p className="font-medium text-gray-500">Clique em &quot;Gerar sugestões&quot;</p>
          <p className="text-sm mt-1">A IA vai sugerir 8 pratos típicos desta cidade</p>
        </div>
      ) : null}
    </div>
  )
}
