import type { DailyAlert } from '@/lib/types'

interface Props {
  alert: DailyAlert
}

export default function DailyAlertBanner({ alert }: Props) {
  if (alert.status === 'ok') return null

  const cur = alert.base_currency_code
  const fmt = (n: number) => n.toLocaleString('en-US', { minimumFractionDigits: 2, maximumFractionDigits: 2 })
  const endDate = new Date(alert.trip_end_date).toLocaleDateString('en-US', { month: 'short', day: 'numeric' })

  const isWarning = alert.status === 'warning'

  return (
    <div className={`rounded-xl border px-4 py-3 text-sm ${
      isWarning
        ? 'bg-amber-50 dark:bg-amber-900/20 border-amber-200 dark:border-amber-800 text-amber-800 dark:text-amber-300'
        : 'bg-red-50 dark:bg-red-900/20 border-red-200 dark:border-red-800 text-red-800 dark:text-red-300'
    }`}>
      <p className="font-semibold mb-0.5">
        {isWarning
          ? `⚠️ You've spent ${cur} ${fmt(alert.today_spent)} today.`
          : `🚨 Daily limit exceeded!`}
      </p>
      <p className="text-xs opacity-90">
        {isWarning
          ? `Safe daily limit is ${cur} ${fmt(alert.safe_daily_limit)}. Watch your spending — ${alert.days_remaining} days left until ${endDate}.`
          : `Spent ${cur} ${fmt(alert.today_spent)} today vs limit ${cur} ${fmt(alert.safe_daily_limit)}. At this pace you may run out before ${endDate}.`}
      </p>
    </div>
  )
}
