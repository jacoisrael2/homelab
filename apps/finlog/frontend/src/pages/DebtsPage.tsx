import { useEffect, useState } from 'react'
import toast from 'react-hot-toast'
import { debtsAPI } from '../services/api'

const fmt = (v: number) => v.toLocaleString('pt-BR', { style: 'currency', currency: 'BRL' })

const DEBT_TYPE_LABELS: Record<string, string> = {
  credit_card: '💳 Cartão de Crédito',
  financing: '🏠 Financiamento',
  personal_loan: '💰 Empréstimo',
  tax: '📋 Imposto',
  subscription: '🔄 Assinatura',
  other: '📦 Outros',
  energy: '⚡ Energia',
  water: '💧 Água',
  mobile: '📱 Plano Móvel',
  internet: '🌐 Internet',
  health_plan: '🏥 Plano de Saúde',
  cnpj_tax: '🏢 Imposto CNPJ',
  vehicle_tax: '🚗 IPVA',
  property_tax: '🏠 IPTU',
  condo: '🏢 Condomínio',
}

const EMPTY_FORM = {
  name: '',
  type: 'subscription',
  variability: 'fixed',
  monthly_amount: '',
  total_amount: '0',
  remaining_installments: '',
  due_day: '10',
  start_date: new Date().toISOString().split('T')[0],
  end_date: '',
  notes: '',
}

