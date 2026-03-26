'use client'

import { useEffect, useState } from 'react'
import Link from 'next/link'
import { ArrowLeft, MapPin, Bed, Calendar, PlusCircle, ChevronDown, ChevronUp, ExternalLink } from 'lucide-react'
import { getDestinations, getDailyPlans, createDailyPlan } from '@/lib/api'
import { formatDateRange } from '@/lib/utils'
import type { Destination, DailyPlan } from '@/lib/types'
import DayPlanCard from '@/components/daily-plans/DayPlanCard'
import SpiritualGuideCard from '@/components/ai/SpiritualGuideCard'

interface Props {
  params: { id: string; dest_id: string }
}

const TRANSPORT_ICONS: Record<string, string> = {
  flight: '✈️', train: '🚆', bus: '🚌', car: '🚗', ferry: '⛴️', other: '🚶',
}

function daysBetween(a: string, b: string) {
  return Math.round((new Date(b).getTime() - new Date(a).getTime()) / 86400000)
}

function addDays(dateStr: string, n: number) {
  const d = new Date(dateStr + 'T00:00:00')
  d.setDate(d.getDate() + n)
  return d.toISOString().split('T')[0]
}

type Tab = 'overview' | 'plans'

export default function DestinationDetailPage({ params }: Props) {
  const { id: tripId, dest_id: destId } = params
  const [dest, setDest] = useState<Destination | null>(null)
  const [plans, setPlans] = useState<DailyPlan[]>([])
  const [loading, setLoading] = useState(true)
  const [tab, setTab] = useState<Tab>('plans')
  const [accomExpanded, setAccomExpanded] = useState(false)
  const [addingDay, setAddingDay] = useState(false)

  const load = async () => {
    try {
      const [dests, dailyPlans] = await Promise.all([
        getDestinations(tripId),
        getDailyPlans(destId),
      ])
      const found = dests.find(d => d.id === destId)
      if (found) setDest(found)
      setPlans(dailyPlans)
    } catch { /* ignore */ }
    finally { setLoading(false) }
  }

  useEffect(() => { load() }, [destId])

  const handleAddDay = async () => {
    if (!dest) return
    setAddingDay(true)
    try {
      const existingDates = new Set(plans.map(p => p.plan_date))
      const stayDays = daysBetween(dest.arrival_date, dest.departure_date)
      // Find next unplanned date
      let nextDate: string | null = null
      for (let i = 0; i < stayDays; i++) {
        const d = addDays(dest.arrival_date, i)
        if (!existingDates.has(d)) { nextDate = d; break }
      }
      if (!nextDate) {
        alert('All days within this stay already have a plan.')
        setAddingDay(false)
        return
      }
      const plan = await createDailyPlan(destId, {
        plan_date: nextDate,
        day_number: plans.length + 1,
        is_travel_day: nextDate === dest.departure_date,
      })
      setPlans(p => [...p, plan])
    } catch {
      alert('Failed to create day plan')
    } finally {
      setAddingDay(false)
    }
  }

  const handlePlanUpdated = (updated: DailyPlan) => {
    setPlans(ps => ps.map(p => p.id === updated.id ? updated : p))
  }

  const handlePlanDeleted = (planId: string) => {
    setPlans(ps => ps.filter(p => p.id !== planId))
  }

  const totalVisits = plans.reduce((sum, p) => sum + p.visits.length, 0)
  const stayDays = dest ? daysBetween(dest.arrival_date, dest.departure_date) : 0
  const hasAccom = !!(dest?.accommodation_name || dest?.accommodation_checkin_date || dest?.accommodation_url)

  if (loading) {
    return (
      <div className="max-w-2xl mx-auto space-y-4 animate-pulse">
        <div className="h-6 w-32 bg-gray-100 dark:bg-gray-800 rounded" />
        <div className="h-28 bg-gray-100 dark:bg-gray-800 rounded-xl" />
        <div className="h-64 bg-gray-100 dark:bg-gray-800 rounded-xl" />
      </div>
    )
  }

  if (!dest) {
    return (
      <div className="max-w-2xl mx-auto">
        <Link href={`/trips/${tripId}/destinations`} className="inline-flex items-center gap-1.5 text-sm text-gray-500 hover:text-gray-700">
          <ArrowLeft size={14} /> Back to itinerary
        </Link>
        <p className="mt-4 text-gray-400">Destination not found.</p>
      </div>
    )
  }

  return (
    <div className="max-w-2xl mx-auto space-y-5">
      {/* Breadcrumb */}
      <Link href={`/trips/${tripId}/destinations`}
        className="inline-flex items-center gap-1.5 text-sm text-gray-500 hover:text-gray-700 dark:text-gray-400 dark:hover:text-gray-200">
        <ArrowLeft size={14} /> Itinerary
      </Link>

      {/* Header card */}
      <div className="bg-white dark:bg-gray-900 rounded-xl border border-gray-200 dark:border-gray-800 p-5">
        <div className="flex items-start justify-between gap-3">
          <div>
            <div className="flex items-center gap-2">
              <MapPin size={16} className="text-primary-500" />
              <h1 className="text-xl font-bold text-gray-900 dark:text-white">{dest.city}</h1>
              <span className="text-sm text-gray-400">{dest.country}</span>
            </div>
            <div className="flex items-center gap-1.5 text-xs text-gray-400 mt-1">
              <Calendar size={11} />
              {formatDateRange(dest.arrival_date, dest.departure_date)}
              <span>·</span>
              <span>{stayDays} day{stayDays !== 1 ? 's' : ''}</span>
            </div>
            {dest.transport_type && (
              <div className="text-xs text-gray-400 mt-1">
                {TRANSPORT_ICONS[dest.transport_type] ?? '🚶'} Arriving by {dest.transport_type}
              </div>
            )}
          </div>
          <div className="flex flex-col items-end gap-1 text-right shrink-0">
            <span className="text-xs text-gray-400">{plans.length}/{stayDays} days planned</span>
            <span className="text-xs text-gray-400">{totalVisits} visit{totalVisits !== 1 ? 's' : ''}</span>
          </div>
        </div>

        {/* Accommodation summary */}
        {dest.accommodation_name && (
          <div className="mt-3 border-t border-gray-100 dark:border-gray-800 pt-3">
            <button
              onClick={() => setAccomExpanded(v => !v)}
              className="flex items-center gap-2 text-sm text-gray-600 dark:text-gray-400 hover:text-gray-800 dark:hover:text-gray-200 w-full text-left"
            >
              <Bed size={14} /> <span className="font-medium">{dest.accommodation_name}</span>
              {accomExpanded ? <ChevronUp size={12} className="ml-auto" /> : <ChevronDown size={12} className="ml-auto" />}
            </button>
            {accomExpanded && hasAccom && (
              <div className="mt-2 space-y-1 text-xs text-gray-500 dark:text-gray-400 pl-5">
                {dest.accommodation_address && <p>📍 {dest.accommodation_address}</p>}
                {(dest.accommodation_checkin_date || dest.accommodation_checkin_time) && (
                  <p>Check-in: <span className="font-medium text-gray-700 dark:text-gray-300">
                    {dest.accommodation_checkin_date ?? ''}{dest.accommodation_checkin_time ? ` · ${dest.accommodation_checkin_time}` : ''}
                  </span></p>
                )}
                {(dest.accommodation_checkout_date || dest.accommodation_checkout_time) && (
                  <p>Check-out: <span className="font-medium text-gray-700 dark:text-gray-300">
                    {dest.accommodation_checkout_date ?? ''}{dest.accommodation_checkout_time ? ` · ${dest.accommodation_checkout_time}` : ''}
                  </span></p>
                )}
                {dest.accommodation_price != null && (
                  <p>💳 {dest.accommodation_currency} {Number(dest.accommodation_price).toLocaleString('pt-BR', { minimumFractionDigits: 2 })} / night</p>
                )}
                {dest.accommodation_confirmation && (
                  <p>🔑 <span className="font-mono">{dest.accommodation_confirmation}</span></p>
                )}
                {dest.accommodation_url && (
                  <a href={dest.accommodation_url} target="_blank" rel="noopener noreferrer"
                    className="flex items-center gap-1 text-primary-600 dark:text-primary-400 hover:underline">
                    <ExternalLink size={10} /> View booking
                  </a>
                )}
              </div>
            )}
          </div>
        )}
      </div>

      {/* Tabs */}
      <div className="flex gap-1 border-b border-gray-200 dark:border-gray-800">
        {(['plans', 'overview'] as Tab[]).map(t => (
          <button key={t} onClick={() => setTab(t)}
            className={`px-4 py-2 text-sm font-medium border-b-2 -mb-px transition-colors ${
              tab === t
                ? 'border-primary-600 text-primary-700 dark:text-primary-400 dark:border-primary-400'
                : 'border-transparent text-gray-500 dark:text-gray-400 hover:text-gray-700 dark:hover:text-gray-200'
            }`}>
            {t === 'plans' ? `Daily Plans (${plans.length})` : 'Overview'}
          </button>
        ))}
      </div>

      {/* Tab content */}
      {tab === 'overview' && (
        <div className="space-y-4">
          <SpiritualGuideCard
            destId={destId}
            cityName={dest.city}
            cachedGuide={dest.spiritual_guide}
          />
          <div className="grid grid-cols-2 sm:grid-cols-3 gap-3">
            {[
              { label: 'Stay duration', value: `${stayDays} days` },
              { label: 'Days planned', value: `${plans.length} / ${stayDays}` },
              { label: 'Total visits', value: `${totalVisits}` },
            ].map(s => (
              <div key={s.label} className="bg-white dark:bg-gray-900 rounded-xl border border-gray-200 dark:border-gray-800 p-4 text-center">
                <p className="text-2xl font-bold text-gray-900 dark:text-white">{s.value}</p>
                <p className="text-xs text-gray-400 mt-0.5">{s.label}</p>
              </div>
            ))}
          </div>
          {dest.notes && (
            <div className="bg-white dark:bg-gray-900 rounded-xl border border-gray-200 dark:border-gray-800 p-4">
              <p className="text-xs font-semibold text-gray-500 dark:text-gray-400 uppercase tracking-wide mb-2">Notes</p>
              <p className="text-sm text-gray-700 dark:text-gray-300">{dest.notes}</p>
            </div>
          )}
        </div>
      )}

      {tab === 'plans' && (
        <div className="space-y-3">
          {plans.length === 0 ? (
            <div className="text-center py-10 bg-white dark:bg-gray-900 rounded-xl border border-dashed border-gray-300 dark:border-gray-700">
              <Calendar size={32} className="mx-auto text-gray-300 dark:text-gray-600 mb-2" />
              <p className="text-sm text-gray-400">No day plans yet.</p>
              <p className="text-xs text-gray-300 dark:text-gray-600 mt-1">Add your first day to start planning.</p>
            </div>
          ) : (
            plans.map((plan, idx) => (
              <DayPlanCard
                key={plan.id}
                plan={plan}
                defaultExpanded={idx === 0}
                onUpdated={handlePlanUpdated}
                onDeleted={() => handlePlanDeleted(plan.id)}
              />
            ))
          )}

          {plans.length < stayDays && (
            <button
              onClick={handleAddDay}
              disabled={addingDay}
              className="w-full flex items-center justify-center gap-2 py-3 text-sm font-medium text-primary-600 dark:text-primary-400 border border-dashed border-primary-300 dark:border-primary-700 rounded-xl hover:bg-primary-50 dark:hover:bg-primary-900/10 transition-colors disabled:opacity-50"
            >
              <PlusCircle size={16} /> {addingDay ? 'Adding…' : 'Add Next Day'}
            </button>
          )}
        </div>
      )}
    </div>
  )
}
