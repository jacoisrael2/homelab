import { useEffect, useState } from 'react'
import toast from 'react-hot-toast'
import { aiAPI } from '../services/api'

export default function AIInsightsPage() {
  const [loading, setLoading] = useState(false)
  const [data, setData] = useState<any>(null)
  const now = new Date()

  const load = async () => {
    setLoading(true)
    try {
      const res = await aiAPI.insights(now.getMonth() + 1, now.getFullYear())
      setData(res.data)
    } catch (err: any) {
      toast.error(err.response?.data?.detail || 'Erro ao gerar insights')
    }
    setLoading(false)
  }

  useEffect(() => { load() }, [])

  return (
    <div className="space-y-6 max-w-3xl">
      <div className="flex items-center justify-between">
        <div>
          <h1 className="text-2xl font-bold text-gray-900">IA Insights</h1>
          <p className="text-gray-500 text-sm mt-1">Análise inteligente das suas finanças</p>
        </div>
        <button className="btn-secondary" onClick={load} disabled={loading}>
          {loading ? '⏳ Analisando...' : '🔄 Atualizar'}
        </button>
      </div>

      {loading && !data && (
        <div className="card text-center py-16">
          <div className="text-5xl mb-4 animate-pulse">🤖</div>
          <p className="text-gray-600 font-medium">Analisando suas finanças com IA...</p>
          <p className="text-gray-400 text-sm mt-1">Isso pode levar alguns segundos</p>
        </div>
      )}

      {data && (
        <div className="space-y-4">
          {/* Insights */}
          {data.insights?.length > 0 && (
            <div className="card">
              <h2 className="font-semibold text-gray-900 mb-4 flex items-center gap-2">
                <span>💡</span> Insights do Mês
              </h2>
              <ul className="space-y-3">
                {data.insights.map((insight: string, i: number) => (
                  <li key={i} className="flex gap-3 text-sm text-gray-700">
                    <span className="text-brand-500 font-bold mt-0.5">•</span>
                    <span>{insight}</span>
                  </li>
                ))}
              </ul>
            </div>
          )}

          {/* Spending alerts */}
          {data.spending_alerts?.length > 0 && (
            <div className="card border-l-4 border-yellow-400">
              <h2 className="font-semibold text-gray-900 mb-4 flex items-center gap-2">
                <span>⚠️</span> Alertas de Gastos
              </h2>
              <ul className="space-y-3">
                {data.spending_alerts.map((alert: string, i: number) => (
                  <li key={i} className="flex gap-3 text-sm text-yellow-800">
                    <span className="text-yellow-500 font-bold mt-0.5">!</span>
                    <span>{alert}</span>
                  </li>
                ))}
              </ul>
            </div>
          )}

          {/* Suggestions */}
          {data.suggestions?.length > 0 && (
            <div className="card border-l-4 border-green-400">
              <h2 className="font-semibold text-gray-900 mb-4 flex items-center gap-2">
                <span>🎯</span> Sugestões de Melhoria
              </h2>
              <ul className="space-y-3">
                {data.suggestions.map((s: string, i: number) => (
                  <li key={i} className="flex gap-3 text-sm text-green-800">
                    <span className="text-green-500 font-bold mt-0.5">✓</span>
                    <span>{s}</span>
                  </li>
                ))}
              </ul>
            </div>
          )}

          <p className="text-xs text-gray-400 text-center">
            Análise gerada por IA · Baseada nas transações do mês atual
          </p>
        </div>
      )}
    </div>
  )
}
