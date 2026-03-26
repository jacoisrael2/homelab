import Link from 'next/link'
import { notFound } from 'next/navigation'
import { getTrip, getDestinations, getBudgetSummary, getReservations, getDailyAlert } from '@/lib/api'
import { formatDateRange, getStatusColor, progressColor } from '@/lib/utils'
import { ArrowLeft, MapPin, Wallet, Calendar, PlusCircle, Ticket } from 'lucide-react'
import DailyAlertBanner from '@/components/budget/DailyAlertBanner'
import TripChatWidget from '@/components/ai/TripChatWidget'

export default async function TripDetailPage({ params }: { params: { id: string } }) {
  let trip, destinations, summary, reservations, alert
  try {
    ;[trip, destinations, summary, reservations, alert] = await Promise.all([
      getTrip(params.id),
      getDestinations(params.id),
      getBudgetSummary(params.id),
      getReservations(params.id),
      getDailyAlert(params.id),
    ])
  } catch {
    notFound()
  }

  const pct = Math.min(summary.percent_spent, 100)

  return (
    <>
    <div className="max-w-4xl mx-auto space-y-6">
      {/* Breadcrumb */}
      <Link href="/trips" className="inline-flex items-center gap-1.5 text-sm text-gray-500 hover:text-gray-700 dark:text-gray-400 dark:hover:text-gray-200">
        <ArrowLeft size={14} /> All trips
      </Link>

      {/* Daily alert banner — only shown when status != ok */}
      <DailyAlertBanner alert={alert} />

      {/* Header */}
      <div className="bg-white dark:bg-gray-900 rounded-xl border border-gray-200 dark:border-gray-800 p-5">
        <div className="flex items-start justify-between gap-4">
          <div>
            <h1 className="text-2xl font-bold text-gray-900 dark:text-white">{trip.name}</h1>
            {trip.description && (
              <p className="text-sm text-gray-500 dark:text-gray-400 mt-1">{trip.description}</p>
            )}
            <div className="flex items-center gap-1.5 text-sm text-gray-500 dark:text-gray-400 mt-2">
              <Calendar size={14} />
              {formatDateRange(trip.start_date, trip.end_date)}
            </div>
          </div>
          <span className="shrink-0 px-3 py-1 bg-primary-100 dark:bg-primary-900/30 text-primary-700 dark:text-primary-300 rounded-full text-sm font-medium">
            {trip.base_currency_code}
          </span>
        </div>

        {/* Budget bar */}
        <div className="mt-4 space-y-1.5">
          <div className="flex justify-between text-sm">
            <span className="text-gray-500 dark:text-gray-400">
              Spent: <strong className="text-gray-900 dark:text-white">
                {trip.base_currency_code} {summary.total_spent.toLocaleString('pt-BR', { minimumFractionDigits: 2 })}
              </strong>
            </span>
            <span className="text-gray-500 dark:text-gray-400">
              Remaining: <strong className="text-gray-900 dark:text-white">
                {trip.base_currency_code} {summary.remaining.toLocaleString('pt-BR', { minimumFractionDigits: 2 })}
              </strong>
            </span>
          </div>
          <div className="h-2 bg-gray-100 dark:bg-gray-800 rounded-full overflow-hidden">
            <div className={`h-full rounded-full ${progressColor(pct)}`} style={{ width: `${pct}%` }} />
          </div>
          <p className="text-xs text-gray-400 text-right">{pct.toFixed(1)}% of {trip.base_currency_code} {trip.total_budget.toLocaleString()} used</p>
        </div>
      </div>

      {/* Quick nav */}
      <div className="grid grid-cols-2 sm:grid-cols-4 gap-3">
        {[
          { href: `/trips/${params.id}/destinations`,  label: 'Itinerary',     icon: MapPin,   count: `${destinations.length} stops` },
          { href: `/trips/${params.id}/reservations`,  label: 'Reservations',  icon: Ticket,   count: `${reservations.length} saved` },
          { href: `/trips/${params.id}/expenses`,      label: 'Expenses',      icon: Wallet,   count: null },
          { href: `/trips/${params.id}/budget`,        label: 'Budget',        icon: Wallet,   count: null },
        ].map(item => (
          <Link key={item.href} href={item.href}
            className="flex flex-col items-center gap-1 p-4 bg-white dark:bg-gray-900 rounded-xl border border-gray-200 dark:border-gray-800 hover:border-primary-300 dark:hover:border-primary-700 transition-colors">
            <item.icon size={20} className="text-primary-600 dark:text-primary-400" />
            <span className="text-sm font-medium text-gray-700 dark:text-gray-300">{item.label}</span>
            {item.count !== null && (
              <span className="text-xs text-gray-400">{item.count}</span>
            )}
          </Link>
        ))}
      </div>

      {/* Destinations timeline */}
      <div>
        <div className="flex items-center justify-between mb-3">
          <h2 className="text-sm font-semibold text-gray-700 dark:text-gray-300 uppercase tracking-wide">Itinerary</h2>
          <Link href={`/trips/${params.id}/destinations`}
            className="flex items-center gap-1.5 text-sm text-primary-600 dark:text-primary-400 hover:underline">
            <PlusCircle size={14} /> Add city
          </Link>
        </div>
        {destinations.length === 0 ? (
          <div className="text-center py-10 bg-white dark:bg-gray-900 rounded-xl border border-dashed border-gray-300 dark:border-gray-700">
            <MapPin size={32} className="mx-auto text-gray-300 dark:text-gray-600 mb-2" />
            <p className="text-sm text-gray-400">No destinations yet.</p>
          </div>
        ) : (
          <div className="space-y-2">
            {destinations.map((dest, i) => (
              <div key={dest.id} className="flex gap-3">
                <div className="flex flex-col items-center">
                  <div className="w-3 h-3 rounded-full bg-primary-500 mt-1 shrink-0" />
                  {i < destinations.length - 1 && <div className="w-0.5 flex-1 bg-gray-200 dark:bg-gray-700 mt-1" />}
                </div>
                <div className="flex-1 pb-3">
                  <div className="bg-white dark:bg-gray-900 rounded-xl border border-gray-200 dark:border-gray-800 p-3">
                    <div className="flex items-center justify-between">
                      <div>
                        <span className="font-semibold text-gray-900 dark:text-white">{dest.city}</span>
                        <span className="text-xs text-gray-400 ml-1">{dest.country}</span>
                      </div>
                      <span className={`text-xs px-2 py-0.5 rounded-full font-medium ${getStatusColor(dest.status)}`}>
                        {dest.status}
                      </span>
                    </div>
                    <p className="text-xs text-gray-400 mt-0.5">
                      {formatDateRange(dest.arrival_date, dest.departure_date)}
                    </p>
                  </div>
                </div>
              </div>
            ))}
          </div>
        )}
      </div>
    </div>

    <TripChatWidget tripId={params.id} tripName={trip.name} />
    </>
  )
}
