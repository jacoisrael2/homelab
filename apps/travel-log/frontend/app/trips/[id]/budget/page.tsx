import Link from 'next/link'
import { notFound } from 'next/navigation'
import { ArrowLeft } from 'lucide-react'
import { getTrip, getBudgetSummary, getDailySummaries, getExchangeRates, getDailyAlert } from '@/lib/api'
import BudgetChart from '@/components/expenses/BudgetChart'
import BudgetAllocationManager from '@/components/budget/BudgetAllocationManager'
import CommittedExpenseManager from '@/components/budget/CommittedExpenseManager'
import DailyAlertBanner from '@/components/budget/DailyAlertBanner'
import { progressColor } from '@/lib/utils'

export default async function BudgetPage({ params }: { params: { id: string } }) {
  let trip, summary, daily, rates, alert
  try {
    ;[trip, summary, daily, rates, alert] = await Promise.all([
      getTrip(params.id),
      getBudgetSummary(params.id),
      getDailySummaries(params.id),
      getExchangeRates(),
      getDailyAlert(params.id),
    ])
  } catch {
    notFound()
  }

  const pct = Math.min(summary.percent_spent, 100)
  const fmt = (n: number) => n.toLocaleString('pt-BR', { minimumFractionDigits: 2 })

  return (
    <div className="max-w-3xl mx-auto space-y-6">
      <Link href={`/trips/${params.id}`} className="inline-flex items-center gap-1.5 text-sm text-gray-500 hover:text-gray-700 dark:hover:text-gray-200">
        <ArrowLeft size={14} /> Voltar para a viagem
      </Link>

      <h1 className="text-xl font-bold text-gray-900 dark:text-white">Análise de Orçamento — {trip.name}</h1>

      {/* Daily alert */}
      <DailyAlertBanner alert={alert} />

      {/* Overview cards */}
      <div className="grid grid-cols-3 gap-4">
        {[
          { label: 'Orçamento',  value: summary.total_budget,  color: 'text-gray-900 dark:text-white' },
          { label: 'Gasto',      value: summary.total_spent,   color: 'text-amber-600 dark:text-amber-400' },
          { label: 'Disponível', value: summary.remaining,     color: summary.remaining >= 0 ? 'text-emerald-600 dark:text-emerald-400' : 'text-red-600 dark:text-red-400' },
        ].map(item => (
          <div key={item.label} className="bg-white dark:bg-gray-900 rounded-xl border border-gray-200 dark:border-gray-800 p-4">
            <p className="text-xs text-gray-500 dark:text-gray-400 mb-1">{item.label}</p>
            <p className={`text-lg font-bold ${item.color}`}>
              {summary.base_currency_code} {item.value.toLocaleString('pt-BR', { minimumFractionDigits: 2 })}
            </p>
          </div>
        ))}
      </div>

      {/* Progress */}
      <div className="bg-white dark:bg-gray-900 rounded-xl border border-gray-200 dark:border-gray-800 p-4">
        <div className="flex justify-between text-sm mb-2">
          <span className="text-gray-500 dark:text-gray-400">Gasto geral</span>
          <span className="font-medium text-gray-700 dark:text-gray-300">{pct.toFixed(1)}%</span>
        </div>
        <div className="h-3 bg-gray-100 dark:bg-gray-800 rounded-full overflow-hidden">
          <div className={`h-full rounded-full ${progressColor(pct)}`} style={{ width: `${pct}%` }} />
        </div>
      </div>

      {/* Daily limit indicator */}
      {alert.days_remaining > 0 && (
        <div className="bg-white dark:bg-gray-900 rounded-xl border border-gray-200 dark:border-gray-800 p-4">
          <h2 className="text-sm font-semibold text-gray-700 dark:text-gray-300 uppercase tracking-wide mb-3">Limite Diário</h2>
          <div className="grid grid-cols-3 gap-4 text-center">
            <div>
              <p className="text-xs text-gray-500 dark:text-gray-400 mb-1">Seguro / Dia</p>
              <p className="text-base font-bold text-emerald-600 dark:text-emerald-400">
                {summary.base_currency_code} {fmt(alert.safe_daily_limit)}
              </p>
            </div>
            <div>
              <p className="text-xs text-gray-500 dark:text-gray-400 mb-1">Gasto Hoje</p>
              <p className={`text-base font-bold ${
                alert.status === 'danger' ? 'text-red-600 dark:text-red-400' :
                alert.status === 'warning' ? 'text-amber-600 dark:text-amber-400' :
                'text-gray-900 dark:text-white'
              }`}>
                {summary.base_currency_code} {fmt(alert.today_spent)}
              </p>
            </div>
            <div>
              <p className="text-xs text-gray-500 dark:text-gray-400 mb-1">Dias Restantes</p>
              <p className="text-base font-bold text-gray-900 dark:text-white">{alert.days_remaining}</p>
            </div>
          </div>
        </div>
      )}

      {/* Wise card committed charges */}
      <CommittedExpenseManager tripId={params.id} totalBudget={summary.total_budget} baseCurrency={summary.base_currency_code} />

      {/* Per-currency budget allocations */}
      <BudgetAllocationManager tripId={params.id} allocations={summary.by_budget} />

      {/* Charts */}
      <BudgetChart summary={summary} dailySummaries={daily} />

      {/* By currency */}
      {summary.by_currency.length > 0 && (
        <div className="bg-white dark:bg-gray-900 rounded-xl border border-gray-200 dark:border-gray-800 p-4">
          <h2 className="text-sm font-semibold text-gray-700 dark:text-gray-300 uppercase tracking-wide mb-3">Gastos por Moeda</h2>
          <div className="divide-y divide-gray-100 dark:divide-gray-800">
            {summary.by_currency.map(c => (
              <div key={c.currency_code} className="flex items-center justify-between py-2.5">
                <div>
                  <span className="text-sm font-medium text-gray-900 dark:text-white">{c.currency_code}</span>
                  <span className="text-xs text-gray-400 ml-2">{c.symbol}</span>
                </div>
                <div className="text-right">
                  <p className="text-sm font-medium text-gray-900 dark:text-white">
                    {c.symbol} {c.total_original.toLocaleString('pt-BR', { minimumFractionDigits: 2 })}
                  </p>
                  {c.currency_code !== summary.base_currency_code && (
                    <p className="text-xs text-gray-400">
                      ≈ {summary.base_currency_code} {c.total_in_base.toLocaleString('pt-BR', { minimumFractionDigits: 2 })}
                    </p>
                  )}
                </div>
              </div>
            ))}
          </div>
        </div>
      )}

      {/* Exchange rates used */}
      <div className="bg-white dark:bg-gray-900 rounded-xl border border-gray-200 dark:border-gray-800 p-4">
        <h2 className="text-sm font-semibold text-gray-700 dark:text-gray-300 uppercase tracking-wide mb-3">Taxas de Câmbio em Cache</h2>
        <div className="overflow-x-auto">
          <table className="w-full text-xs">
            <thead>
              <tr className="border-b border-gray-100 dark:border-gray-800">
                <th className="pb-2 text-left text-gray-500 dark:text-gray-400 font-medium">Base</th>
                <th className="pb-2 text-left text-gray-500 dark:text-gray-400 font-medium">Destino</th>
                <th className="pb-2 text-right text-gray-500 dark:text-gray-400 font-medium">Taxa</th>
                <th className="pb-2 text-right text-gray-500 dark:text-gray-400 font-medium">Atualizado</th>
              </tr>
            </thead>
            <tbody className="divide-y divide-gray-50 dark:divide-gray-900">
              {rates.slice(0, 20).map(r => (
                <tr key={r.id}>
                  <td className="py-1.5 font-medium text-gray-900 dark:text-white">{r.base_currency}</td>
                  <td className="py-1.5 text-gray-700 dark:text-gray-300">{r.target_currency}</td>
                  <td className="py-1.5 text-right text-gray-700 dark:text-gray-300">{Number(r.rate).toFixed(4)}</td>
                  <td className="py-1.5 text-right text-gray-400">
                    {new Date(r.fetched_at).toLocaleDateString()}
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      </div>
    </div>
  )
}
