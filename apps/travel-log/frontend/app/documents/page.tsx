'use client'

import { useState, useEffect, useRef } from 'react'
import {
  FolderLock, Upload, Eye, Download, Trash2, Lock, FileText,
  Image, X, ChevronLeft, ChevronRight, Loader2
} from 'lucide-react'
import { getTrips, getDocuments, uploadDocument, deleteDocument, getDocumentViewUrl, getDocumentDownloadUrl, getDocumentThumbnailUrl } from '@/lib/api'
import type { Trip, TravelDocumentMeta } from '@/lib/types'

const CATEGORIES = [
  { key: 'all', label: 'Todos' },
  { key: 'passport', label: 'Passaporte' },
  { key: 'visa', label: 'Vistos' },
  { key: 'ticket', label: 'Passagens' },
  { key: 'hotel', label: 'Hotéis' },
  { key: 'insurance', label: 'Seguros' },
  { key: 'id_card', label: 'Identidade' },
  { key: 'vaccination', label: 'Vacinação' },
  { key: 'other', label: 'Outros' },
]

const CATEGORY_COLORS: Record<string, string> = {
  passport: 'bg-blue-100 text-blue-700',
  visa: 'bg-purple-100 text-purple-700',
  ticket: 'bg-green-100 text-green-700',
  hotel: 'bg-orange-100 text-orange-700',
  insurance: 'bg-red-100 text-red-700',
  id_card: 'bg-indigo-100 text-indigo-700',
  vaccination: 'bg-teal-100 text-teal-700',
  other: 'bg-gray-100 text-gray-700',
}

function formatBytes(bytes: number): string {
  if (bytes < 1024) return `${bytes} B`
  if (bytes < 1024 * 1024) return `${(bytes / 1024).toFixed(1)} KB`
  return `${(bytes / 1024 / 1024).toFixed(1)} MB`
}

function formatDate(dateStr: string): string {
  return new Date(dateStr).toLocaleDateString('pt-BR')
}

function DocCard({ doc, onView, onDelete }: { doc: TravelDocumentMeta; onView: () => void; onDelete: () => void }) {
  const isImage = doc.file_type.startsWith('image/')
  const isPdf = doc.file_type === 'application/pdf'
  const catLabel = CATEGORIES.find(c => c.key === doc.category)?.label || doc.category
  const catColor = CATEGORY_COLORS[doc.category] || 'bg-gray-100 text-gray-700'

  return (
    <div className="bg-white rounded-xl border border-gray-200 overflow-hidden">
      {/* Thumbnail area */}
      <div className="h-32 bg-gray-50 flex items-center justify-center relative">
        {doc.has_thumbnail && isImage ? (
          // eslint-disable-next-line @next/next/no-img-element
          <img
            src={getDocumentThumbnailUrl(doc.id)}
            alt={doc.name}
            className="w-full h-full object-cover"
          />
        ) : (
          <div className={`w-14 h-14 rounded-xl flex items-center justify-center ${isPdf ? 'bg-red-50' : 'bg-gray-100'}`}>
            {isPdf ? (
              <FileText size={28} className="text-red-500" />
            ) : (
              <Image size={28} className="text-gray-400" />
            )}
          </div>
        )}
        {doc.is_sensitive && (
          <div className="absolute top-2 right-2 bg-white/90 rounded-full p-1">
            <Lock size={12} className="text-gray-600" />
          </div>
        )}
      </div>

      {/* Info */}
      <div className="p-3 space-y-2">
        <p className="text-sm font-medium text-gray-900 truncate" title={doc.name}>{doc.name}</p>
        <div className="flex items-center justify-between">
          <span className={`text-xs px-2 py-0.5 rounded-full font-medium ${catColor}`}>{catLabel}</span>
          <span className="text-xs text-gray-400">{formatBytes(doc.file_size)}</span>
        </div>
        <p className="text-xs text-gray-400">{formatDate(doc.created_at)}</p>

        {/* Actions */}
        <div className="flex gap-1.5 pt-1">
          <button
            onClick={onView}
            className="flex-1 flex items-center justify-center gap-1 py-1.5 text-xs font-medium text-gray-600 bg-gray-50 hover:bg-gray-100 rounded-lg min-h-[36px]"
          >
            <Eye size={12} /> Ver
          </button>
          <a
            href={getDocumentDownloadUrl(doc.id)}
            download={doc.file_name}
            className="flex-1 flex items-center justify-center gap-1 py-1.5 text-xs font-medium text-gray-600 bg-gray-50 hover:bg-gray-100 rounded-lg min-h-[36px]"
          >
            <Download size={12} /> Baixar
          </a>
          <button
            onClick={onDelete}
            className="flex items-center justify-center px-2 py-1.5 text-xs text-red-500 bg-red-50 hover:bg-red-100 rounded-lg min-h-[36px]"
          >
            <Trash2 size={12} />
          </button>
        </div>
      </div>
    </div>
  )
}

