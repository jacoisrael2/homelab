import { useEffect, useState } from 'react'
import toast from 'react-hot-toast'
import { format } from 'date-fns'
import { categoriesAPI, transactionsAPI } from '../services/api'

const fmt = (v: number) =>
  v.toLocaleString('pt-BR', { style: 'currency', currency: 'BRL' })

export default function TransactionsPage() {
  const [transactions, setTransactions] = useState<any[]>([])
  const [categories, setCategories] = useState<any[]>([])
  const [incomeSources, setIncomeSources] = useState<string[]>([])
  const [loading, setLoading] = useState(true)
  const [search, setSearch] = useState('')
  const [typeFilter, setTypeFilter] = useState('')
  const [page, setPage] = useState(1)
  const [total, setTotal] = useState(0)
  const [showModal, setShowModal] = useState(false)
  const [editTxn, setEditTxn] = useState<any>(null)

  const loadData = async () => {
    setLoading(true)
    try {
      const [txnRes, catRes, srcRes] = await Promise.all([
        transactionsAPI.list({ page, page_size: 20, search: search || undefined, type: typeFilter || undefined }),
        categoriesAPI.list(),
        transactionsAPI.sources(),
      ])
      setTransactions(txnRes.data.items)
      setTotal(txnRes.data.total)
      setCategories(catRes.data)
      setIncomeSources(srcRes.data.sources || [])
    } catch {
      toast.error('Erro ao carregar transações')
    }
    setLoading(false)
  }

  useEffect(() => { loadData() }, [page, search, typeFilter])

  const handleDelete = async (id: string) => {
    if (!confirm('Excluir transação?')) return
    try {
      await transactionsAPI.delete(id)
      toast.success('Transação excluída')
      loadData()
    } catch {
      toast.error('Erro ao excluir')
    }
  }

  return (
    <div className="space-y-6">
      <div className="flex items-center justify-between">
        <div>
          <h1 className="text-2xl font-bold text-gray-900">Transações</h1>
          <p className="text-sm text-gray-500 mt-0.5">{total} registros</p>
        </div>
        <button className="btn-primary" onClick={() => { setEditTxn(null); setShowModal(true) }}>
          + Nova Transação
        </button>
      </div>

      {/* Filters */}
      <div className="flex flex-wrap gap-3">
        <input
          type="text"
          className="input max-w-xs"
          placeholder="Buscar descrição..."
          value={search}
          onChange={(e) => { setSearch(e.target.value); setPage(1) }}
        />
        <select
          className="input max-w-[160px]"
          value={typeFilter}
          onChange={(e) => { setTypeFilter(e.target.value); setPage(1) }}
        >
          <option value="">Todos os tipos</option>
          <option value="income">Receitas</option>
          <option value="expense">Despesas</option>
        </select>
      </div>

      {/* Table */}
      <div className="card p-0 overflow-hidden">
        <table className="w-full text-sm">
          <thead className="bg-gray-50 border-b border-gray-200">
            <tr>
              <th className="text-left px-4 py-3 font-medium text-gray-600">Data</th>
              <th className="text-left px-4 py-3 font-medium text-gray-600">Descrição</th>
              <th className="text-left px-4 py-3 font-medium text-gray-600">Categoria</th>
              <th className="text-right px-4 py-3 font-medium text-gray-600">Valor</th>
              <th className="px-4 py-3"></th>
            </tr>
          </thead>
          <tbody className="divide-y divide-gray-100">
            {loading ? (
              <tr><td colSpan={5} className="text-center py-12 text-gray-400">Carregando...</td></tr>
            ) : transactions.length === 0 ? (
              <tr><td colSpan={5} className="text-center py-12 text-gray-400">Nenhuma transação encontrada</td></tr>
            ) : transactions.map((txn) => (
              <tr key={txn.id} className="hover:bg-gray-50 transition-colors">
                <td className="px-4 py-3 text-gray-500 whitespace-nowrap">
                  {format(new Date(txn.date), 'dd/MM/yyyy')}
                </td>
                <td className="px-4 py-3">
                  <div className="font-medium text-gray-900 truncate max-w-xs">{txn.description}</div>
                  {txn.source_name && (
                    <div className="text-xs text-gray-400 mt-0.5">{txn.source_name}</div>
                  )}
                  {txn.ai_classified && !txn.user_reviewed && (
                    <span className="text-xs text-purple-500">🤖 classificado por IA</span>
                  )}
                </td>
                <td className="px-4 py-3">
                  {txn.category ? (
                    <span className="inline-flex items-center gap-1 text-xs px-2 py-1 rounded-full bg-gray-100">
                      {txn.category.icon} {txn.category.name}
                    </span>
                  ) : (
                    <span className="text-xs text-gray-400">Sem categoria</span>
                  )}
                </td>
                <td className="px-4 py-3 text-right font-mono font-medium whitespace-nowrap">
                  <span className={txn.type === 'income' ? 'text-green-600' : 'text-red-600'}>
                    {txn.type === 'income' ? '+' : '-'}{fmt(Number(txn.amount))}
                  </span>
                </td>
                <td className="px-4 py-3">
                  <div className="flex gap-2 justify-end">
                    <button
                      onClick={() => { setEditTxn(txn); setShowModal(true) }}
                      className="text-gray-400 hover:text-brand-600 transition-colors text-xs"
                    >
                      ✏️
                    </button>
                    <button
                      onClick={() => handleDelete(txn.id)}
                      className="text-gray-400 hover:text-red-500 transition-colors text-xs"
                    >
                      🗑️
                    </button>
                  </div>
                </td>
              </tr>
            ))}
          </tbody>
        </table>
      </div>

      {/* Pagination */}
      {total > 20 && (
        <div className="flex justify-center gap-2">
          <button className="btn-secondary text-sm" disabled={page <= 1} onClick={() => setPage(p => p - 1)}>
            ← Anterior
          </button>
          <span className="px-3 py-2 text-sm text-gray-500">Página {page}</span>
          <button className="btn-secondary text-sm" disabled={page * 20 >= total} onClick={() => setPage(p => p + 1)}>
            Próxima →
          </button>
        </div>
      )}

      {showModal && (
        <TransactionModal
          txn={editTxn}
          categories={categories}
          incomeSources={incomeSources}
          onClose={() => setShowModal(false)}
          onSaved={loadData}
        />
      )}
    </div>
  )
}

