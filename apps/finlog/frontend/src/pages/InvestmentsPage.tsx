import { useEffect, useState } from 'react'
import toast from 'react-hot-toast'
import { investmentsAPI } from '../services/api'

const fmt = (v: number, currency = 'BRL') =>
  v.toLocaleString('pt-BR', { style: 'currency', currency })

const TYPE_LABELS: Record<string, string> = {
  tesouro_direto: 'Tesouro Direto',
  cdb: 'CDB',
  lci_lca: 'LCI/LCA',
  fundo: 'Fundo',
  acao_br: 'Ação BR',
  fii: 'FII',
  stock: 'Stock (EUA)',
  etf: 'ETF',
  crypto: 'Cripto',
  other: 'Outro',
}

export default function InvestmentsPage() {
  const [investments, setInvestments] = useState<any[]>([])
  const [loading, setLoading] = useState(true)
  const [showModal, setShowModal] = useState(false)
  const [editInv, setEditInv] = useState<any>(null)

  const load = async () => {
    setLoading(true)
    try {
      const res = await investmentsAPI.list()
      setInvestments(res.data)
    } catch {
      toast.error('Erro ao carregar investimentos')
    }
    setLoading(false)
  }

  useEffect(() => { load() }, [])

  const totalInvested = investments.reduce((s, i) => s + Number(i.total_invested), 0)
  const totalCurrent = investments.reduce((s, i) => s + Number(i.current_value), 0)
  const totalReturn = totalCurrent - totalInvested
  const returnPct = totalInvested > 0 ? (totalReturn / totalInvested) * 100 : 0

  const handleDelete = async (id: string) => {
    if (!confirm('Excluir investimento?')) return
    try {
      await investmentsAPI.delete(id)
      toast.success('Excluído')
      load()
    } catch { toast.error('Erro ao excluir') }
  }

  return (
    <div className="space-y-6">
      <div className="flex items-center justify-between">
        <h1 className="text-2xl font-bold text-gray-900">Investimentos</h1>
        <button className="btn-primary" onClick={() => { setEditInv(null); setShowModal(true) }}>
          + Adicionar
        </button>
      </div>

      {/* Summary */}
      <div className="grid grid-cols-1 sm:grid-cols-3 gap-4">
        <div className="card">
          <p className="text-sm text-gray-500">Total Investido</p>
          <p className="text-2xl font-bold text-gray-900 mt-1">{fmt(totalInvested)}</p>
        </div>
        <div className="card">
          <p className="text-sm text-gray-500">Valor Atual</p>
          <p className="text-2xl font-bold text-gray-900 mt-1">{fmt(totalCurrent)}</p>
        </div>
        <div className="card">
          <p className="text-sm text-gray-500">Rentabilidade</p>
          <p className={`text-2xl font-bold mt-1 ${totalReturn >= 0 ? 'text-green-600' : 'text-red-600'}`}>
            {totalReturn >= 0 ? '+' : ''}{fmt(totalReturn)}
            <span className="text-base ml-1">({returnPct.toFixed(1)}%)</span>
          </p>
        </div>
      </div>

      {/* Table */}
      <div className="card p-0 overflow-x-auto">
        <table className="w-full text-sm">
          <thead className="bg-gray-50 border-b border-gray-200">
            <tr>
              <th className="text-left px-4 py-3 font-medium text-gray-600">Ativo</th>
              <th className="text-left px-4 py-3 font-medium text-gray-600">Tipo</th>
              <th className="text-right px-4 py-3 font-medium text-gray-600">Qtd</th>
              <th className="text-right px-4 py-3 font-medium text-gray-600">Preço Médio</th>
              <th className="text-right px-4 py-3 font-medium text-gray-600">Preço Atual</th>
              <th className="text-right px-4 py-3 font-medium text-gray-600">Investido</th>
              <th className="text-right px-4 py-3 font-medium text-gray-600">Atual</th>
              <th className="text-right px-4 py-3 font-medium text-gray-600">Result.</th>
              <th className="px-4 py-3"></th>
            </tr>
          </thead>
          <tbody className="divide-y divide-gray-100">
            {loading ? (
              <tr><td colSpan={9} className="text-center py-12 text-gray-400">Carregando...</td></tr>
            ) : investments.length === 0 ? (
              <tr><td colSpan={9} className="text-center py-12 text-gray-400">Nenhum investimento cadastrado</td></tr>
            ) : investments.map((inv) => {
              const ret = Number(inv.current_value) - Number(inv.total_invested)
              const retPct = Number(inv.total_invested) > 0 ? (ret / Number(inv.total_invested)) * 100 : 0
              const ccy = inv.currency === 'BRL' ? 'BRL' : inv.currency
              return (
                <tr key={inv.id} className="hover:bg-gray-50">
                  <td className="px-4 py-3">
                    <div className="font-medium text-gray-900">{inv.name}</div>
                    {inv.ticker && <div className="text-xs text-gray-400 font-mono">{inv.ticker}</div>}
                  </td>
                  <td className="px-4 py-3 text-gray-500">{TYPE_LABELS[inv.type] ?? inv.type}</td>
                  <td className="px-4 py-3 text-right font-mono">{Number(inv.quantity).toLocaleString('pt-BR')}</td>
                  <td className="px-4 py-3 text-right font-mono">{fmt(Number(inv.average_price), ccy)}</td>
                  <td className="px-4 py-3 text-right font-mono">{fmt(Number(inv.current_price), ccy)}</td>
                  <td className="px-4 py-3 text-right font-mono">{fmt(Number(inv.total_invested))}</td>
                  <td className="px-4 py-3 text-right font-mono">{fmt(Number(inv.current_value))}</td>
                  <td className={`px-4 py-3 text-right font-mono font-medium ${ret >= 0 ? 'text-green-600' : 'text-red-600'}`}>
                    {ret >= 0 ? '+' : ''}{retPct.toFixed(1)}%
                  </td>
                  <td className="px-4 py-3">
                    <div className="flex gap-2 justify-end">
                      <button onClick={() => { setEditInv(inv); setShowModal(true) }} className="text-gray-400 hover:text-brand-600 text-xs">✏️</button>
                      <button onClick={() => handleDelete(inv.id)} className="text-gray-400 hover:text-red-500 text-xs">🗑️</button>
                    </div>
                  </td>
                </tr>
              )
            })}
          </tbody>
        </table>
      </div>

      {showModal && (
        <InvestmentModal inv={editInv} onClose={() => setShowModal(false)} onSaved={load} />
      )}
    </div>
  )
}

