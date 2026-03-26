import { useEffect, useState, useCallback } from 'react'
import {
  AreaChart, Area, XAxis, YAxis, CartesianGrid, Tooltip,
  ResponsiveContainer, PieChart, Pie, Cell, Legend,
  BarChart, Bar,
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
  return `${MONTH_NAMES[m]}/${y}`
}

// Period selector value encoding:
// "m:2026-03"      → month March 2026
// "q:2026-1"       → Q1 2026
// "s:2026-1"       → Semester 1 2026
// "y:2026"         → Year 2026
function parsePeriodValue(val: string): Record<string, any> {
  const [kind, rest] = val.split(':')
  if (kind === 'm') {
    const [year, month] = rest.split('-').map(Number)
    return { period: 'month', year, month }
  } else if (kind === 'q') {
    const [year, quarter] = rest.split('-').map(Number)
    return { period: 'quarter', year, quarter }
  } else if (kind === 's') {
    const [year, semester] = rest.split('-').map(Number)
    return { period: 'semester', year, semester }
  } else {
    return { period: 'year', year: Number(rest) }
  }
}

function periodLabel(val: string): string {
  const [kind, rest] = val.split(':')
  if (kind === 'm') return monthLabel(rest)
  if (kind === 'q') {
    const [year, q] = rest.split('-')
    return `Q${q}/${year}`
  }
  if (kind === 's') {
    const [year, s] = rest.split('-')
    return `S${s}/${year}`
  }
  return rest
}

function StatCard({
  label, value, icon, color, sub, subColor,
}: {
  label: string; value: string; icon: string; color: string; sub?: string; subColor?: string
}) {
  return (
    <div className="card flex items-start gap-4">
      <div className={`w-12 h-12 rounded-xl flex items-center justify-center text-2xl ${color}`}>{icon}</div>
      <div>
        <p className="text-sm text-gray-500">{label}</p>
        <p className="text-2xl font-bold text-gray-900 mt-0.5">{value}</p>
        {sub && <p className={`text-xs mt-0.5 ${subColor || 'text-gray-400'}`}>{sub}</p>}
      </div>
    </div>
  )
}

function HealthMeter({ score }: { score: number }) {
  const color = score >= 70 ? '#22c55e' : score >= 40 ? '#f59e0b' : '#ef4444'
  const label = score >= 70 ? 'Boa' : score >= 40 ? 'Regular' : 'Atenção'
  return (
    <div className="flex items-center gap-3">
      <div className="relative w-14 h-14">
        <svg viewBox="0 0 36 36" className="w-14 h-14 -rotate-90">
          <circle cx="18" cy="18" r="15.9" fill="none" stroke="#e5e7eb" strokeWidth="3" />
          <circle cx="18" cy="18" r="15.9" fill="none" stroke={color} strokeWidth="3"
            strokeDasharray={`${score} 100`} strokeLinecap="round" />
        </svg>
        <span className="absolute inset-0 flex items-center justify-center text-xs font-bold" style={{ color }}>{score}</span>
      </div>
      <div>
        <p className="text-2xl font-bold text-gray-900">{label}</p>
        <p className="text-xs text-gray-400">Saúde financeira</p>
      </div>
    </div>
  )
}

function calcHealthScore(income: number, expenses: number, debts: number): number {
  if (income === 0) return 0
  let score = 0
  const savingsRate = (income - expenses) / income * 100
  const debtRatio = debts / income * 100
  const available = income - expenses - debts

  if (savingsRate >= 20) score += 35
  else if (savingsRate >= 10) score += 20
  else if (savingsRate >= 0) score += 10

  if (debtRatio <= 20) score += 35
  else if (debtRatio <= 35) score += 20
  else if (debtRatio <= 50) score += 10

  if (available > 0) score += 30
  else if (available >= -500) score += 10

  return Math.min(100, Math.max(0, score))
}

const CustomPieTooltip = ({ active, payload }: any) => {
  if (!active || !payload?.length) return null
  const d = payload[0].payload
  return (
    <div className="bg-white border border-gray-200 rounded-lg px-3 py-2 shadow text-sm">
      <p className="font-medium">{d.icon} {d.category}</p>
      <p className="text-gray-600">{fmt(d.amount)}</p>
      <p className="text-gray-400">{d.percentage}%</p>
    </div>
  )
}