function TransactionModal({ txn, categories, incomeSources, onClose, onSaved }: any) {
  const [form, setForm] = useState({
    description: txn?.description ?? '',
    amount: txn?.amount ?? '',
    type: txn?.type ?? 'expense',
    date: txn?.date ? txn.date.split('T')[0] : new Date().toISOString().split('T')[0],
    category_id: txn?.category?.id ?? '',
    account: txn?.account ?? '',
    notes: txn?.notes ?? '',
    source_name: txn?.source_name ?? '',
    source_document: txn?.source_document ?? '',
    source_type: txn?.source_type ?? 'clt',
    payment_type: txn?.payment_type ?? 'salary',
  })
  const [loading, setLoading] = useState(false)

  const isIncome = form.type === 'income'

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault()
    setLoading(true)
    try {
      const payload: any = {
        description: form.description,
        amount: Number(form.amount),
        type: form.type,
        date: form.date,
        category_id: form.category_id || null,
        account: form.account || null,
        notes: form.notes || null,
      }
      if (isIncome) {
        payload.source_name = form.source_name || null
        payload.source_document = form.source_document || null
        payload.source_type = form.source_type || null
        payload.payment_type = form.payment_type || null
      }
      if (txn) {
        await transactionsAPI.update(txn.id, payload)
        toast.success('Transação atualizada')
      } else {
        await transactionsAPI.create(payload)
        toast.success('Transação criada')
      }
      onSaved()
      onClose()
    } catch (err: any) {
      toast.error(err.response?.data?.detail || 'Erro ao salvar')
    }
    setLoading(false)
  }

  return (
    <div className="fixed inset-0 z-50 flex items-center justify-center bg-black/40 p-4">
      <div className="bg-white rounded-xl shadow-xl w-full max-w-md max-h-[90vh] overflow-y-auto">
        <div className="flex items-center justify-between px-6 py-4 border-b">
          <h2 className="font-semibold text-gray-900">{txn ? 'Editar' : 'Nova'} Transação</h2>
          <button onClick={onClose} className="text-gray-400 hover:text-gray-600">✕</button>
        </div>
        <form onSubmit={handleSubmit} className="p-6 space-y-4">
          <div>
            <label className="block text-sm font-medium text-gray-700 mb-1">Descrição</label>
            <input className="input" value={form.description} onChange={e => setForm({ ...form, description: e.target.value })} required />
          </div>
          <div className="grid grid-cols-2 gap-3">
            <div>
              <label className="block text-sm font-medium text-gray-700 mb-1">Valor</label>
              <input type="number" step="0.01" min="0" className="input" value={form.amount}
                onChange={e => setForm({ ...form, amount: e.target.value })} required />
            </div>
            <div>
              <label className="block text-sm font-medium text-gray-700 mb-1">Tipo</label>
              <select className="input" value={form.type} onChange={e => setForm({ ...form, type: e.target.value })}>
                <option value="expense">Despesa</option>
                <option value="income">Receita</option>
              </select>
            </div>
          </div>
          <div className="grid grid-cols-2 gap-3">
            <div>
              <label className="block text-sm font-medium text-gray-700 mb-1">Data</label>
              <input type="date" className="input" value={form.date}
                onChange={e => setForm({ ...form, date: e.target.value })} required />
            </div>
            <div>
              <label className="block text-sm font-medium text-gray-700 mb-1">Categoria</label>
              <select className="input" value={form.category_id}
                onChange={e => setForm({ ...form, category_id: e.target.value })}>
                <option value="">Sem categoria</option>
                {categories.map((c: any) => (
                  <option key={c.id} value={c.id}>{c.icon} {c.name}</option>
                ))}
              </select>
            </div>
          </div>

          {/* Income-only source fields */}
          {isIncome && (
            <div className="rounded-lg border border-green-100 bg-green-50 p-4 space-y-3">
              <p className="text-xs font-semibold text-green-700 uppercase tracking-wide">📄 Fonte Pagadora</p>
              <div>
                <label className="block text-sm font-medium text-gray-700 mb-1">Nome da Fonte</label>
                <input
                  className="input"
                  list="sources-list"
                  placeholder="Ex: NTT Data, Consultoria XYZ"
                  value={form.source_name}
                  onChange={e => setForm({ ...form, source_name: e.target.value })}
                />
                <datalist id="sources-list">
                  {incomeSources.map((s: string) => <option key={s} value={s} />)}
                </datalist>
              </div>
              <div>
                <label className="block text-sm font-medium text-gray-700 mb-1">CNPJ/CPF (opcional)</label>
                <input
                  className="input"
                  placeholder="00.000.000/0001-00"
                  value={form.source_document}
                  onChange={e => setForm({ ...form, source_document: e.target.value })}
                />
              </div>
              <div className="grid grid-cols-2 gap-3">
                <div>
                  <label className="block text-sm font-medium text-gray-700 mb-1">Tipo de vínculo</label>
                  <select className="input" value={form.source_type}
                    onChange={e => setForm({ ...form, source_type: e.target.value })}>
                    <option value="clt">CLT</option>
                    <option value="cnpj">CNPJ/PJ</option>
                    <option value="other">Outros</option>
                  </select>
                </div>
                <div>
                  <label className="block text-sm font-medium text-gray-700 mb-1">Tipo de pagamento</label>
                  <select className="input" value={form.payment_type}
                    onChange={e => setForm({ ...form, payment_type: e.target.value })}>
                    <option value="salary">Salário</option>
                    <option value="advance">Adiantamento</option>
                    <option value="consulting">Honorários/Consultoria</option>
                    <option value="dividend">Dividendos</option>
                    <option value="other">Outros</option>
                  </select>
                </div>
              </div>
            </div>
          )}

          <div>
            <label className="block text-sm font-medium text-gray-700 mb-1">Conta / Banco</label>
            <input className="input" placeholder="Ex: Nubank, Itaú, Cartão XP" value={form.account}
              onChange={e => setForm({ ...form, account: e.target.value })} />
          </div>
          <div>
            <label className="block text-sm font-medium text-gray-700 mb-1">Notas</label>
            <textarea className="input" rows={2} value={form.notes}
              onChange={e => setForm({ ...form, notes: e.target.value })} />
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
