import { useEffect, useState } from 'react'
import {
  AreaChart, Area, XAxis, YAxis, CartesianGrid, Tooltip,
  ResponsiveContainer, PieChart, Pie, Cell,
} from 'recharts'
import { dashboardAPI } from '../services/api'

const fmt = (v: number) =>
  v.toLocaleString('pt-BR', { style: 'currency', currency: 'BRL' })

const MONTH_NAMES: Record<string, string> = {
  '01': 'Jan', '02': 'Fev', '03': 'Mar', '04': 'Abr',
  '05': 'Mai', '06': 'Jun', '07': 'Jul', '08': 'Ago',
  '09': 'Set', '10': 'Out', '11': 'Nov', '12': 'Dez',
}

function monthLabel(ym: string) {
  const [y, m] = ym.split('-')
  return `${MONTH_NAMES[m]} ${y}`
}

function StatCard({ label, value, icon, color, sub }: {
  label: string; value: string; icon: string; color: string; sub?: string
}) {
  return (
    <div className="card flex items-start gap-4">
      <div className={`w-12 h-12 rounded-xl flex items-center justify-center text-2xl ${color}`}>{icon}</div>
      <div>
        <p className="text-sm text-gray-500">{label}</p>
        <p className="text-2xl font-bold text-gray-900 mt-0.5">{value}</p>
        {sub && <p className="text-xs text-gray-400 mt-0.5">{sub}</p>}
      </div>
    </div>
  )
}