function ViewModal({ doc, docs, onClose, onDelete }: { doc: TravelDocumentMeta; docs: TravelDocumentMeta[]; onClose: () => void; onDelete: (id: number) => void }) {
  const idx = docs.findIndex(d => d.id === doc.id)
  const [currentIdx, setCurrentIdx] = useState(idx)
  const current = docs[currentIdx]
  const isImage = current.file_type.startsWith('image/')

  return (
    <div className="fixed inset-0 z-50 bg-black/80 flex flex-col">
      <div className="flex items-center justify-between p-4 text-white">
        <div>
          <p className="font-medium">{current.name}</p>
          <p className="text-sm text-gray-400">{current.file_name}</p>
        </div>
        <div className="flex gap-2">
          <a
            href={getDocumentDownloadUrl(current.id)}
            download={current.file_name}
            className="flex items-center gap-1 px-3 py-1.5 bg-white/20 hover:bg-white/30 rounded-lg text-sm"
          >
            <Download size={14} /> Baixar
          </a>
          <button onClick={onClose} className="p-1.5 bg-white/20 hover:bg-white/30 rounded-lg">
            <X size={18} />
          </button>
        </div>
      </div>

      <div className="flex-1 relative flex items-center justify-center">
        {currentIdx > 0 && (
          <button
            onClick={() => setCurrentIdx(i => i - 1)}
            className="absolute left-4 p-2 bg-white/20 hover:bg-white/30 rounded-full text-white"
          >
            <ChevronLeft size={20} />
          </button>
        )}
        <div className="w-full h-full flex items-center justify-center p-4">
          {isImage ? (
            // eslint-disable-next-line @next/next/no-img-element
            <img
              src={getDocumentViewUrl(current.id)}
              alt={current.name}
              className="max-w-full max-h-full object-contain rounded-lg"
            />
          ) : (
            <iframe
              src={getDocumentViewUrl(current.id)}
              className="w-full h-full rounded-lg bg-white"
              title={current.name}
            />
          )}
        </div>
        {currentIdx < docs.length - 1 && (
          <button
            onClick={() => setCurrentIdx(i => i + 1)}
            className="absolute right-4 p-2 bg-white/20 hover:bg-white/30 rounded-full text-white"
          >
            <ChevronRight size={20} />
          </button>
        )}
      </div>
    </div>
  )
}

