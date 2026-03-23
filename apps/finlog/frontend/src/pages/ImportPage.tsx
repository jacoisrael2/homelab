import { useCallback, useState } from 'react'
import { useDropzone } from 'react-dropzone'
import toast from 'react-hot-toast'
import { format } from 'date-fns'
import { importAPI } from '../services/api'
import clsx from 'clsx'

const fmt = (v: number) => v.toLocaleString('pt-BR', { style: 'currency', currency: 'BRL' })

export default function ImportPage() {
  const [loading, setLoading] = useState(false)
  const [result, setResult] = useState<any>(null)

  const onDrop = useCallback(async (files: File[]) => {
    if (!files[0]) return
    setLoading(true)
    setResult(null)
    try {
      const res = await importAPI.upload(files[0])
      setResult(res.data)
      toast.success(`${res.data.imported} transações importadas!`)
    } catch (err: any) {
      toast.error(err.response?.data?.detail || 'Erro ao importar arquivo')
    }
    setLoading(false)
  }, [])

  const { getRootProps, getInputProps, isDragActive } = useDropzone({
    onDrop,
    accept: {
      'application/octet-stream': ['.ofx', '.qfx'],
      'text/csv': ['.csv'],
      'application/vnd.openxmlformats-officedocument.spreadsheetml.sheet': ['.xlsx'],
      'application/vnd.ms-excel': ['.xls'],
    },
    maxFiles: 1,
    disabled: loading,
  })

  return (
    <div className="space-y-6 max-w-3xl">
      <div>
        <h1 className="text-2xl font-bold text-gray-900">Importar Extrato</h1>
        <p className="text-gray-500 text-sm mt-1">
          Suporte para OFX, QFX, CSV e Excel. As transações serão classificadas automaticamente por IA.
        </p>
      </div>

      {/* Drop zone */}
      <div
        {...getRootProps()}
        className={clsx(
          'border-2 border-dashed rounded-xl p-12 text-center cursor-pointer transition-colors',
          isDragActive ? 'border-brand-500 bg-brand-50' : 'border-gray-300 hover:border-brand-400 hover:bg-gray-50',
          loading && 'opacity-50 cursor-not-allowed'
        )}
      >
        <input {...getInputProps()} />
        <div className="text-5xl mb-4">{loading ? '⏳' : isDragActive ? '📂' : '📁'}</div>
        {loading ? (
          <p className="text-gray-600 font-medium">Processando e classificando com IA...</p>
        ) : isDragActive ? (
          <p className="text-brand-600 font-medium">Solte o arquivo aqui</p>
        ) : (
          <>
            <p className="text-gray-700 font-medium">Arraste e solte seu extrato aqui</p>
            <p className="text-gray-400 text-sm mt-1">ou clique para selecionar</p>
            <p className="text-gray-400 text-xs mt-3">OFX · QFX · CSV · XLSX · XLS · máx. 10MB</p>
          </>
        )}
      </div>

      {/* How it works */}
      <div className="card">
        <h2 className="font-semibold text-gray-900 mb-3">Como funciona</h2>
        <div className="grid grid-cols-1 sm:grid-cols-3 gap-4 text-sm">
          {[
            { icon: '📤', step: '1. Upload', desc: 'Faça upload do seu extrato bancário no formato OFX, CSV ou Excel.' },
            { icon: '🤖', step: '2. IA Classifica', desc: 'Nossas IA analisa e categoriza automaticamente cada transação.' },
            { icon: '✅', step: '3. Revise', desc: 'Revise e ajuste as categorias conforme necessário.' },
          ].map(({ icon, step, desc }) => (
            <div key={step} className="flex gap-3">
              <span className="text-2xl">{icon}</span>
              <div>
                <p className="font-medium text-gray-800">{step}</p>
                <p className="text-gray-500 text-xs mt-0.5">{desc}</p>
              </div>
            </div>
          ))}
        </div>
      </div>

      {/* Result */}
      {result && (
        <div className="space-y-4">
          <div className="card">
            <h2 className="font-semibold text-gray-900 mb-4">Resultado da Importação</h2>
            <div className="grid grid-cols-2 sm:grid-cols-4 gap-4 text-center">
              <Stat label="Importadas" value={result.imported} color="text-green-600" />
              <Stat label="Duplicadas" value={result.duplicates} color="text-yellow-600" />
              <Stat label="Erros" value={result.errors} color="text-red-600" />
              <Stat label="Total" value={result.total_rows} color="text-gray-700" />
            </div>
          </div>

          {result.transactions.length > 0 && (
            <div className="card p-0 overflow-hidden">
              <div className="px-4 py-3 border-b border-gray-100 bg-gray-50">
                <h3 className="font-medium text-gray-700 text-sm">Últimas importadas</h3>
              </div>
              <table className="w-full text-sm">
                <thead className="border-b border-gray-100">
                  <tr>
                    <th className="text-left px-4 py-2 text-gray-500 font-medium">Data</th>
                    <th className="text-left px-4 py-2 text-gray-500 font-medium">Descrição</th>
                    <th className="text-left px-4 py-2 text-gray-500 font-medium">Categoria</th>
                    <th className="text-right px-4 py-2 text-gray-500 font-medium">Valor</th>
                  </tr>
                </thead>
                <tbody className="divide-y divide-gray-50">
                  {result.transactions.slice(0, 20).map((txn: any) => (
                    <tr key={txn.id} className="hover:bg-gray-50">
                      <td className="px-4 py-2 text-gray-500 whitespace-nowrap">
                        {format(new Date(txn.date), 'dd/MM/yyyy')}
                      </td>
                      <td className="px-4 py-2 max-w-xs truncate">
                        <span className="text-gray-800">{txn.description}</span>
                        {txn.ai_classified && (
                          <span className="ml-2 text-xs text-purple-500">🤖</span>
                        )}
                      </td>
                      <td className="px-4 py-2">
                        {txn.category ? (
                          <span className="text-xs px-2 py-0.5 rounded-full bg-gray-100 text-gray-600">
                            {txn.category.icon} {txn.category.name}
                          </span>
                        ) : (
                          <span className="text-xs text-gray-400">—</span>
                        )}
                      </td>
                      <td className={`px-4 py-2 text-right font-mono font-medium ${txn.type === 'income' ? 'text-green-600' : 'text-red-600'}`}>
                        {txn.type === 'income' ? '+' : '-'}{fmt(Number(txn.amount))}
                      </td>
                    </tr>
                  ))}
                </tbody>
              </table>
            </div>
          )}
        </div>
      )}
    </div>
  )
}

function Stat({ label, value, color }: { label: string; value: number; color: string }) {
  return (
    <div>
      <p className={`text-3xl font-bold ${color}`}>{value}</p>
      <p className="text-xs text-gray-500 mt-0.5">{label}</p>
    </div>
  )
}
