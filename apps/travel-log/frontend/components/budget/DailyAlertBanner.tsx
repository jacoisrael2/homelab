import type { DailyAlert } from '@/lib/types'

interface Props {
  alert: DailyAlert
}

export default function DailyAlertBanner({ alert }: Props) {
  if (alert.status === 'ok') return null

  const cur = alert.base_currency_code
  const fmt = (n: number) => n.toLocaleString('pt-BR', { minimumFractionDigits: 2, maximumFractionDigits: 2 })
  const endDate = new Date(alert.trip_end_date).toLocaleDateString('pt-BR', { month: 'short', day: 'numeric' })

  const isWarning = alert.status === 'warning'

  return (
    <div className={`rounded-xl border px-4 py-3 text-sm ${
      isWarning
        ? 'bg-amber-50 dark:bg-amber-900/20 border-amber-200 dark:border-amber-800 text-amber-800 dark:text-amber-300'
        : 'bg-red-50 dark:bg-red-900/20 border-red-200 dark:border-red-800 text-red-800 dark:text-red-300'
    }`}>
      <p className="font-semibold mb-0.5">
        {isWarning
          ? `⚠️ Você gastou ${cur} ${fmt(alert.today_spent)} hoje.`
          : `🚨 Limite diário excedido!`}
      </p>
      <p className="text-xs opacity-90">
        {isWarning
          ? `Limite seguro diário é ${cur} ${fmt(alert.safe_daily_limit)}. Controle os gastos — ${alert.days_remaining} dias restantes até ${endDate}.`
          : `Gasto de ${cur} ${fmt(alert.today_spent)} hoje vs limite ${cur} ${fmt(alert.safe_daily_limit)}. Nesse ritmo pode faltar antes de ${endDate}.`}
      </p>
    </div>
  )
}