function UploadModal({ tripId, onClose, onUploaded }: { tripId: string; onClose: () => void; onUploaded: (doc: TravelDocumentMeta) => void }) {
  const [name, setName] = useState('')
  const [category, setCategory] = useState('other')
  const [notes, setNotes] = useState('')
  const [isSensitive, setIsSensitive] = useState(true)
  const [file, setFile] = useState<File | null>(null)
  const [uploading, setUploading] = useState(false)
  const [error, setError] = useState('')
  const [progress, setProgress] = useState(0)
  const [dragging, setDragging] = useState(false)
  const inputRef = useRef<HTMLInputElement>(null)

  const handleFile = (f: File) => {
    setFile(f)
    if (!name) setName(f.name.replace(/\.[^.]+$/, ''))
  }

  const handleDrop = (e: React.DragEvent) => {
    e.preventDefault()
    setDragging(false)
    const f = e.dataTransfer.files[0]
    if (f) handleFile(f)
  }

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault()
    if (!file || !name) return
    setUploading(true)
    setError('')
    setProgress(20)

    const formData = new FormData()
    formData.append('trip_id', tripId)
    formData.append('name', name)
    formData.append('category', category)
    formData.append('notes', notes)
    formData.append('is_sensitive', String(isSensitive))
    formData.append('file', file)

    try {
      setProgress(60)
      const doc = await uploadDocument(formData)
      setProgress(100)
      onUploaded(doc)
    } catch (e: unknown) {
      setError(e instanceof Error ? e.message : 'Erro ao fazer upload')
      setProgress(0)
    } finally {
      setUploading(false)
    }
  }

  return (
    <div className="fixed inset-0 z-50 bg-black/50 flex items-center justify-center p-4">
      <div className="bg-white rounded-2xl w-full max-w-md shadow-xl">
        <div className="flex items-center justify-between p-5 border-b border-gray-100">
          <h2 className="font-semibold text-gray-900">Upload de Documento</h2>
          <button onClick={onClose} className="p-1 hover:bg-gray-100 rounded-lg">
            <X size={18} />
          </button>
        </div>

        <form onSubmit={handleSubmit} className="p-5 space-y-4">
          {/* Drop area */}
          <div
            onDragOver={e => { e.preventDefault(); setDragging(true) }}
            onDragLeave={() => setDragging(false)}
            onDrop={handleDrop}
            onClick={() => inputRef.current?.click()}
            className={`border-2 border-dashed rounded-xl p-6 text-center cursor-pointer transition-colors ${
              dragging ? 'border-violet-400 bg-violet-50' : 'border-gray-200 hover:border-violet-300 hover:bg-gray-50'
            }`}
          >
            <input
              ref={inputRef}
              type="file"
              accept=".pdf,.jpg,.jpeg,.png,.webp,.heic,.gif"
              className="hidden"
              onChange={e => e.target.files?.[0] && handleFile(e.target.files[0])}
            />
            {file ? (
              <div className="space-y-1">
                <FileText size={24} className="mx-auto text-violet-500" />
                <p className="text-sm font-medium text-gray-900">{file.name}</p>
                <p className="text-xs text-gray-400">{formatBytes(file.size)}</p>
              </div>
            ) : (
              <div className="space-y-2">
                <Upload size={24} className="mx-auto text-gray-300" />
                <p className="text-sm text-gray-500">Arraste um arquivo ou clique para selecionar</p>
                <p className="text-xs text-gray-400">PDF, JPG, PNG, WEBP — máx. 20MB</p>
              </div>
            )}
          </div>

          <div>
            <label className="text-xs font-medium text-gray-500 block mb-1">Nome do documento *</label>
            <input
              type="text"
              value={name}
              onChange={e => setName(e.target.value)}
              placeholder="Ex: Passaporte João"
              required
              className="w-full text-sm border border-gray-200 rounded-lg px-3 py-2 focus:outline-none focus:ring-2 focus:ring-violet-500"
            />
          </div>

          <div>
            <label className="text-xs font-medium text-gray-500 block mb-1">Categoria</label>
            <select
              value={category}
              onChange={e => setCategory(e.target.value)}
              className="w-full text-sm border border-gray-200 rounded-lg px-3 py-2 focus:outline-none focus:ring-2 focus:ring-violet-500"
            >
              {CATEGORIES.filter(c => c.key !== 'all').map(c => (
                <option key={c.key} value={c.key}>{c.label}</option>
              ))}
            </select>
          </div>

          <div>
            <label className="text-xs font-medium text-gray-500 block mb-1">Observações</label>
            <textarea
              value={notes}
              onChange={e => setNotes(e.target.value)}
              rows={2}
              className="w-full text-sm border border-gray-200 rounded-lg px-3 py-2 focus:outline-none focus:ring-2 focus:ring-violet-500 resize-none"
            />
          </div>

          <label className="flex items-center gap-2 cursor-pointer">
            <input
              type="checkbox"
              checked={isSensitive}
              onChange={e => setIsSensitive(e.target.checked)}
              className="rounded"
            />
            <span className="text-sm text-gray-700 flex items-center gap-1">
              <Lock size={12} /> Marcar como confidencial
            </span>
          </label>

          {error && (
            <div className="bg-red-50 border border-red-200 rounded-lg p-3">
              <p className="text-sm text-red-700">{error}</p>
            </div>
          )}

          {uploading && progress > 0 && (
            <div className="h-2 bg-gray-100 rounded-full overflow-hidden">
              <div
                className="h-full bg-violet-500 rounded-full transition-all duration-300"
                style={{ width: `${progress}%` }}
              />
            </div>
          )}

          <div className="flex gap-2 pt-1">
            <button
              type="button"
              onClick={onClose}
              className="flex-1 py-2.5 text-sm font-medium text-gray-600 border border-gray-200 rounded-lg hover:bg-gray-50 min-h-[44px]"
            >
              Cancelar
            </button>
            <button
              type="submit"
              disabled={uploading || !file || !name}
              className="flex-1 py-2.5 text-sm font-medium text-white bg-violet-500 hover:bg-violet-600 rounded-lg disabled:opacity-50 disabled:cursor-not-allowed min-h-[44px] flex items-center justify-center gap-2"
            >
              {uploading ? <Loader2 size={14} className="animate-spin" /> : <Upload size={14} />}
              {uploading ? 'Enviando...' : 'Fazer Upload'}
            </button>
          </div>
        </form>
      </div>
    </div>
  )
}

