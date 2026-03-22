'use client'

import { useState } from 'react'
import { Sparkles, AlertTriangle, Check, X } from 'lucide-react'
import { optimizeDay, reorderVisits } from '@/lib/api'
import type { DailyPlan, OptimizeResponse, OptimizedVisit } from '@/lib/types'

interface Props {
  plan: DailyPlan
  onApplied: (reorderedVisitIds: { visit_id: string; new_order: number }[], spiritualIntention: string) => void
}

const TRAVEL_ICONS: Record<string, string> = {
  walking: '🚶',
  bus: '🚌',
  metro: '🚇',
  tram: '🚋',
  taxi: '🚕',
}

function travelIcon(mode?: string): string {
  return TRAVEL_ICONS[mode ?? ''] ?? '🚶'
}

function travelLabel(item: OptimizedVisit): string {
  const leg = item.travel_from_previous ?? item.travel_time_from_previous ?? ''
  if (!leg) return ''
  const icon = travelIcon(item.travel_mode)
  return `${icon} ${leg}`
}

export default function OptimizeDayButton({ plan, onApplied }: Props) {
  const [loading, setLoading] = useState(false)
  const [result, setResult] = useState<OptimizeResponse | null>(null)
  const [error, setError] = useState<string | null>(null)
  const [applying, setApplying] = useState(false)

  const handleOptimize = async () => {
    setLoading(true)
    setError(null)
    setResult(null)
    try {
      const res = await optimizeDay(plan.id)
      setResult(res)
    } catch (e: unknown) {
      const msg = e instanceof Error ? e.message : 'Failed to optimize'
      if (msg.includes('not configured')) {
        setError('AI not configured — contact admin to set up API key.')
      } else {
        setError(msg)
      }
    } finally {
      setLoading(false)
    }
  }

  const handleApply = async () => {
    if (!result) return
    setApplying(true)
    try {
      const sortedVisits = [...plan.visits].sort((a, b) => a.visit_order - b.visit_order)
      const reorderPayload = result.optimized_order.map((item, idx) => {
        const isUUID = item.visit_id.includes('-')
        const visit = isUUID
          ? plan.visits.find(v => v.id === item.visit_id)
          : sortedVisits[parseInt(item.visit_id, 10) - 1]
        return { visit_id: visit?.id ?? item.visit_id, new_order: idx + 1 }
      }).filter((item): item is { visit_id: string; new_order: number } =>
        typeof item.visit_id === 'string' && item.visit_id.includes('-')
      )
      await reorderVisits(plan.id, reorderPayload)
      onApplied(reorderPayload, result.spiritual_intention)
      setResult(null)
    } catch {
      alert('Failed to apply order')
    } finally {
      setApplying(false)
    }
  }

  const visitById = Object.fromEntries(plan.visits.map(v => [v.id, v]))

  return (
    <div>
      {!result && !loading && (
        <button
          onClick={handleOptimize}
          className="flex items-center gap-1.5 px-3 py-1.5 text-xs font-medium text-violet-700 dark:text-violet-400 border border-violet-200 dark:border-violet-800 rounded-lg hover:bg-violet-50 dark:hover:bg-violet-900/20 transition-colors"
        >
          <Sparkles size={13} /> Optimize Day
        </button>
      )}

      {loading && (
        <div className="flex items-center gap-2 text-xs text-violet-600 dark:text-violet-400 animate-pulse">
          <Sparkles size={13} className="animate-spin" />
          GPT-4o is planning your day...
        </div>
      )}

      {error && (
        <div className="flex items-center gap-1.5 text-xs text-red-500">
          <AlertTriangle size={12} /> {error}
          <button onClick={() => setError(null)} className="ml-1 text-gray-400 hover:text-gray-600"><X size={10} /></button>
        </div>
      )}

      {result && (
        <div className="mt-3 rounded-lg border border-violet-200 dark:border-violet-800 bg-violet-50 dark:bg-violet-900/10 p-3 space-y-3">
          {/* Spiritual intention */}
          <p className="text-xs text-violet-700 dark:text-violet-300 italic">
            🙏 {result.spiritual_intention}
          </p>

          {/* Summary */}
          <p className="text-xs text-gray-600 dark:text-gray-400">{result.summary}</p>

          {/* Warnings */}
          {result.warnings.length > 0 && (
            <div className="rounded-md bg-amber-50 dark:bg-amber-900/20 border border-amber-200 dark:border-amber-800 px-2.5 py-2 space-y-1">
              {result.warnings.map((w, i) => (
                <div key={i} className="flex items-start gap-1.5 text-xs text-amber-700 dark:text-amber-400">
                  <AlertTriangle size={11} className="mt-0.5 shrink-0" /> {w}
                </div>
              ))}
            </div>
          )}

          {/* Route timeline */}
          <div className="space-y-0">
            <p className="text-xs font-semibold text-gray-600 dark:text-gray-400 mb-2">Suggested route:</p>

            {/* Hotel departure */}
            {result.hotel_departure_time && (
              <div className="flex items-center gap-2 text-xs text-gray-500 dark:text-gray-400 pb-1">
                <span className="text-base">🏨</span>
                <span>Leave hotel at <span className="font-semibold text-gray-700 dark:text-gray-300">{result.hotel_departure_time}</span></span>
              </div>
            )}

            {result.optimized_order.map((item: OptimizedVisit, idx) => {
              const visit = visitById[item.visit_id]
              const name = visit?.name ?? item.name ?? item.visit_id
              const arrival = item.suggested_arrival ?? item.suggested_time
              const departure = item.suggested_departure
              const leg = travelLabel(item)

              return (
                <div key={item.visit_id}>
                  {/* Travel leg connector */}
                  {(idx > 0 || result.hotel_departure_time) && leg && (
                    <div className="flex items-center gap-1.5 text-xs text-gray-400 dark:text-gray-500 py-1 pl-1">
                      <span className="w-px h-3 bg-gray-300 dark:bg-gray-700 mx-1.5" />
                      {leg}
                    </div>
                  )}

                  {/* Visit card */}
                  <div className="flex items-start gap-2 py-1">
                    <span className="w-5 h-5 rounded-full bg-violet-200 dark:bg-violet-800 flex items-center justify-center text-xs font-bold text-violet-700 dark:text-violet-300 shrink-0 mt-0.5">
                      {idx + 1}
                    </span>
                    <div className="flex-1 min-w-0">
                      <div className="flex items-baseline gap-2 flex-wrap">
                        <span className="text-xs font-medium text-gray-800 dark:text-gray-200">{name}</span>
                        {item.neighborhood && (
                          <span className="text-xs text-gray-400 dark:text-gray-500 italic">{item.neighborhood}</span>
                        )}
                      </div>
                      {(arrival || departure) && (
                        <p className="text-xs text-violet-600 dark:text-violet-400 mt-0.5">
                          ⏰ {arrival}{departure ? ` → ${departure}` : ''}
                        </p>
                      )}
                      {item.notes && (
                        <p className="text-xs text-gray-400 dark:text-gray-500 mt-0.5 italic">{item.notes}</p>
                      )}
                    </div>
                  </div>
                </div>
              )
            })}

            {/* Totals */}
            <div className="flex gap-3 pt-1 text-xs text-gray-400 dark:text-gray-500 border-t border-gray-200 dark:border-gray-800 mt-1">
              <span>🚶 {result.total_walking_time}</span>
              {result.total_route_distance && <span>📍 {result.total_route_distance}</span>}
            </div>
          </div>

          {/* Actions */}
          <div className="flex gap-2">
            <button onClick={handleApply} disabled={applying}
              className="flex items-center gap-1 px-3 py-1.5 text-xs font-medium bg-violet-600 text-white rounded-lg hover:bg-violet-700 disabled:opacity-50">
              <Check size={11} /> {applying ? 'Applying…' : 'Apply AI order'}
            </button>
            <button onClick={() => setResult(null)}
              className="flex items-center gap-1 px-3 py-1.5 text-xs text-gray-500 hover:text-gray-700 dark:hover:text-gray-200">
              <X size={11} /> Keep manual order
            </button>
          </div>
        </div>
      )}
    </div>
  )
}
