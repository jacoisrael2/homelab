'use client'

import { useState } from 'react'
import {
  PieChart, Pie, Cell, Tooltip, Legend, ResponsiveContainer,
  BarChart, Bar, XAxis, YAxis, CartesianGrid,
  LineChart, Line,
} from 'recharts'
import type { BudgetSummary, DailySummary } from '@/lib/types'

type ChartTab = 'category' | 'destination' | 'daily'

interface BudgetChartProps {
  summary: BudgetSummary
  dailySummaries: DailySummary[]
}

export default function BudgetChart({ summary, dailySummaries }: BudgetChartProps) {
  const [tab, setTab] = useState<ChartTab>('category')

  const tabs: { key: ChartTab; label: string }[] = [
    { key: 'category',    label: 'Por Categoria' },
    { key: 'destination', label: 'Por Cidade' },
    { key: 'daily',       label: 'Diário' },
  ]

  const categoryData = summary.by_category
    .filter(c => c.total_spent > 0)
    .map(c => ({ name: `${c.icon} ${c.category_name}`, value: c.total_spent, color: c.color }))

  const destinationData = summary.by_destination
    .filter(d => d.total_spent > 0)
    .map(d => ({ name: d.city, value: d.total_spent }))

  const dailyData = dailySummaries.map(d => ({
    date: d.expense_date,
    total: d.total_in_base,
  }))

  return (
    <div className="bg-white dark:bg-gray-900 rounded-xl border border-gray-200 dark:border-gray-800 p-4">
      {/* Tab switcher */}
      <div className="flex gap-1 mb-4 bg-gray-100 dark:bg-gray-800 rounded-lg p-1 w-fit">
        {tabs.map(t => (
          <button
            key={t.key}
            onClick={() => setTab(t.key)}
            className={`px-3 py-1.5 rounded-md text-xs font-medium transition-colors ${
              tab === t.key
                ? 'bg-white dark:bg-gray-700 text-gray-900 dark:text-white shadow-sm'
                : 'text-gray-500 dark:text-gray-400 hover:text-gray-700 dark:hover:text-gray-200'
            }`}
          >
            {t.label}
          </button>
        ))}
      </div>

      <div className="h-64">
        <ResponsiveContainer width="100%" height="100%">
          {tab === 'category' ? (
            <PieChart>
              <Pie data={categoryData} dataKey="value" nameKey="name" cx="50%" cy="50%" outerRadius={90} label={({ name, percent }) => `${(percent * 100).toFixed(0)}%`}>
                {categoryData.map((entry, i) => (
                  <Cell key={i} fill={entry.color} />
                ))}
              </Pie>
              <Tooltip formatter={(v: number) => [`${summary.base_currency_code} ${v.toFixed(2)}`, '']} />
              <Legend />
            </PieChart>
          ) : tab === 'destination' ? (
            <BarChart data={destinationData} margin={{ top: 5, right: 10, left: 0, bottom: 5 }}>
              <CartesianGrid strokeDasharray="3 3" className="stroke-gray-200 dark:stroke-gray-700" />
              <XAxis dataKey="name" tick={{ fontSize: 12 }} />
              <YAxis tick={{ fontSize: 12 }} />
              <Tooltip formatter={(v: number) => [`${summary.base_currency_code} ${v.toFixed(2)}`, 'Spent']} />
              <Bar dataKey="value" fill="#6366f1" radius={[4, 4, 0, 0]} />
            </BarChart>
          ) : (
            <LineChart data={dailyData} margin={{ top: 5, right: 10, left: 0, bottom: 5 }}>
              <CartesianGrid strokeDasharray="3 3" className="stroke-gray-200 dark:stroke-gray-700" />
              <XAxis dataKey="date" tick={{ fontSize: 11 }} />
              <YAxis tick={{ fontSize: 12 }} />
              <Tooltip formatter={(v: number) => [`${summary.base_currency_code} ${v.toFixed(2)}`, 'Spent']} />
              <Line type="monotone" dataKey="total" stroke="#6366f1" strokeWidth={2} dot={{ r: 3 }} />
            </LineChart>
          )}
        </ResponsiveContainer>
      </div>
    </div>
  )
}
