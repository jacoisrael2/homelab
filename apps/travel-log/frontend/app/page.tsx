import Link from 'next/link'
import { getTrips } from '@/lib/api'
import { formatDateRange } from '@/lib/utils'
import { PlusCircle, Map, Wallet, Calendar } from 'lucide-react'
import type { Trip } from '@/lib/types'

async function getData() {
  try {
    const trips = await getTrips()
    return { trips, error: null }
  } catch {
    return { trips: [] as Trip[], error: 'Could not connect to backend' }
  }
}

export default async function DashboardPage() {
  const { trips, error } = await getData()

  const totalBudget = trips.reduce((sum, t) => sum + t.total_budget, 0)
  const recent = trips.slice(0, 3)

  return (
    <div className="max-w-4xl mx-auto space-y-6">
      {/* Header */}
      <div className="flex items-center justify-between">
        <div>
          <h1 className="text-2xl font-bold text-gray-900 dark:text-white">Dashboard</h1>
          <p className="text-sm text-gray-500 dark:text-gray-400">Welcome back to TravelLog</p>
        </div>
        <Link
          href="/trips/new"
          className="flex items-center gap-2 px-4 py-2 bg-primary-600 text-white rounded-lg hover:bg-primary-700 text-sm font-medium"
        >
          <PlusCircle size={16} />
          New Trip
        </Link>
      </div>

      {error && (
        <div className="p-4 bg-red-50 dark:bg-red-900/20 border border-red-200 dark:border-red-800 rounded-lg text-red-700 dark:text-red-300 text-sm">
          {error}
        </div>
      )}

      {/* Stats */}
      <div className="grid grid-cols-1 sm:grid-cols-3 gap-4">
        <div className="bg-white dark:bg-gray-900 rounded-xl p-4 border border-gray-200 dark:border-gray-800">
          <div className="flex items-center gap-3">
            <div className="w-10 h-10 bg-primary-100 dark:bg-primary-900/30 rounded-lg flex items-center justify-center">
              <Map size={20} className="text-primary-600 dark:text-primary-400" />
            </div>
            <div>
              <p className="text-2xl font-bold text-gray-900 dark:text-white">{trips.length}</p>
              <p className="text-xs text-gray-500 dark:text-gray-400">Total Trips</p>
            </div>
          </div>
        </div>
        <div className="bg-white dark:bg-gray-900 rounded-xl p-4 border border-gray-200 dark:border-gray-800">
          <div className="flex items-center gap-3">
            <div className="w-10 h-10 bg-emerald-100 dark:bg-emerald-900/30 rounded-lg flex items-center justify-center">
              <Calendar size={20} className="text-emerald-600 dark:text-emerald-400" />
            </div>
            <div>
              <p className="text-2xl font-bold text-gray-900 dark:text-white">
                {trips.filter(t => new Date(t.start_date) <= new Date() && new Date(t.end_date) >= new Date()).length}
              </p>
              <p className="text-xs text-gray-500 dark:text-gray-400">Active Trips</p>
            </div>
          </div>
        </div>
        <div className="bg-white dark:bg-gray-900 rounded-xl p-4 border border-gray-200 dark:border-gray-800">
          <div className="flex items-center gap-3">
            <div className="w-10 h-10 bg-amber-100 dark:bg-amber-900/30 rounded-lg flex items-center justify-center">
              <Wallet size={20} className="text-amber-600 dark:text-amber-400" />
            </div>
            <div>
              <p className="text-2xl font-bold text-gray-900 dark:text-white">
                {trips.length > 0
                  ? `${trips[0]?.base_currency_code} ${totalBudget.toLocaleString()}`
                  : '—'}
              </p>
              <p className="text-xs text-gray-500 dark:text-gray-400">Total Budget</p>
            </div>
          </div>
        </div>
      </div>

      {/* Recent trips */}
      <div>
        <div className="flex items-center justify-between mb-3">
          <h2 className="text-sm font-semibold text-gray-700 dark:text-gray-300 uppercase tracking-wide">
            Recent Trips
          </h2>
          <Link href="/trips" className="text-sm text-primary-600 dark:text-primary-400 hover:underline">
            View all
          </Link>
        </div>

        {recent.length === 0 ? (
          <div className="text-center py-12 bg-white dark:bg-gray-900 rounded-xl border border-dashed border-gray-300 dark:border-gray-700">
            <Map size={40} className="mx-auto text-gray-300 dark:text-gray-600 mb-3" />
            <p className="text-gray-500 dark:text-gray-400 mb-4">No trips yet. Start planning!</p>
            <Link
              href="/trips/new"
              className="inline-flex items-center gap-2 px-4 py-2 bg-primary-600 text-white rounded-lg hover:bg-primary-700 text-sm font-medium"
            >
              <PlusCircle size={16} />
              Create your first trip
            </Link>
          </div>
        ) : (
          <div className="space-y-3">
            {recent.map(trip => (
              <Link
                key={trip.id}
                href={`/trips/${trip.id}`}
                className="block bg-white dark:bg-gray-900 rounded-xl border border-gray-200 dark:border-gray-800 p-4 hover:border-primary-300 dark:hover:border-primary-700 transition-colors"
              >
                <div className="flex items-center justify-between">
                  <div>
                    <p className="font-semibold text-gray-900 dark:text-white">{trip.name}</p>
                    <p className="text-xs text-gray-500 dark:text-gray-400 mt-0.5">
                      {formatDateRange(trip.start_date, trip.end_date)}
                    </p>
                  </div>
                  <div className="text-right">
                    <p className="text-sm font-medium text-gray-900 dark:text-white">
                      {trip.base_currency_code} {trip.total_budget.toLocaleString()}
                    </p>
                    <p className="text-xs text-gray-400">budget</p>
                  </div>
                </div>
              </Link>
            ))}
          </div>
        )}
      </div>
    </div>
  )
}