export default function DashboardPage() {
  const now = new Date()
  const defaultPeriod = `m:${now.getFullYear()}-${String(now.getMonth() + 1).padStart(2, '0')}`

  const [availableMonths, setAvailableMonths] = useState<string[]>([])
  const [selectedPeriod, setSelectedPeriod] = useState<string>(defaultPeriod)
  const [summary, setSummary] = useState<any>(null)
  const [prevBreakdown, setPrevBreakdown] = useState<any[]>([])
  const [trend, setTrend] = useState<any[]>([])
  const [breakdown, setBreakdown] = useState<any[]>([])
  const [debtsSummary, setDebtsSummary] = useState<any>(null)
  const [loading, setLoading] = useState(true)

  useEffect(() => {
    dashboardAPI.availableMonths().then((res) => {
      const months: string[] = res.data.months || []
      setAvailableMonths(months)
      if (res.data.latest) {
        setSelectedPeriod(`m:${res.data.latest}`)
      }
    })
  }, [])

  const loadData = useCallback(async () => {
    if (!selectedPeriod) return
    setLoading(true)
    const params = parsePeriodValue(selectedPeriod)
    try {
      const [s, t, b, ds] = await Promise.allSettled([
        dashboardAPI.summary(params),
        dashboardAPI.monthlyTrend(6),
        dashboardAPI.categoryBreakdown(params),
        dashboardAPI.debtsSummary(),
      ])
      if (s.status === 'fulfilled') setSummary(s.value.data)
      if (t.status === 'fulfilled') setTrend(t.value.data)
      if (b.status === 'fulfilled') setBreakdown(b.value.data)
      if (ds.status === 'fulfilled') setDebtsSummary(ds.value.data)

      // Fetch previous month breakdown for delta comparison (only for month period)
      if (params.period === 'month') {
        const pm = params.month === 1 ? 12 : params.month - 1
        const py = params.month === 1 ? params.year - 1 : params.year
        try {
          const prevRes = await dashboardAPI.categoryBreakdown({ period: 'month', month: pm, year: py })
          setPrevBreakdown(prevRes.data)
        } catch {
          setPrevBreakdown([])
        }
      } else {
        setPrevBreakdown([])
      }
    } finally {
      setLoading(false)
    }
  }, [selectedPeriod])

  useEffect(() => { loadData() }, [loadData])

  const income = Number(summary?.total_income ?? 0)
  const expenses = Number(summary?.total_expenses ?? 0)
  const balance = Number(summary?.net_balance ?? 0)
  const investments = Number(summary?.total_investments ?? 0)
  const monthlyDebts = Number(debtsSummary?.monthly_total ?? 0)
  const availableReal = income - expenses - monthlyDebts
  const savingsRate = Number(summary?.savings_rate ?? 0)
  const healthScore = calcHealthScore(income, expenses, monthlyDebts)
  const hasData = income > 0 || expenses > 0

  const savingsColor =
    savingsRate >= 20 ? 'text-green-600' : savingsRate >= 5 ? 'text-yellow-600' : 'text-red-600'

  // Build period selector options
  const currentYear = now.getFullYear()
  const currentMonth = now.getMonth() + 1
  const currentQ = Math.ceil(currentMonth / 3)
  const currentS = currentMonth <= 6 ? 1 : 2

  const prevMonth = currentMonth === 1 ? 12 : currentMonth - 1
  const prevMonthYear = currentMonth === 1 ? currentYear - 1 : currentYear
  const prevMonthVal = `m:${prevMonthYear}-${String(prevMonth).padStart(2, '0')}`
  const thisMonthVal = `m:${currentYear}-${String(currentMonth).padStart(2, '0')}`

  return (
    <div className="space-y-6">
      {/* Header */}
      <div className="flex items-center justify-between flex-wrap gap-3">
        <div>
          <h1 className="text-2xl font-bold text-gray-900">Dashboard</h1>
          <p className="text-gray-500 text-sm mt-1">Visão geral das suas finanças — {periodLabel(selectedPeriod)}</p>
        </div>
        <select
          value={selectedPeriod}
          onChange={(e) => setSelectedPeriod(e.target.value)}
          className="border border-gray-200 rounded-lg px-3 py-2 text-sm text-gray-700 bg-white focus:outline-none focus:ring-2 focus:ring-indigo-400"
        >
          <optgroup label="Atalhos">
            <option value={thisMonthVal}>Mês atual</option>
            <option value={prevMonthVal}>Mês anterior</option>
          </optgroup>
          {availableMonths.length > 0 && (
            <optgroup label="Meses">
              {availableMonths.map((m) => (
                <option key={m} value={`m:${m}`}>{monthLabel(m)}</option>
              ))}
            </optgroup>
          )}
          <optgroup label="Períodos">
            <option value={`q:${currentYear}-${currentQ}`}>Q{currentQ}/{currentYear} (trimestre)</option>
            <option value={`q:${currentYear}-${currentQ === 1 ? 4 : currentQ - 1}`}>Q{currentQ === 1 ? 4 : currentQ - 1}/{currentQ === 1 ? currentYear - 1 : currentYear} (trimestre anterior)</option>
            <option value={`s:${currentYear}-${currentS}`}>S{currentS}/{currentYear} (semestre)</option>
            <option value={`y:${currentYear}`}>{currentYear} (ano completo)</option>
          </optgroup>
        </select>
      </div>

      {loading ? (
        <div className="flex items-center justify-center h-48 text-gray-400">Carregando...</div>
      ) : !hasData ? (
        <div className="card flex flex-col items-center justify-center py-16 text-center">
          <div className="text-5xl mb-4">📭</div>
          <p className="text-gray-600 font-medium">Nenhum dado para {periodLabel(selectedPeriod)}</p>
          <p className="text-gray-400 text-sm mt-1">Importe um extrato ou lance transações manualmente.</p>
        </div>
      ) : (
        <>
          {/* Row 1: 4 cards */}
          <div className="grid grid-cols-1 sm:grid-cols-2 xl:grid-cols-4 gap-4">
            <StatCard label="Receitas" value={fmt(income)} icon="💰" color="bg-green-50" />
            <StatCard label="Despesas" value={fmt(expenses)} icon="💸" color="bg-red-50" />
            <StatCard label="Saldo" value={fmt(balance)} icon="🏦" color="bg-blue-50"
              sub={`Taxa poupança: ${savingsRate}%`} subColor={savingsColor} />
            <StatCard
              label="Comprometido/Dívidas"
              value={fmt(monthlyDebts)}
              icon="📋"
              color="bg-orange-50"
              sub={debtsSummary ? `${debtsSummary.active_count} compromissos ativos` : undefined}
            />
          </div>

          {/* Row 2: 3 cards */}
          <div className="grid grid-cols-1 sm:grid-cols-3 gap-4">
            <StatCard
              label="Disponível Real"
              value={fmt(availableReal)}
              icon="💵"
              color={availableReal >= 0 ? 'bg-emerald-50' : 'bg-red-50'}
              sub="Receitas − Despesas − Dívidas"
            />
            <div className="card flex items-start gap-4">
              <div className="w-12 h-12 rounded-xl bg-yellow-50 flex items-center justify-center text-2xl">📊</div>
              <div>
                <p className="text-sm text-gray-500">Taxa de Poupança</p>
                <p className={`text-2xl font-bold mt-0.5 ${savingsColor}`}>{savingsRate}%</p>
                <p className="text-xs text-gray-400 mt-0.5">
                  {savingsRate >= 20 ? '✅ Excelente' : savingsRate >= 5 ? '⚠️ Moderada' : '❌ Baixa'}
                </p>
              </div>
            </div>
            <div className="card flex items-start gap-4">
              <HealthMeter score={healthScore} />
            </div>
          </div>

          {/* Charts row */}
          <div className="grid grid-cols-1 xl:grid-cols-3 gap-6">
            {/* Area chart */}
            <div className="card xl:col-span-2">
              <h2 className="font-semibold text-gray-900 mb-4">Evolução Mensal</h2>
              <ResponsiveContainer width="100%" height={240}>
                <AreaChart data={trend}>
                  <CartesianGrid strokeDasharray="3 3" stroke="#f0f0f0" />
                  <XAxis dataKey="month" tick={{ fontSize: 12 }}
                    tickFormatter={(v) => { const [y, m] = v.split('-'); return `${MONTH_NAMES[m]}/${y.slice(2)}` }} />
                  <YAxis tick={{ fontSize: 12 }} tickFormatter={(v) => `${(v / 1000).toFixed(0)}k`} />
                  <Tooltip formatter={(v: number) => fmt(v)} />
                  <Area type="monotone" dataKey="income" name="Receita" stroke="#22c55e" fill="#dcfce7" strokeWidth={2} />
                  <Area type="monotone" dataKey="expenses" name="Despesas" stroke="#ef4444" fill="#fee2e2" strokeWidth={2} />
                  <Area type="monotone" dataKey="debt_committed" name="Dívidas/mês" stroke="#f97316"
                    fill="transparent" strokeWidth={2} strokeDasharray="5 3" />
                </AreaChart>
              </ResponsiveContainer>
            </div>

            {/* Pie chart */}
            <div className="card">
              <h2 className="font-semibold text-gray-900 mb-4">Gastos por Categoria</h2>
              {breakdown.length > 0 ? (
                <ResponsiveContainer width="100%" height={240}>
                  <PieChart>
                    <Pie
                      data={breakdown}
                      dataKey="amount"
                      nameKey="category"
                      cx="40%"
                      cy="50%"
                      outerRadius={80}
                      innerRadius={30}
                    >
                      {breakdown.map((entry: any, i: number) => (
                        <Cell key={i} fill={entry.color || '#6366f1'} />
                      ))}
                    </Pie>
                    <Tooltip content={<CustomPieTooltip />} />
                    <Legend
                      layout="vertical"
                      align="right"
                      verticalAlign="middle"
                      formatter={(value, entry: any) => (
                        <span className="text-xs text-gray-600">
                          {entry.payload?.icon} {value}
                        </span>
                      )}
                    />
                  </PieChart>
                </ResponsiveContainer>
              ) : (
                <div className="flex items-center justify-center h-48 text-gray-400 text-sm text-center px-4">
                  Nenhum gasto categorizado em {periodLabel(selectedPeriod)}.<br />
                  Selecione outro período.
                </div>
              )}
            </div>
          </div>

          {/* Stacked bar chart */}
          {trend.length > 0 && (
            <div className="card">
              <h2 className="font-semibold text-gray-900 mb-4">Composição de Gastos por Mês</h2>
              <StackedExpensesChart trend={trend} breakdown={breakdown} />
            </div>
          )}

          {/* Top Categories */}
          {breakdown.length > 0 && (
            <div className="card">
              <h2 className="font-semibold text-gray-900 mb-4">Top Categorias</h2>
              <div className="space-y-3">
                {breakdown.slice(0, 6).map((cat: any) => {
                  const prev = prevBreakdown.find((p: any) => p.category === cat.category)
                  const delta = prev ? ((cat.amount - prev.amount) / prev.amount * 100) : null
                  return (
                    <div key={cat.category} className="flex items-center gap-3">
                      <span className="text-xl">{cat.icon}</span>
                      <div className="flex-1 min-w-0">
                        <div className="flex justify-between mb-1">
                          <span className="text-sm font-medium text-gray-700">{cat.category}</span>
                          <span className="text-sm text-gray-500">{fmt(cat.amount)}</span>
                        </div>
                        <div className="w-full bg-gray-100 rounded-full h-1.5">
                          <div className="h-1.5 rounded-full" style={{ width: `${cat.percentage}%`, backgroundColor: cat.color || '#6366f1' }} />
                        </div>
                      </div>
                      <span className="text-xs text-gray-400 w-10 text-right">{cat.percentage}%</span>
                      {delta !== null && (
                        <span className={`text-xs w-14 text-right font-medium ${delta > 0 ? 'text-red-500' : 'text-green-500'}`}>
                          {delta > 0 ? '↑' : '↓'}{Math.abs(delta).toFixed(0)}%
                        </span>
                      )}
                    </div>
                  )
                })}
              </div>
            </div>
          )}
        </>
      )}
    </div>
  )
}