export default function DebtsPage() {
  const [debts, setDebts] = useState<any[]>([])
  const [summary, setSummary] = useState<any>(null)
  const [showModal, setShowModal] = useState(false)
  const [form, setForm] = useState({ ...EMPTY_FORM })
  const [saving, setSaving] = useState(false)

  const load = async () => {
    const [d, s] = await Promise.all([debtsAPI.list(), debtsAPI.summary()])
    setDebts(d.data)
    setSummary(s.data)
  }

  useEffect(() => { load() }, [])

  const grouped = debts.reduce((acc: Record<string, any[]>, d) => {
    if (!acc[d.type]) acc[d.type] = []
    acc[d.type].push(d)
    return acc
  }, {})

  const today = new Date().getDate()

  const handleSave = async () => {
    if (!form.name || !form.monthly_amount || !form.due_day) {
      toast.error('Preencha os campos obrigatórios')
      return
    }
    setSaving(true)
    try {
      await debtsAPI.create({
        ...form,
        monthly_amount: parseFloat(form.monthly_amount),
        total_amount: parseFloat(form.total_amount) || 0,
        remaining_installments: form.remaining_installments ? parseInt(form.remaining_installments) : null,
        due_day: parseInt(form.due_day),
        end_date: form.end_date || null,
      })
      toast.success('Compromisso cadastrado!')
      setShowModal(false)
      setForm({ ...EMPTY_FORM })
      load()
    } catch {
      toast.error('Erro ao salvar')
    }
    setSaving(false)
  }

  const handleDeactivate = async (id: string) => {
    await debtsAPI.update(id, { is_active: false })
    toast.success('Removido')
    load()
  }

  const fixedTotal = debts.filter(d => d.variability === 'fixed').reduce((s, d) => s + Number(d.monthly_amount), 0)
  const variableTotal = debts.filter(d => d.variability === 'variable').reduce((s, d) => s + Number(d.monthly_amount), 0)

  return (
    <div className="space-y-6">
      <div className="flex items-center justify-between">
        <div>
          <h1 className="text-2xl font-bold text-gray-900">Dívidas & Compromissos</h1>
          <p className="text-gray-500 text-sm mt-1">Controle seus compromissos financeiros</p>
        </div>
        <button onClick={() => setShowModal(true)}
          className="bg-indigo-600 text-white px-4 py-2 rounded-lg text-sm font-medium hover:bg-indigo-700 transition-colors">
          + Novo Compromisso
        </button>
      </div>

      {/* Summary cards */}
      {summary && (
        <div className="grid grid-cols-1 sm:grid-cols-3 gap-4">
          <div className="card">
            <div className="flex items-start gap-4">
              <div className="w-12 h-12 rounded-xl bg-red-50 flex items-center justify-center text-2xl">💸</div>
              <div className="flex-1">
                <p className="text-sm text-gray-500">Comprometido/mês</p>
                <p className="text-2xl font-bold text-red-600">{fmt(Number(summary.total_monthly_committed))}</p>
                <p className="text-xs text-gray-400 mt-1">{summary.active_count} compromissos ativos</p>
              </div>
            </div>
            <div className="mt-3 pt-3 border-t border-gray-100 grid grid-cols-2 gap-2 text-xs">
              <div>
                <span className="text-gray-500">Fixo: </span>
                <span className="font-medium text-blue-600">{fmt(fixedTotal)}</span>
              </div>
              <div>
                <span className="text-gray-500">Variável: </span>
                <span className="font-medium text-yellow-600">~{fmt(variableTotal)}</span>
              </div>
            </div>
          </div>
          <div className="card flex items-start gap-4">
            <div className="w-12 h-12 rounded-xl bg-orange-50 flex items-center justify-center text-2xl">📊</div>
            <div>
              <p className="text-sm text-gray-500">Total em dívidas</p>
              <p className="text-2xl font-bold text-orange-600">{fmt(Number(summary.total_debt_amount))}</p>
            </div>
          </div>
          <div className="card flex items-start gap-4">
            <div className="w-12 h-12 rounded-xl bg-yellow-50 flex items-center justify-center text-2xl">📅</div>
            <div>
              <p className="text-sm text-gray-500">Próximo vencimento</p>
              {summary.next_due_name ? (
                <>
                  <p className="text-lg font-bold text-gray-900">Dia {summary.next_due_day}</p>
                  <p className="text-xs text-gray-500 truncate max-w-[150px]">{summary.next_due_name} · {fmt(Number(summary.next_due_amount))}</p>
                </>
              ) : (
                <p className="text-gray-400 text-sm">Nenhum</p>
              )}
            </div>
          </div>
        </div>
      )}

      {/* Debts list */}
      {debts.length === 0 ? (
        <div className="card flex flex-col items-center justify-center py-16 text-center">
          <div className="text-5xl mb-4">💳</div>
          <p className="text-gray-600 font-medium">Nenhum compromisso cadastrado</p>
          <p className="text-gray-400 text-sm mt-1">Adicione suas dívidas, financiamentos e assinaturas.</p>
        </div>
      ) : (
        <div className="space-y-6">
          {Object.entries(grouped).map(([type, items]) => (
            <div key={type} className="card p-0 overflow-hidden">
              <div className="px-4 py-3 border-b border-gray-100 bg-gray-50 flex items-center gap-2">
                <span className="font-medium text-gray-700 text-sm">{DEBT_TYPE_LABELS[type] || type}</span>
                <span className="ml-auto text-xs text-gray-500">
                  {fmt(items.reduce((s, d) => s + Number(d.monthly_amount), 0))}/mês
                </span>
              </div>
              <div className="divide-y divide-gray-50">
                {(items as any[]).map((debt) => {
                  const pct = debt.total_amount > 0 && debt.remaining_installments != null
                    ? Math.min(100, Math.round((1 - debt.remaining_installments / (debt.total_amount / debt.monthly_amount)) * 100))
                    : null
                  const isDueSoon = Math.abs(debt.due_day - today) <= 5
                  const isVariable = debt.variability === 'variable'
                  return (
                    <div key={debt.id} className="px-4 py-3 flex items-center gap-3">
                      <div className="flex-1 min-w-0">
                        <div className="flex items-center gap-2 flex-wrap">
                          <span className="font-medium text-gray-800 text-sm">{debt.name}</span>
                          <span className={`text-xs px-1.5 py-0.5 rounded font-medium ${isVariable ? 'bg-yellow-100 text-yellow-700' : 'bg-blue-100 text-blue-700'}`}>
                            {isVariable ? 'Variável' : 'Fixo'}
                          </span>
                          {isDueSoon && <span className="text-xs bg-yellow-100 text-yellow-700 px-1.5 py-0.5 rounded">Vence dia {debt.due_day}</span>}
                        </div>
                        {debt.remaining_installments != null && (
                          <p className="text-xs text-gray-400 mt-0.5">{debt.remaining_installments} parcelas restantes</p>
                        )}
                        {pct !== null && (
                          <div className="w-full bg-gray-100 rounded-full h-1 mt-1.5">
                            <div className="h-1 rounded-full bg-indigo-400" style={{ width: `${pct}%` }} />
                          </div>
                        )}
                      </div>
                      <div className="text-right">
                        <p className="font-semibold text-gray-900 text-sm">
                          {isVariable ? '~' : ''}{fmt(Number(debt.monthly_amount))}
                        </p>
                        {isVariable && <p className="text-xs text-gray-400 italic">estimado</p>}
                        <p className="text-xs text-gray-400">dia {debt.due_day}</p>
                      </div>
                      <button onClick={() => handleDeactivate(debt.id)}
                        className="text-gray-300 hover:text-red-400 transition-colors ml-2 text-lg">×</button>
                    </div>
                  )
                })}
              </div>
            </div>
          ))}
        </div>
      )}

      {/* Modal */}
      {showModal && (
        <div className="fixed inset-0 bg-black/40 flex items-center justify-center z-50 p-4">
          <div className="bg-white rounded-2xl shadow-xl w-full max-w-md max-h-[90vh] overflow-y-auto">
            <div className="px-6 py-4 border-b border-gray-100 flex items-center justify-between">
              <h3 className="font-semibold text-gray-900">Novo Compromisso</h3>
              <button onClick={() => setShowModal(false)} className="text-gray-400 hover:text-gray-600 text-xl">×</button>
            </div>
            <div className="px-6 py-4 space-y-4">
              <div>
                <label className="block text-sm font-medium text-gray-700 mb-1">Nome *</label>
                <input className="w-full border border-gray-200 rounded-lg px-3 py-2 text-sm focus:outline-none focus:ring-2 focus:ring-indigo-400"
                  placeholder="Ex: Financiamento Casa, Conta de Energia"
                  value={form.name} onChange={e => setForm(f => ({ ...f, name: e.target.value }))} />
              </div>
              <div className="grid grid-cols-2 gap-3">
                <div>
                  <label className="block text-sm font-medium text-gray-700 mb-1">Tipo *</label>
                  <select className="w-full border border-gray-200 rounded-lg px-3 py-2 text-sm focus:outline-none focus:ring-2 focus:ring-indigo-400"
                    value={form.type} onChange={e => setForm(f => ({ ...f, type: e.target.value }))}>
                    {Object.entries(DEBT_TYPE_LABELS).map(([k, v]) => <option key={k} value={k}>{v}</option>)}
                  </select>
                </div>
                <div>
                  <label className="block text-sm font-medium text-gray-700 mb-1">Tipo de valor *</label>
                  <select className="w-full border border-gray-200 rounded-lg px-3 py-2 text-sm focus:outline-none focus:ring-2 focus:ring-indigo-400"
                    value={form.variability} onChange={e => setForm(f => ({ ...f, variability: e.target.value }))}>
                    <option value="fixed">Fixo</option>
                    <option value="variable">Variável</option>
                  </select>
                </div>
              </div>
              <div className="grid grid-cols-2 gap-3">
                <div>
                  <label className="block text-sm font-medium text-gray-700 mb-1">
                    {form.variability === 'variable' ? 'Valor estimado/mês (R$) *' : 'Valor Mensal (R$) *'}
                  </label>
                  <input type="number" step="0.01" className="w-full border border-gray-200 rounded-lg px-3 py-2 text-sm focus:outline-none focus:ring-2 focus:ring-indigo-400"
                    placeholder="0,00" value={form.monthly_amount}
                    onChange={e => setForm(f => ({ ...f, monthly_amount: e.target.value }))} />
                  {form.variability === 'variable' && (
                    <p className="text-xs text-yellow-600 mt-1">⚠️ Valor estimado — variará todo mês</p>
                  )}
                </div>
                <div>
                  <label className="block text-sm font-medium text-gray-700 mb-1">Dia Vencimento *</label>
                  <input type="number" min="1" max="31" className="w-full border border-gray-200 rounded-lg px-3 py-2 text-sm focus:outline-none focus:ring-2 focus:ring-indigo-400"
                    value={form.due_day} onChange={e => setForm(f => ({ ...f, due_day: e.target.value }))} />
                </div>
              </div>
              <div className="grid grid-cols-2 gap-3">
                <div>
                  <label className="block text-sm font-medium text-gray-700 mb-1">Valor Total (R$)</label>
                  <input type="number" step="0.01" className="w-full border border-gray-200 rounded-lg px-3 py-2 text-sm focus:outline-none focus:ring-2 focus:ring-indigo-400"
                    placeholder="0,00" value={form.total_amount}
                    onChange={e => setForm(f => ({ ...f, total_amount: e.target.value }))} />
                </div>
                <div>
                  <label className="block text-sm font-medium text-gray-700 mb-1">Parcelas Restantes</label>
                  <input type="number" className="w-full border border-gray-200 rounded-lg px-3 py-2 text-sm focus:outline-none focus:ring-2 focus:ring-indigo-400"
                    placeholder="sem prazo" value={form.remaining_installments}
                    onChange={e => setForm(f => ({ ...f, remaining_installments: e.target.value }))} />
                </div>
              </div>
              <div>
                <label className="block text-sm font-medium text-gray-700 mb-1">Data Início *</label>
                <input type="date" className="w-full border border-gray-200 rounded-lg px-3 py-2 text-sm focus:outline-none focus:ring-2 focus:ring-indigo-400"
                  value={form.start_date} onChange={e => setForm(f => ({ ...f, start_date: e.target.value }))} />
              </div>
              <div>
                <label className="block text-sm font-medium text-gray-700 mb-1">Observações</label>
                <textarea rows={2} className="w-full border border-gray-200 rounded-lg px-3 py-2 text-sm focus:outline-none focus:ring-2 focus:ring-indigo-400"
                  value={form.notes} onChange={e => setForm(f => ({ ...f, notes: e.target.value }))} />
              </div>
            </div>
            <div className="px-6 py-4 border-t border-gray-100 flex gap-3 justify-end">
              <button onClick={() => setShowModal(false)}
                className="px-4 py-2 text-sm text-gray-600 hover:text-gray-800">Cancelar</button>
              <button onClick={handleSave} disabled={saving}
                className="px-4 py-2 bg-indigo-600 text-white rounded-lg text-sm font-medium hover:bg-indigo-700 disabled:opacity-50">
                {saving ? 'Salvando...' : 'Salvar'}
              </button>
            </div>
          </div>
        </div>
      )}
    </div>
  )
}
