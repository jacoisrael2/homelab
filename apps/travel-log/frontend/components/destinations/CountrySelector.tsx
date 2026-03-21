'use client'

import { useState, useEffect, useRef } from 'react'

interface Country {
  code: string
  name: string
  emoji: string
}

interface Props {
  value: string
  onChange: (code: string, name: string) => void
  className?: string
}

export default function CountrySelector({ value, onChange, className }: Props) {
  const [query, setQuery] = useState(value || '')
  const [countries, setCountries] = useState<Country[]>([])
  const [filtered, setFiltered] = useState<Country[]>([])
  const [open, setOpen] = useState(false)
  const ref = useRef<HTMLDivElement>(null)

  useEffect(() => {
    fetch(`${process.env.NEXT_PUBLIC_API_URL}/world/countries`)
      .then(r => r.json())
      .then(setCountries)
      .catch(console.error)
  }, [])

  useEffect(() => {
    setQuery(value || '')
  }, [value])

  useEffect(() => {
    if (!query) { setFiltered([]); return }
    const q = query.toLowerCase()
    setFiltered(countries.filter(c => c.name.toLowerCase().includes(q)).slice(0, 10))
  }, [query, countries])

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
        placeholder="Search country…"
        autoComplete="off"
        className={className}
        onChange={e => { setQuery(e.target.value); setOpen(true) }}
        onFocus={() => query && setOpen(true)}
      />
      {open && filtered.length > 0 && (
        <ul className="absolute z-50 w-full mt-1 max-h-60 overflow-auto bg-white dark:bg-gray-800 border border-gray-200 dark:border-gray-700 rounded-lg shadow-lg text-sm">
          {filtered.map(c => (
            <li key={c.code}>
              <button
                type="button"
                className="w-full text-left px-3 py-2 hover:bg-gray-100 dark:hover:bg-gray-700 flex items-center gap-2 text-gray-900 dark:text-white"
                onMouseDown={() => {
                  setQuery(c.name)
                  setOpen(false)
                  onChange(c.code, c.name)
                }}
              >
                <span>{c.emoji}</span>
                <span>{c.name}</span>
              </button>
            </li>
          ))}
        </ul>
      )}
    </div>
  )
}
