import { clsx, type ClassValue } from 'clsx'
import { format, parseISO } from 'date-fns'

export function cn(...inputs: ClassValue[]) {
  return clsx(inputs)
}

export function formatCurrency(amount: number, symbol: string): string {
  return `${symbol} ${amount.toLocaleString('en-US', { minimumFractionDigits: 2, maximumFractionDigits: 2 })}`
}

export function formatDate(dateString: string): string {
  try {
    return format(parseISO(dateString), 'MMM d, yyyy')
  } catch {
    return dateString
  }
}

export function formatDateRange(start: string, end: string): string {
  return `${formatDate(start)} → ${formatDate(end)}`
}

export function getStatusColor(status: 'upcoming' | 'current' | 'completed'): string {
  switch (status) {
    case 'upcoming':  return 'bg-blue-100 text-blue-800 dark:bg-blue-900/30 dark:text-blue-300'
    case 'current':   return 'bg-emerald-100 text-emerald-800 dark:bg-emerald-900/30 dark:text-emerald-300'
    case 'completed': return 'bg-gray-100 text-gray-600 dark:bg-gray-800 dark:text-gray-400'
  }
}

export function getStatusDot(status: 'upcoming' | 'current' | 'completed'): string {
  switch (status) {
    case 'upcoming':  return 'bg-blue-500'
    case 'current':   return 'bg-emerald-500'
    case 'completed': return 'bg-gray-400'
  }
}

export function progressColor(pct: number): string {
  if (pct < 60) return 'bg-emerald-500'
  if (pct < 85) return 'bg-amber-500'
  return 'bg-red-500'
}
