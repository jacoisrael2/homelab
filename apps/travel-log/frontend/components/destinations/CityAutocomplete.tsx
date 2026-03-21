'use client'

import { useState, useEffect, useRef } from 'react'

interface CityResult {
  city: string
  country: string
  country_code: string
  emoji: string
  latitude: number | null
  longitude: number | null
}

interface Props {
  countryCode: string
  value: string
  onChange: (city: string, lat: number | null, lng: number | null) => void
  disabled?: boolean
  className?: string
}

export default function CityAutocomplete({ countryCode, value, onChange, disabled, className }: Props) {
  const [query, setQuery] = useState(value || '')
  const [results, setResults] = useState<CityResult[]>([])
  const [open, setOpen] = useState(false)
  const ref = useRef<HTMLDivElement>(null)
  const timer = useRef<ReturnType<typeof setTimeout>>()

  useEffect(() => {
    setQuery(value || '')
  }, [value])

  const search = (q: string) => {
    if (q.length < 2) { setResults([]); setOpen(false); return }
    const base = process.env.NEXT_PUBLIC_API_URL
    const url = countryCode
      ? `${base}/world/cities?country_code=${countryCode}&q=${encodeURIComponent(q)}&limit=10`
      : `${base}/world/search?q=${encodeURIComponent(q)}&limit=10`
    fetch(url)
      .then(r => r.json())
      .then((data: CityResult[]) => { setResults(data); setOpen(data.length > 0) })
      .catch(console.error)
  }

  useEffect(() => {
    clearTimeout(timer.current)
    timer.current = setTimeout(() => search(query), 300)
    return () => clearTimeout(timer.current)
  }, [query, countryCode])

  useEffect(() => {
    const handler = (e: MouseEvent) => {
      if (ref.current && !ref.current.contains(e.target as Node)) setOpen(false)
    }
    document.addEventListener('mousedown', handler)
    return () => document.removeEventListener('mousedown', handler)
  }, [])

  return (
    <div ref={ref} className="relative">
      <input
        type="text"
        value={query}
        disabled={disabled}
        placeholder={disabled ? 'Select a country first…' : 'Search city…'}
        autoComplete="off"
        className={`${className ?? ''} disabled:opacity-50 disabled:cursor-not-allowed`}
        onChange={e => setQuery(e.target.value)}
        onFocus={() => query.length >= 2 && setOpen(true)}
      />
      {open && results.length > 0 && (
        <ul className="absolute z-50 w-full mt-1 max-h-60 overflow-auto bg-white dark:bg-gray-800 border border-gray-200 dark:border-gray-700 rounded-lg shadow-lg text-sm">
          {results.map((r, i) => (
            <li key={i}>
              <button
                type="button"
                className="w-full text-left px-3 py-2 hover:bg-gray-100 dark:hover:bg-gray-700 text-gray-900 dark:text-white"
                onMouseDown={() => {
                  setQuery(r.city)
                  setOpen(false)
                  onChange(r.city, r.latitude, r.longitude)
                }}
              >
                <span className="font-medium">{r.city}</span>
                {!countryCode && (
                  <span className="text-gray-400 text-xs ml-2">{r.emoji} {r.country}</span>
                )}
              </button>
            </li>
          ))}
        </ul>
      )}
    </div>
  )
}