function InvestmentModal({ inv, onClose, onSaved }: any) {
  const [form, setForm] = useState({
    name: inv?.name ?? '',
    ticker: inv?.ticker ?? '',
    type: inv?.type ?? 'acao_br',
    currency: inv?.currency ?? 'BRL',
    quantity: inv?.quantity ?? '',
    average_price: inv?.average_price ?? '',
    current_price: inv?.current_price ?? '',
    broker: inv?.broker ?? '',
  })
  const [loading, setLoading] = useState(false)

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault()
    setLoading(true)
    try {
      const payload = {
        ...form,
        quantity: Number(form.quantity),
        average_price: Number(form.average_price),
        current_price: Number(form.current_price),
        ticker: form.ticker || null,
        broker: form.broker || null,
      }
      if (inv) {
        await investmentsAPI.update(inv.id, payload)
        toast.success('Atualizado')
      } else {
        await investmentsAPI.create(payload)
        toast.success('Criado')
      }
      onSaved(); onClose()
    } catch (err: any) {
      toast.error(err.response?.data?.detail || 'Erro')
    }
    setLoading(false)
  }

  const f = (k: string, v: any) => setForm(p => ({ ...p, [k]: v }))

  return (
    <div className="fixed inset-0 z-50 flex items-center justify-center bg-black/40 p-4">
      <div className="bg-white rounded-xl shadow-xl w-full max-w-lg max-h-[90vh] overflow-y-auto">
        <div className="flex items-center justify-between px-6 py-4 border-b sticky top-0 bg-white">
          <h2 className="font-semibold">{inv ? 'Editar' : 'Novo'} Investimento</h2>
          <button onClick={onClose} className="text-gray-400 hover:text-gray-600">✕</button>
        </div>
        <form onSubmit={handleSubmit} className="p-6 space-y-4">
          <div className="grid grid-cols-2 gap-3">
            <div className="col-span-2">
              <label className="block text-sm font-medium text-gray-700 mb-1">Nome</label>
              <input className="input" value={form.name} onChange={e => f('name', e.target.value)} required />
            </div>
            <div>
              <label className="block text-sm font-medium text-gray-700 mb-1">Ticker (opcional)</label>
              <input className="input font-mono" value={form.ticker} onChange={e => f('ticker', e.target.value)} placeholder="PETR4" />
            </div>
            <div>
              <label className="block text-sm font-medium text-gray-700 mb-1">Corretora</label>
              <input className="input" value={form.broker} onChange={e => f('broker', e.target.value)} placeholder="XP, Rico..." />
            </div>
            <div>
              <label className="block text-sm font-medium text-gray-700 mb-1">Tipo</label>
              <select className="input" value={form.type} onChange={e => f('type', e.target.value)}>
                {Object.entries(TYPE_LABELS).map(([k, v]) => <option key={k} value={k}>{v}</option>)}
              </select>
            </div>
            <div>
              <label className="block text-sm font-medium text-gray-700 mb-1">Moeda</label>
              <select className="input" value={form.currency} onChange={e => f('currency', e.target.value)}>
                <option value="BRL">BRL</option>
                <option value="USD">USD</option>
                <option value="EUR">EUR</option>
                <option value="BTC">BTC</option>
              </select>
            </div>
            <div>
              <label className="block text-sm font-medium text-gray-700 mb-1">Quantidade</label>
              <input type="number" step="any" min="0" className="input" value={form.quantity} onChange={e => f('quantity', e.target.value)} required />
            </div>
            <div>
              <label className="block text-sm font-medium text-gray-700 mb-1">Preço Médio</label>
              <input type="number" step="any" min="0" className="input" value={form.average_price} onChange={e => f('average_price', e.target.value)} required />
            </div>
            <div className="col-span-2">
              <label className="block text-sm font-medium text-gray-700 mb-1">Preço Atual</label>
              <input type="number" step="any" min="0" className="input" value={form.current_price} onChange={e => f('current_price', e.target.value)} required />
            </div>
          </div>
          <div className="flex gap-3 pt-2">
            <button type="button" className="btn-secondary flex-1" onClick={onClose}>Cancelar</button>
            <button type="submit" className="btn-primary flex-1" disabled={loading}>
              {loading ? 'Salvando...' : 'Salvar'}
            </button>
          </div>
        </form>
      </div>
    </div>
  )
}
