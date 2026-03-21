'use client'

import { useState, useRef, useEffect, useCallback } from 'react'
import { searchWorldCities, searchWorldGlobal } from '@/lib/api'
import type { WorldCity } from '@/lib/types'

interface Props {
  countryCode: string   // empty string = global search
  value: string
  onChange: (city: string) => void
  onSelect: (result: WorldCity) => void
  placeholder?: string
  required?: boolean
  className?: string
}

export default function CityAutocomplete({
  countryCode,
  value,
  onChange,
  onSelect,
  placeholder = 'Search city…',
  required,
  className,
}: Props) {
  const [results, setResults] = useState<WorldCity[]>([])
  const [open, setOpen] = useState(false)
  const [loading, setLoading] = useState(false)
  const timerRef = useRef<ReturnType<typeof setTimeout> | null>(null)
  const containerRef = useRef<HTMLDivElement>(null)

  const search = useCallback(async (q: string) => {
    if (q.length < 2) { setResults([]); setOpen(false); return }
    setLoading(true)
    try {
      const data = countryCode
        ? await searchWorldCities(countryCode, q)
        : await searchWorldGlobal(q)
      setResults(data)
      setOpen(data.length > 0)
    } catch {
      setResults([])
    } finally {
      setLoading(false)
    }
  }, [countryCode])

  const handleInput = (e: React.ChangeEvent<HTMLInputElement>) => {
    const q = e.target.value
    onChange(q)
    if (timerRef.current) clearTimeout(timerRef.current)
    timerRef.current = setTimeout(() => search(q), 280)
  }

  const handleSelect = (city: WorldCity) => {
    onSelect(city)
    setOpen(false)
    setResults([])
  }

  // Close dropdown when clicking outside
  useEffect(() => {
    const handler = (e: MouseEvent) => {
      if (containerRef.current && !containerRef.current.contains(e.target as Node)) {
        setOpen(false)
      }
    }
    document.addEventListener('mousedown', handler)
    return () => document.removeEventListener('mousedown', handler)
  }, [])

  return (
    <div ref={containerRef} className="relative">
      <input
        type="text"
        required={required}
        value={value}
        onChange={handleInput}
        onFocus={() => results.length > 0 && setOpen(true)}
        placeholder={placeholder}
        autoComplete="off"
        className={className}
      />
      {loading && (
        <span className="absolute right-2 top-1/2 -translate-y-1/2 text-xs text-gray-400">…</span>
      )}
      {open && results.length > 0 && (
        <ul className="absolute z-50 mt-1 w-full bg-white dark:bg-gray-800 border border-gray-200 dark:border-gray-700 rounded-lg shadow-lg max-h-52 overflow-y-auto text-sm">
          {results.map((r, i) => (
            <li key={i}>
              <button
                type="button"
                onMouseDown={() => handleSelect(r)}
                className="w-full text-left px-3 py-2 hover:bg-gray-100 dark:hover:bg-gray-700"
              >
                <span className="font-medium text-gray-900 dark:text-white">{r.city}</span>
                <span className="ml-1.5 text-xs text-gray-400">{r.emoji} {r.country}</span>
              </button>
            </li>
          ))}
        </ul>
      )}
    </div>
  )
}