// Stacked bar chart using the last 6 months trend + current breakdown as color reference
function StackedExpensesChart({ trend, breakdown }: { trend: any[]; breakdown: any[] }) {
  // Build a simple bar chart of expenses per month with segments by category color
  // For simplicity, use a single-color bar representing total expenses per month
  // with 3 color segments: known top categories (flat %) vs actual month data
  // Since we don't have per-month category breakdown, we show a colored stacked bar
  // using the current period's category proportions applied to each month's expense total
  const segments = breakdown.slice(0, 5)
  const othersColor = '#94a3b8'

  if (!segments.length) return null

  // Build data: each month gets segments proportional to current breakdown
  const data = trend.map((m) => {
    const total = Number(m.expenses)
    const row: any = { month: m.month }
    let remaining = total
    segments.forEach((seg) => {
      const val = Math.round(total * seg.percentage / 100 * 100) / 100
      row[seg.category] = val
      remaining -= val
    })
    row['Outros'] = Math.max(0, Math.round(remaining * 100) / 100)
    return row
  })

  return (
    <ResponsiveContainer width="100%" height={220}>
      <BarChart data={data} barSize={28}>
        <CartesianGrid strokeDasharray="3 3" stroke="#f0f0f0" />
        <XAxis dataKey="month" tick={{ fontSize: 12 }}
          tickFormatter={(v) => { const [y, m] = v.split('-'); return `${MONTH_NAMES[m]}/${y.slice(2)}` }} />
        <YAxis tick={{ fontSize: 12 }} tickFormatter={(v) => `${(v / 1000).toFixed(0)}k`} />
        <Tooltip formatter={(v: number) => fmt(v)} />
        {segments.map((seg) => (
          <Bar key={seg.category} dataKey={seg.category} stackId="a" fill={seg.color || '#6366f1'} />
        ))}
        <Bar dataKey="Outros" stackId="a" fill={othersColor} />
      </BarChart>
    </ResponsiveContainer>
  )
}
