'use client'

import { useEffect, useState } from 'react'
import Link from 'next/link'
import { ArrowLeft, PlusCircle } from 'lucide-react'
import DestinationCard from '@/components/destinations/DestinationCard'
import DestinationForm from '@/components/destinations/DestinationForm'
import { getDestinations } from '@/lib/api'
import type { Destination } from '@/lib/types'

export default function DestinationsPage({ params }: { params: { id: string } }) {
  const tripId = params.id
  const [destinations, setDestinations] = useState<Destination[]>([])
  const [loading, setLoading] = useState(true)
  const [showForm, setShowForm] = useState(false)
  const [editing, setEditing] = useState<Destination | null>(null)

  const load = async () => {
    try {
      const data = await getDestinations(tripId)
      setDestinations(data)
    } catch { /* ignore */ }
    finally { setLoading(false) }
  }

  useEffect(() => { load() }, [tripId])

  const handleSaved = () => {
    setShowForm(false)
    setEditing(null)
    load()
  }

  return (
    <div className="max-w-2xl mx-auto space-y-5">
      <div className="flex items-center justify-between">
        <Link href={`/trips/${tripId}`} className="inline-flex items-center gap-1.5 text-sm text-gray-500 hover:text-gray-700 dark:hover:text-gray-200">
          <ArrowLeft size={14} /> Back to trip
        </Link>
        <button onClick={() => { setShowForm(true); setEditing(null) }}
          className="flex items-center gap-2 px-3 py-2 bg-primary-600 text-white rounded-lg hover:bg-primary-700 text-sm font-medium">
          <PlusCircle size={15} /> Add City
        </button>
      </div>

      <h1 className="text-xl font-bold text-gray-900 dark:text-white">Itinerary</h1>

      {/* Form modal */}
      {(showForm || editing) && (
        <div className="bg-white dark:bg-gray-900 rounded-xl border border-gray-200 dark:border-gray-800 p-5">
          <h2 className="text-base font-semibold text-gray-900 dark:text-white mb-4">
            {editing ? 'Edit Destination' : 'New Destination'}
          </h2>
          <DestinationForm
            tripId={tripId}
            destination={editing ?? undefined}
            onSaved={handleSaved}
            onCancel={() => { setShowForm(false); setEditing(null) }}
          />
        </div>
      )}

      {loading ? (
        <div className="space-y-3">
          {[1, 2, 3].map(i => <div key={i} className="h-24 bg-gray-100 dark:bg-gray-800 rounded-xl animate-pulse" />)}
        </div>
      ) : destinations.length === 0 && !showForm ? (
        <div className="text-center py-12 bg-white dark:bg-gray-900 rounded-xl border border-dashed border-gray-300 dark:border-gray-700">
          <p className="text-gray-400 dark:text-gray-500 text-sm">No cities added yet.</p>
        </div>
      ) : (
        <div className="grid grid-cols-1 sm:grid-cols-2 gap-3">
          {destinations.map(dest => (
            <DestinationCard
              key={dest.id}
              destination={dest}
              tripId={tripId}
              onEdit={() => setEditing(dest)}
              onDeleted={load}
            />
          ))}
        </div>
      )}
    </div>
  )
}
