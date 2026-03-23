import { useEffect, useState } from 'react'
import {
  AreaChart,
  Area,
  XAxis,
  YAxis,
  CartesianGrid,
  Tooltip,
  ResponsiveContainer,
  PieChart,
  Pie,
  Cell,
  Legend,
} from 'recharts'
import { dashboardAPI } from '../services/api'
import { format } from 'date-fns'
import { ptBR } from 'date-fns/locale'

const fmt = (v: number) =>
  v.toLocaleString('pt-BR', { style: 'currency', currency: 'BRL' })

function StatCard({
  label,
  value,
  icon,
  color,
  sub,
}: {
  label: string
  value: string
  icon: string
  color: string
  sub?: string
}) {
  return (
    <div className="card flex items-start gap-4">
      <div className={`w-12 h-12 rounded-xl flex items-center justify-center text-2xl ${color}`}>
        {icon}
      </div>
      <div>
        <p className="text-sm text-gray-500">{label}</p>
        <p className="text-2xl font-bold text-gray-900 mt-0.5">{value}</p>
        {sub && <p className="text-xs text-gray-400 mt-0.5">{sub}</p>}
      </div>
    </div>
  )
}

export default function DashboardPage() {
  const now = new Date()
  const [month] = useState(now.getMonth() + 1)
  const [year] = useState(now.getFullYear())
  const [summary, setSummary] = useState<any>(null)
  const [trend, setTrend] = useState<any[]>([])
  const [breakdown, setBreakdown] = useState<any[]>([])
  const [loading, setLoading] = useState(true)

  useEffect(() => {
    const load = async () => {
      try {
        const [s, t, b] = await Promise.all([
          dashboardAPI.summary(month, year),
          dashboardAPI.monthlyTrend(6),
          dashboardAPI.categoryBreakdown(month, year),
        ])
        setSummary(s.data)
        setTrend(t.data)
        setBreakdown(b.data)
      } catch {}
      setLoading(false)
    }
    load()
  }, [month, year])

  const monthName = format(new Date(year, month - 1), 'MMMM yyyy', { locale: ptBR })

  if (loading) {
    return (
      <div className="flex items-center justify-center h-64 text-gray-400">
        Carregando...
      </div>
    )
  }

  return (
    <div className="space-y-6">
      <div>
        <h1 className="text-2xl font-bold text-gray-900">Dashboard</h1>
        <p className="text-gray-500 text-sm mt-1 capitalize">{monthName}</p>
      </div>

      {/* Summary cards */}
      <div className="grid grid-cols-1 sm:grid-cols-2 xl:grid-cols-4 gap-4">
        <StatCard
          label="Receitas"
          value={fmt(Number(summary?.total_income ?? 0))}
          icon="💰"
          color="bg-green-50"
        />
        <StatCard
          label="Despesas"
          value={fmt(Number(summary?.total_expenses ?? 0))}
          icon="💸"
          color="bg-red-50"
        />
        <StatCard
          label="Saldo"
          value={fmt(Number(summary?.net_balance ?? 0))}
          icon="🏦"
          color="bg-blue-50"
          sub={`Taxa poupança: ${summary?.savings_rate ?? 0}%`}
        />
        <StatCard
          label="Investimentos"
          value={fmt(Number(summary?.total_investments ?? 0))}
          icon="📈"
          color="bg-purple-50"
        />
      </div>

      {/* Charts */}
      <div className="grid grid-cols-1 xl:grid-cols-3 gap-6">
        {/* Trend chart */}
        <div className="card xl:col-span-2">
          <h2 className="font-semibold text-gray-900 mb-4">Evolução Mensal</h2>
          <ResponsiveContainer width="100%" height={240}>
            <AreaChart data={trend}>
              <CartesianGrid strokeDasharray="3 3" stroke="#f0f0f0" />
              <XAxis dataKey="month" tick={{ fontSize: 12 }} />
              <YAxis tick={{ fontSize: 12 }} tickFormatter={(v) => `${v / 1000}k`} />
              <Tooltip
                formatter={(v: number) => fmt(v)}
                labelStyle={{ fontWeight: 600 }}
              />
              <Area
                type="monotone"
                dataKey="income"
                name="Receita"
                stroke="#22c55e"
                fill="#dcfce7"
                strokeWidth={2}
              />
              <Area
                type="monotone"
                dataKey="expenses"
                name="Despesas"
                stroke="#ef4444"
                fill="#fee2e2"
                strokeWidth={2}
              />
            </AreaChart>
          </ResponsiveContainer>
        </div>

        {/* Category pie */}
        <div className="card">
          <h2 className="font-semibold text-gray-900 mb-4">Gastos por Categoria</h2>
          {breakdown.length > 0 ? (
            <ResponsiveContainer width="100%" height={240}>
              <PieChart>
                <Pie
                  data={breakdown}
                  dataKey="amount"
                  nameKey="category"
                  cx="50%"
                  cy="50%"
                  outerRadius={80}
                  label={({ name, percentage }) => `${name} ${percentage}%`}
                  labelLine={false}
                >
                  {breakdown.map((entry, i) => (
                    <Cell key={i} fill={entry.color} />
                  ))}
                </Pie>
                <Tooltip formatter={(v: number) => fmt(v)} />
              </PieChart>
            </ResponsiveContainer>
          ) : (
            <div className="flex items-center justify-center h-48 text-gray-400 text-sm">
              Nenhuma despesa este mês
            </div>
          )}
        </div>
      </div>

      {/* Top categories list */}
      {breakdown.length > 0 && (
        <div className="card">
          <h2 className="font-semibold text-gray-900 mb-4">Top Categorias</h2>
          <div className="space-y-3">
            {breakdown.slice(0, 6).map((cat) => (
              <div key={cat.category} className="flex items-center gap-3">
                <span className="text-xl">{cat.icon}</span>
                <div className="flex-1 min-w-0">
                  <div className="flex justify-between mb-1">
                    <span className="text-sm font-medium text-gray-700">{cat.category}</span>
                    <span className="text-sm text-gray-500">{fmt(Number(cat.amount))}</span>
                  </div>
                  <div className="w-full bg-gray-100 rounded-full h-1.5">
                    <div
                      className="h-1.5 rounded-full"
                      style={{ width: `${cat.percentage}%`, backgroundColor: cat.color }}
                    />
                  </div>
                </div>
                <span className="text-xs text-gray-400 w-10 text-right">{cat.percentage}%</span>
              </div>
            ))}
          </div>
        </div>
      )}
    </div>
  )
}
