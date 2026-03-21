'use client'

import type { Currency } from '@/lib/types'

interface CurrencySelectorProps {
  currencies: Currency[]
  value: string
  onChange: (code: string) => void
  label?: string
  id?: string
  required?: boolean
}

export default function CurrencySelector({
  currencies,
  value,
  onChange,
  label = 'Currency',
  id = 'currency',
  required,
}: CurrencySelectorProps) {
  const fiats = currencies.filter(c => c.type === 'fiat')
  const stablecoins = currencies.filter(c => c.type === 'stablecoin')

  return (
    <div>
      {label && (
        <label htmlFor={id} className="block text-sm font-medium text-gray-700 dark:text-gray-300 mb-1">
          {label}
        </label>
      )}
      <select
        id={id}
        value={value}
        onChange={e => onChange(e.target.value)}
        required={required}
        className="w-full px-3 py-2 rounded-lg border border-gray-300 dark:border-gray-700 bg-white dark:bg-gray-800 text-gray-900 dark:text-white text-sm focus:outline-none focus:ring-2 focus:ring-primary-500"
      >
        {fiats.length > 0 && (
          <optgroup label="Fiat">
            {fiats.map(c => (
              <option key={c.code} value={c.code}>
                {c.symbol} {c.code} — {c.name}
              </option>
            ))}
          </optgroup>
        )}
        {stablecoins.length > 0 && (
          <optgroup label="Stablecoins (1:1 USD peg)">
            {stablecoins.map(c => (
              <option key={c.code} value={c.code}>
                {c.symbol} — {c.name}
              </option>
            ))}
          </optgroup>
        )}
      </select>
      {stablecoins.some(s => s.code === value) && (
        <p className="mt-1 text-xs text-amber-600 dark:text-amber-400">
          USDC/USDT are treated as 1:1 with USD by default. You can override this in trip settings.
        </p>
      )}
    </div>
  )
}