export default function DashboardPage() {
  const [availableMonths, setAvailableMonths] = useState<string[]>([])
  const [selectedMonth, setSelectedMonth] = useState<string>('')
  const [summary, setSummary] = useState<any>(null)
  const [trend, setTrend] = useState<any[]>([])
  const [breakdown, setBreakdown] = useState<any[]>([])
  const [loading, setLoading] = useState(true)

  useEffect(() => {
    dashboardAPI.availableMonths().then((res) => {
      const months: string[] = res.data.months || []
      setAvailableMonths(months)
      if (res.data.latest) {
        setSelectedMonth(res.data.latest)
      } else {
        const now = new Date()
        setSelectedMonth(`${now.getFullYear()}-${String(now.getMonth() + 1).padStart(2, '0')}`)
      }
    })
  }, [])

  useEffect(() => {
    if (!selectedMonth) return
    const [year, month] = selectedMonth.split('-').map(Number)
    setLoading(true)
    Promise.allSettled([
      dashboardAPI.summary(month, year),
      dashboardAPI.monthlyTrend(6),
      dashboardAPI.categoryBreakdown(month, year),
    ]).then(([s, t, b]) => {
      if (s.status === 'fulfilled') setSummary(s.value.data)
      if (t.status === 'fulfilled') setTrend(t.value.data)
      if (b.status === 'fulfilled') setBreakdown(b.value.data)
      setLoading(false)
    })
  }, [selectedMonth])

  const hasData = summary && (Number(summary.total_income) > 0 || Number(summary.total_expenses) > 0)

  return (
    <div className="space-y-6">
      <div className="flex items-center justify-between flex-wrap gap-3">
        <div>
          <h1 className="text-2xl font-bold text-gray-900">Dashboard</h1>
          <p className="text-gray-500 text-sm mt-1">Visão geral das suas finanças</p>
        </div>
        {availableMonths.length > 0 && (
          <select
            value={selectedMonth}
            onChange={(e) => setSelectedMonth(e.target.value)}
            className="border border-gray-200 rounded-lg px-3 py-2 text-sm text-gray-700 bg-white focus:outline-none focus:ring-2 focus:ring-indigo-400"
          >
            {availableMonths.map((m) => (
              <option key={m} value={m}>{monthLabel(m)}</option>
            ))}
          </select>
        )}
      </div>

      {loading ? (
        <div className="flex items-center justify-center h-48 text-gray-400">Carregando...</div>
      ) : !hasData ? (
        <div className="card flex flex-col items-center justify-center py-16 text-center">
          <div className="text-5xl mb-4">📭</div>
          <p className="text-gray-600 font-medium">Nenhum dado para {selectedMonth ? monthLabel(selectedMonth) : 'este período'}</p>
          <p className="text-gray-400 text-sm mt-1">Importe um extrato ou lance transações manualmente.</p>
        </div>
      ) : (
        <>
          <div className="grid grid-cols-1 sm:grid-cols-2 xl:grid-cols-4 gap-4">
            <StatCard label="Receitas" value={fmt(Number(summary?.total_income ?? 0))} icon="💰" color="bg-green-50" />
            <StatCard label="Despesas" value={fmt(Number(summary?.total_expenses ?? 0))} icon="💸" color="bg-red-50" />
            <StatCard label="Saldo" value={fmt(Number(summary?.net_balance ?? 0))} icon="🏦" color="bg-blue-50" sub={`Taxa poupança: ${summary?.savings_rate ?? 0}%`} />
            <StatCard label="Investimentos" value={fmt(Number(summary?.total_investments ?? 0))} icon="📈" color="bg-purple-50" />
          </div>

          <div className="grid grid-cols-1 xl:grid-cols-3 gap-6">
            <div className="card xl:col-span-2">
              <h2 className="font-semibold text-gray-900 mb-4">Evolução Mensal</h2>
              <ResponsiveContainer width="100%" height={240}>
                <AreaChart data={trend}>
                  <CartesianGrid strokeDasharray="3 3" stroke="#f0f0f0" />
                  <XAxis dataKey="month" tick={{ fontSize: 12 }} tickFormatter={(v) => { const [y,m] = v.split('-'); return `${MONTH_NAMES[m]}/${y.slice(2)}` }} />
                  <YAxis tick={{ fontSize: 12 }} tickFormatter={(v) => `${(v/1000).toFixed(0)}k`} />
                  <Tooltip formatter={(v: number) => fmt(v)} />
                  <Area type="monotone" dataKey="income" name="Receita" stroke="#22c55e" fill="#dcfce7" strokeWidth={2} />
                  <Area type="monotone" dataKey="expenses" name="Despesas" stroke="#ef4444" fill="#fee2e2" strokeWidth={2} />
                </AreaChart>
              </ResponsiveContainer>
            </div>

            <div className="card">
              <h2 className="font-semibold text-gray-900 mb-4">Gastos por Categoria</h2>
              {breakdown.length > 0 ? (
                <ResponsiveContainer width="100%" height={240}>
                  <PieChart>
                    <Pie data={breakdown} dataKey="amount" nameKey="category" cx="50%" cy="50%" outerRadius={80}
                      label={({ name, percentage }: any) => `${name} ${percentage}%`} labelLine={false}>
                      {breakdown.map((entry: any, i: number) => <Cell key={i} fill={entry.color} />)}
                    </Pie>
                    <Tooltip formatter={(v: number) => fmt(v)} />
                  </PieChart>
                </ResponsiveContainer>
              ) : (
                <div className="flex items-center justify-center h-48 text-gray-400 text-sm">Nenhuma despesa no período</div>
              )}
            </div>
          </div>

          {breakdown.length > 0 && (
            <div className="card">
              <h2 className="font-semibold text-gray-900 mb-4">Top Categorias</h2>
              <div className="space-y-3">
                {breakdown.slice(0, 6).map((cat: any) => (
                  <div key={cat.category} className="flex items-center gap-3">
                    <span className="text-xl">{cat.icon}</span>
                    <div className="flex-1 min-w-0">
                      <div className="flex justify-between mb-1">
                        <span className="text-sm font-medium text-gray-700">{cat.category}</span>
                        <span className="text-sm text-gray-500">{fmt(Number(cat.amount))}</span>
                      </div>
                      <div className="w-full bg-gray-100 rounded-full h-1.5">
                        <div className="h-1.5 rounded-full" style={{ width: `${cat.percentage}%`, backgroundColor: cat.color }} />
                      </div>
                    </div>
                    <span className="text-xs text-gray-400 w-10 text-right">{cat.percentage}%</span>
                  </div>
                ))}
              </div>
            </div>
          )}
        </>
      )}
    </div>
  )
}
