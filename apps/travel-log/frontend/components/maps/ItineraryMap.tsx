'use client'
import { useEffect, useRef } from 'react'
import type { Destination } from '@/lib/types'

interface Props {
  destinations: Destination[]
  height?: string
}

const MARKER_COLORS = [
  '#3b82f6', '#10b981', '#f59e0b', '#ef4444',
  '#8b5cf6', '#ec4899', '#06b6d4', '#84cc16',
]

export function ItineraryMap({ destinations, height = '420px' }: Props) {
  const mapRef = useRef<HTMLDivElement>(null)
  const instanceRef = useRef<any>(null)

  const validDests = destinations.filter(d => d.latitude && d.longitude)

  useEffect(() => {
    if (typeof window === 'undefined' || !mapRef.current || validDests.length === 0) return

    import('leaflet').then(L => {
      // Fix default icon paths broken by webpack
      delete (L.Icon.Default.prototype as any)._getIconUrl
      L.Icon.Default.mergeOptions({
        iconRetinaUrl: 'https://unpkg.com/leaflet@1.9.4/dist/images/marker-icon-2x.png',
        iconUrl: 'https://unpkg.com/leaflet@1.9.4/dist/images/marker-icon.png',
        shadowUrl: 'https://unpkg.com/leaflet@1.9.4/dist/images/marker-shadow.png',
      })

      if (instanceRef.current) {
        instanceRef.current.remove()
        instanceRef.current = null
      }
      if (!mapRef.current) return

      const avgLat = validDests.reduce((s, d) => s + d.latitude!, 0) / validDests.length
      const avgLng = validDests.reduce((s, d) => s + d.longitude!, 0) / validDests.length

      const map = L.map(mapRef.current, {
        center: [avgLat, avgLng],
        zoom: 5,
        scrollWheelZoom: false,
      })
      instanceRef.current = map

      L.tileLayer('https://{s}.tile.openstreetmap.org/{z}/{x}/{y}.png', {
        attribution: '© <a href="https://www.openstreetmap.org/copyright">OpenStreetMap</a> contributors',
        maxZoom: 18,
      }).addTo(map)

      validDests.forEach((dest, index) => {
        const color = MARKER_COLORS[index % MARKER_COLORS.length]

        const icon = L.divIcon({
          className: '',
          iconSize: [36, 44],
          iconAnchor: [18, 44],
          popupAnchor: [0, -44],
          html: `
            <div style="position:relative;width:36px;height:44px;">
              <div style="
                width:36px;height:36px;
                background:${color};
                border-radius:50% 50% 50% 0;
                transform:rotate(-45deg);
                border:3px solid white;
                box-shadow:0 2px 8px rgba(0,0,0,0.35);
              "></div>
              <span style="
                position:absolute;top:4px;left:0;right:0;
                text-align:center;
                color:white;font-weight:700;font-size:14px;
                font-family:-apple-system,sans-serif;
              ">${index + 1}</span>
            </div>
          `,
        })

        const arrDate = dest.arrival_date
          ? new Date(dest.arrival_date + 'T12:00').toLocaleDateString('pt-BR', { day: '2-digit', month: 'short' })
          : ''
        const depDate = dest.departure_date
          ? new Date(dest.departure_date + 'T12:00').toLocaleDateString('pt-BR', { day: '2-digit', month: 'short' })
          : ''

        const mapsLink = dest.google_maps_link
          ?? `https://www.google.com/maps/search/?api=1&query=${encodeURIComponent(dest.city + ', ' + dest.country)}`
        const navLink = dest.directions_link
          ?? `https://maps.google.com/?q=${encodeURIComponent(dest.city + ', ' + dest.country)}`

        const popup = `
          <div style="min-width:210px;font-family:-apple-system,sans-serif;">
            <div style="display:flex;align-items:center;gap:8px;margin-bottom:8px;">
              <div style="
                width:26px;height:26px;border-radius:50%;
                background:${color};color:white;
                display:flex;align-items:center;justify-content:center;
                font-weight:700;font-size:12px;flex-shrink:0;
              ">${index + 1}</div>
              <strong style="font-size:15px;color:#1e293b;">${dest.city}</strong>
            </div>
            <p style="margin:0 0 3px;color:#64748b;font-size:12px;">🌍 ${dest.country}</p>
            ${arrDate ? `<p style="margin:0 0 3px;color:#64748b;font-size:12px;">📅 ${arrDate} → ${depDate}</p>` : ''}
            ${dest.accommodation_name ? `<p style="margin:0 0 3px;color:#64748b;font-size:12px;">🏨 ${dest.accommodation_name}</p>` : ''}
            <div style="display:flex;gap:6px;margin-top:10px;">
              <a href="${mapsLink}" target="_blank" rel="noopener"
                style="flex:1;display:flex;align-items:center;justify-content:center;gap:4px;
                  padding:6px 10px;border-radius:8px;background:#1a73e8;color:white;
                  text-decoration:none;font-size:11px;font-weight:600;">
                🗺️ Maps
              </a>
              <a href="${navLink}" target="_blank" rel="noopener"
                style="flex:1;display:flex;align-items:center;justify-content:center;gap:4px;
                  padding:6px 10px;border-radius:8px;background:#34a853;color:white;
                  text-decoration:none;font-size:11px;font-weight:600;">
                🧭 Rota
              </a>
            </div>
          </div>
        `

        L.marker([dest.latitude!, dest.longitude!], { icon })
          .addTo(map)
          .bindPopup(popup, { maxWidth: 260 })
      })

      if (validDests.length >= 2) {
        const points = validDests.map(d => [d.latitude!, d.longitude!] as [number, number])
        L.polyline(points, { color: '#6366f1', weight: 2.5, opacity: 0.55, dashArray: '8 6' }).addTo(map)
      }

      if (validDests.length === 1) {
        map.setView([validDests[0].latitude!, validDests[0].longitude!], 10)
      } else {
        const bounds = L.latLngBounds(validDests.map(d => [d.latitude!, d.longitude!] as [number, number]))
        map.fitBounds(bounds, { padding: [40, 40] })
      }
    })

    return () => {
      instanceRef.current?.remove()
      instanceRef.current = null
    }
  }, [validDests.map(d => d.id).join(',')])

  if (validDests.length === 0) {
    return (
      <div className="flex flex-col items-center justify-center gap-3 py-12 bg-gray-50 dark:bg-gray-800/50 rounded-xl border border-dashed border-gray-200 dark:border-gray-700 text-center">
        <span className="text-4xl">🗺️</span>
        <p className="text-sm font-medium text-gray-600 dark:text-gray-300">Sem coordenadas</p>
        <p className="text-xs text-gray-400 dark:text-gray-500 max-w-xs">
          Clique em "Geocodificar" para buscar as coordenadas automaticamente via OpenStreetMap.
        </p>
      </div>
    )
  }

  return (
    <div className="rounded-xl overflow-hidden border border-gray-200 dark:border-gray-700 shadow-sm">
      <link rel="stylesheet" href="https://unpkg.com/leaflet@1.9.4/dist/leaflet.css" />
      <div ref={mapRef} style={{ height, width: '100%' }} />
    </div>
  )
}
