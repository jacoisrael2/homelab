'use client'

import { useEffect, useState } from 'react'
import dynamic from 'next/dynamic'
import Link from 'next/link'
import { ArrowLeft, PlusCircle, Map, List, RefreshCw, Navigation, ExternalLink } from 'lucide-react'
import DestinationCard from '@/components/destinations/DestinationCard'
import DestinationForm from '@/components/destinations/DestinationForm'
import { getDestinations, geocodeAllDestinations } from '@/lib/api'
import type { Destination } from '@/lib/types'

// Leaflet requires window/document — load only on the client
const ItineraryMap = dynamic(
  () => import('@/components/maps/ItineraryMap').then(m => m.ItineraryMap),
  { ssr: false, loading: () => <div className="h-[420px] bg-gray-100 dark:bg-gray-800 rounded-xl animate-pulse" /> }
)

const MARKER_COLORS = [
  'bg-blue-500', 'bg-emerald-500', 'bg-amber-500', 'bg-red-500',
  'bg-violet-500', 'bg-pink-500', 'bg-cyan-500', 'bg-lime-500',
]

export default function DestinationsPage({ params }: { params: { id: string } }) {
  const tripId = params.id
  const [destinations, setDestinations] = useState<Destination[]>([])
  const [loading, setLoading] = useState(true)
  const [showForm, setShowForm] = useState(false)
  const [editing, setEditing] = useState<Destination | null>(null)
  const [viewMode, setViewMode] = useState<'list' | 'map'>('list')
  const [geocoding, setGeocoding] = useState(false)
  const [geocodeMsg, setGeocodeMsg] = useState('')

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

  const handleGeocodeAll = async () => {
    setGeocoding(true)
    setGeocodeMsg('')
    try {
      const result = await geocodeAllDestinations(tripId)
      setGeocodeMsg(`✅ ${result.updated} de ${result.total} destinos geocodificados`)
      load()
    } catch {
      setGeocodeMsg('❌ Erro ao geocodificar — tente novamente')
    } finally {
      setGeocoding(false)
    }
  }

  const missingCoords = destinations.some(d => !d.latitude || !d.longitude)

  return (
    <div className="max-w-3xl mx-auto space-y-5">
      {/* Header */}
      <div className="flex items-center justify-between gap-2 flex-wrap">
        <Link href={`/trips/${tripId}`} className="inline-flex items-center gap-1.5 text-sm text-gray-500 hover:text-gray-700 dark:hover:text-gray-200">
          <ArrowLeft size={14} /> Back to trip
        </Link>
        <div className="flex items-center gap-2 flex-wrap">
          {/* List / Map toggle */}
          <div className="flex bg-gray-100 dark:bg-gray-800 rounded-lg p-0.5">
            <button
              onClick={() => setViewMode('list')}
              className={`flex items-center gap-1.5 px-3 py-1.5 rounded-md text-xs font-medium transition-all ${
                viewMode === 'list'
                  ? 'bg-white dark:bg-gray-700 shadow text-gray-800 dark:text-white'
                  : 'text-gray-500 dark:text-gray-400'
              }`}
            >
              <List size={13} /> Lista
            </button>
            <button
              onClick={() => setViewMode('map')}
              className={`flex items-center gap-1.5 px-3 py-1.5 rounded-md text-xs font-medium transition-all ${
                viewMode === 'map'
                  ? 'bg-white dark:bg-gray-700 shadow text-gray-800 dark:text-white'
                  : 'text-gray-500 dark:text-gray-400'
              }`}
            >
              <Map size={13} /> Mapa
            </button>
          </div>

          {/* Geocode button — only when some destination is missing coordinates */}
          {missingCoords && (
            <button
              onClick={handleGeocodeAll}
              disabled={geocoding}
              className="flex items-center gap-1.5 px-3 py-1.5 rounded-lg text-xs font-medium bg-amber-50 dark:bg-amber-900/30 text-amber-700 dark:text-amber-400 hover:bg-amber-100 dark:hover:bg-amber-900/50 border border-amber-200 dark:border-amber-800 transition-colors disabled:opacity-60"
            >
              <RefreshCw size={12} className={geocoding ? 'animate-spin' : ''} />
              {geocoding ? 'Buscando…' : 'Geocodificar'}
            </button>
          )}

          <button
            onClick={() => { setShowForm(true); setEditing(null) }}
            className="flex items-center gap-2 px-3 py-2 bg-primary-600 text-white rounded-lg hover:bg-primary-700 text-sm font-medium"
          >
            <PlusCircle size={15} /> Add City
          </button>
        </div>
      </div>

      <h1 className="text-xl font-bold text-gray-900 dark:text-white">Itinerary</h1>

      {/* Geocode feedback */}
      {geocodeMsg && (
        <div className={`text-sm px-4 py-2.5 rounded-lg ${
          geocodeMsg.startsWith('✅')
            ? 'bg-emerald-50 dark:bg-emerald-900/30 text-emerald-700 dark:text-emerald-400'
            : 'bg-red-50 dark:bg-red-900/30 text-red-700 dark:text-red-400'
        }`}>
          {geocodeMsg}
        </div>
      )}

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
      ) : viewMode === 'map' ? (
        /* ── MAP VIEW ── */
        <div className="space-y-6">
          <div>
            <h2 className="text-sm font-semibold text-gray-700 dark:text-gray-300 mb-3 flex items-center gap-2">
              <Map size={15} className="text-violet-500" /> Roteiro Completo
            </h2>
            <ItineraryMap destinations={destinations} height="420px" />
          </div>

          <div>
            <h2 className="text-sm font-semibold text-gray-700 dark:text-gray-300 mb-3 flex items-center gap-2">
              <Navigation size={15} className="text-blue-500" /> Por Cidade
            </h2>
            <div className="grid grid-cols-1 sm:grid-cols-2 gap-3">
              {destinations.map((dest, idx) => {
                const color = MARKER_COLORS[idx % MARKER_COLORS.length]
                const hasCoords = !!(dest.latitude && dest.longitude)
                const mapsLink = dest.google_maps_link
                  ?? `https://www.google.com/maps/search/?api=1&query=${encodeURIComponent(dest.city + ', ' + dest.country)}`
                const navLink = dest.directions_link
                  ?? `https://maps.google.com/?q=${encodeURIComponent(dest.city + ', ' + dest.country)}`

                return (
                  <div key={dest.id} className="bg-white dark:bg-gray-900 rounded-xl border border-gray-200 dark:border-gray-800 overflow-hidden">
                    {hasCoords ? (
                      <div className="relative h-32">
                        <iframe
                          src={`https://www.openstreetmap.org/export/embed.html?bbox=${dest.longitude! - 0.08},${dest.latitude! - 0.08},${dest.longitude! + 0.08},${dest.latitude! + 0.08}&layer=mapnik&marker=${dest.latitude},${dest.longitude}`}
                          className="w-full h-full border-0"
                          title={`Mapa de ${dest.city}`}
                          loading="lazy"
                        />
                        <div className={`absolute top-2 left-2 w-7 h-7 ${color} rounded-full flex items-center justify-center text-white font-bold text-xs shadow-md`}>
                          {idx + 1}
                        </div>
                      </div>
                    ) : (
                      <div className="h-20 bg-gradient-to-br from-gray-100 to-gray-200 dark:from-gray-800 dark:to-gray-700 flex items-center justify-center relative">
                        <span className="text-2xl opacity-30">🗺️</span>
                        <div className={`absolute top-2 left-2 w-7 h-7 ${color} rounded-full flex items-center justify-center text-white font-bold text-xs`}>
                          {idx + 1}
                        </div>
                      </div>
                    )}
                    <div className="p-3">
                      <div className="flex items-center justify-between mb-2.5">
                        <div>
                          <p className="font-semibold text-sm text-gray-900 dark:text-white">{dest.city}</p>
                          <p className="text-xs text-gray-400">{dest.country}</p>
                        </div>
                        {!hasCoords && (
                          <span className="text-xs bg-amber-50 dark:bg-amber-900/30 text-amber-600 dark:text-amber-400 px-2 py-0.5 rounded-full border border-amber-200 dark:border-amber-800">
                            sem coords
                          </span>
                        )}
                      </div>
                      <div className="flex gap-2">
                        <a href={mapsLink} target="_blank" rel="noopener noreferrer"
                          className="flex-1 flex items-center justify-center gap-1 py-2 rounded-lg bg-blue-500 hover:bg-blue-600 text-white text-xs font-semibold transition-colors">
                          <ExternalLink size={11} /> Maps
                        </a>
                        <a href={navLink} target="_blank" rel="noopener noreferrer"
                          className="flex-1 flex items-center justify-center gap-1 py-2 rounded-lg bg-emerald-500 hover:bg-emerald-600 text-white text-xs font-semibold transition-colors">
                          <Navigation size={11} /> Rota
                        </a>
                      </div>
                    </div>
                  </div>
                )
              })}
            </div>
          </div>
        </div>
      ) : (
        /* ── LIST VIEW ── */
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