export default function DocumentsPage() {
  const [trips, setTrips] = useState<Trip[]>([])
  const [selectedTripId, setSelectedTripId] = useState('')
  const [documents, setDocuments] = useState<TravelDocumentMeta[]>([])
  const [loading, setLoading] = useState(false)
  const [categoryFilter, setCategoryFilter] = useState('all')
  const [viewingDoc, setViewingDoc] = useState<TravelDocumentMeta | null>(null)
  const [showUpload, setShowUpload] = useState(false)

  useEffect(() => {
    getTrips().then(t => {
      setTrips(t)
      if (t.length > 0) setSelectedTripId(t[0].id)
    })
  }, [])

  useEffect(() => {
    if (!selectedTripId) return
    setLoading(true)
    getDocuments(selectedTripId)
      .then(setDocuments)
      .finally(() => setLoading(false))
  }, [selectedTripId])

  const handleDelete = async (id: number) => {
    if (!confirm('Remover este documento?')) return
    await deleteDocument(id)
    setDocuments(prev => prev.filter(d => d.id !== id))
  }

  const filtered = categoryFilter === 'all'
    ? documents
    : documents.filter(d => d.category === categoryFilter)

  return (
    <div className="max-w-4xl mx-auto space-y-6">
      {/* Header */}
      <div className="flex items-center justify-between">
        <div className="flex items-center gap-3">
          <div className="w-10 h-10 bg-violet-100 rounded-xl flex items-center justify-center">
            <FolderLock size={20} className="text-violet-600" />
          </div>
          <div>
            <h1 className="text-xl font-bold text-gray-900">Documentos</h1>
            <p className="text-sm text-gray-500">Cofre digital da viagem</p>
          </div>
        </div>
        <button
          onClick={() => setShowUpload(true)}
          className="flex items-center gap-2 px-4 py-2 bg-violet-500 text-white rounded-lg text-sm font-medium hover:bg-violet-600 min-h-[44px]"
        >
          <Upload size={16} /> Upload
        </button>
      </div>

      {/* Trip + Category selectors */}
      <div className="bg-white rounded-xl border border-gray-200 p-4 space-y-3">
        <div>
          <label className="text-xs font-medium text-gray-500 block mb-1">Viagem</label>
          <select
            value={selectedTripId}
            onChange={e => setSelectedTripId(e.target.value)}
            className="w-full max-w-xs text-sm border border-gray-200 rounded-lg px-3 py-2 bg-white focus:outline-none focus:ring-2 focus:ring-violet-500"
          >
            {trips.map(t => (
              <option key={t.id} value={t.id}>{t.name}</option>
            ))}
          </select>
        </div>

        {/* Category tabs */}
        <div className="flex gap-1 flex-wrap">
          {CATEGORIES.map(c => (
            <button
              key={c.key}
              onClick={() => setCategoryFilter(c.key)}
              className={`px-3 py-1.5 text-xs font-medium rounded-lg transition-colors ${
                categoryFilter === c.key
                  ? 'bg-violet-500 text-white'
                  : 'bg-gray-100 text-gray-600 hover:bg-gray-200'
              }`}
            >
              {c.label}
            </button>
          ))}
        </div>
      </div>

      {/* Documents grid */}
      {loading ? (
        <div className="grid grid-cols-2 md:grid-cols-3 lg:grid-cols-4 gap-4">
          {Array.from({ length: 4 }).map((_, i) => (
            <div key={i} className="bg-white rounded-xl border border-gray-200 animate-pulse">
              <div className="h-32 bg-gray-100 rounded-t-xl" />
              <div className="p-3 space-y-2">
                <div className="h-3 bg-gray-100 rounded w-3/4" />
                <div className="h-3 bg-gray-100 rounded w-1/2" />
              </div>
            </div>
          ))}
        </div>
      ) : filtered.length > 0 ? (
        <div className="grid grid-cols-2 md:grid-cols-3 lg:grid-cols-4 gap-4">
          {filtered.map(doc => (
            <DocCard
              key={doc.id}
              doc={doc}
              onView={() => setViewingDoc(doc)}
              onDelete={() => handleDelete(doc.id)}
            />
          ))}
        </div>
      ) : (
        <div className="text-center py-16 text-gray-400">
          <FolderLock size={40} className="mx-auto mb-3 opacity-30" />
          <p className="font-medium text-gray-500">Nenhum documento</p>
          <p className="text-sm mt-1">Clique em &quot;Upload&quot; para adicionar</p>
        </div>
      )}

      {/* Modals */}
      {viewingDoc && (
        <ViewModal
          doc={viewingDoc}
          docs={filtered}
          onClose={() => setViewingDoc(null)}
          onDelete={handleDelete}
        />
      )}

      {showUpload && selectedTripId && (
        <UploadModal
          tripId={selectedTripId}
          onClose={() => setShowUpload(false)}
          onUploaded={doc => {
            setDocuments(prev => [doc, ...prev])
            setShowUpload(false)
          }}
        />
      )}
    </div>
  )
}
