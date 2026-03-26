'use client'

import { useState } from 'react'
import { ChevronDown, ChevronUp, Trash2, PlusCircle, Edit2, Check, X } from 'lucide-react'
import { updateDailyPlan, deleteDailyPlan, reorderVisits } from '@/lib/api'
import type { DailyPlan, PlanVisit } from '@/lib/types'
import ConfirmDeleteModal from '@/components/ui/ConfirmDeleteModal'
import VisitCard from './VisitCard'
import AddVisitForm from './AddVisitForm'
import OptimizeDayButton from '@/components/ai/OptimizeDayButton'

interface Props {
  plan: DailyPlan
  defaultExpanded?: boolean
  onUpdated: (plan: DailyPlan) => void
  onDeleted: () => void
}

function formatPlanDate(dateStr: string) {
  const d = new Date(dateStr + 'T00:00:00')
  return d.toLocaleDateString('pt-BR', { weekday: 'short', month: 'short', day: 'numeric' })
}

export default function DayPlanCard({ plan, defaultExpanded = false, onUpdated, onDeleted }: Props) {
  const [expanded, setExpanded] = useState(defaultExpanded)
  const [showAddForm, setShowAddForm] = useState(false)
  const [editingNotes, setEditingNotes] = useState(false)
  const [saving, setSaving] = useState(false)
  const [deleting, setDeleting] = useState(false)
  const [confirmOpen, setConfirmOpen] = useState(false)
  const [visits, setVisits] = useState<PlanVisit[]>(plan.visits)
  const [notes, setNotes] = useState(plan.notes ?? '')
  const [transportNote, setTransportNote] = useState(plan.transport_note ?? '')
  const [isTravelDay, setIsTravelDay] = useState(plan.is_travel_day)
  const [spiritualIntention, setSpiritualIntention] = useState<string | null>(null)

  const handleToggleTravelDay = async () => {
    const next = !isTravelDay
    setIsTravelDay(next)
    try {
      const updated = await updateDailyPlan(plan.id, { is_travel_day: next })
      onUpdated(updated)
    } catch {
      setIsTravelDay(!next)
    }
  }

  const handleSaveNotes = async () => {
    setSaving(true)
    try {
      const updated = await updateDailyPlan(plan.id, {
        notes: notes || undefined,
        transport_note: transportNote || undefined,
      })
      onUpdated(updated)
      setEditingNotes(false)
    } catch {
      alert('Failed to save')
    } finally {
      setSaving(false)
    }
  }

  const handleDelete = async () => {
    setDeleting(true)
    try {
      await deleteDailyPlan(plan.id)
      setConfirmOpen(false)
      onDeleted()
    } catch {
      alert('Falha ao deletar plano do dia')
      setDeleting(false)
    }
  }

  const handleVisitAdded = (visit: PlanVisit) => {
    setVisits(v => [...v, visit])
    setShowAddForm(false)
  }

  const handleVisitUpdated = (updated: PlanVisit) => {
    setVisits(v => v.map(x => x.id === updated.id ? updated : x))
  }

  const handleVisitDeleted = (visitId: string) => {
    setVisits(v => v.filter(x => x.id !== visitId))
  }

  const handleMoveUp = async (idx: number) => {
    if (idx === 0) return
    const next = [...visits]
    ;[next[idx - 1], next[idx]] = [next[idx], next[idx - 1]]
    const reordered = next.map((v, i) => ({ ...v, visit_order: i + 1 }))
    setVisits(reordered)
    try {
      await reorderVisits(plan.id, reordered.map(v => ({ visit_id: v.id, new_order: v.visit_order })))
    } catch { /* silent */ }
  }

  const handleMoveDown = async (idx: number) => {
    if (idx === visits.length - 1) return
    const next = [...visits]
    ;[next[idx], next[idx + 1]] = [next[idx + 1], next[idx]]
    const reordered = next.map((v, i) => ({ ...v, visit_order: i + 1 }))
    setVisits(reordered)
    try {
      await reorderVisits(plan.id, reordered.map(v => ({ visit_id: v.id, new_order: v.visit_order })))
    } catch { /* silent */ }
  }

  return (
    <div className="rounded-xl border border-gray-200 dark:border-gray-800 overflow-hidden bg-white dark:bg-gray-900">
      {/* Header */}
      <button
        className="w-full flex items-center justify-between px-4 py-3 text-left hover:bg-gray-50 dark:hover:bg-gray-800/50 transition-colors"
        onClick={() => setExpanded(v => !v)}
      >
        <div className="flex items-center gap-3">
          <div className="shrink-0 w-8 h-8 rounded-lg bg-primary-100 dark:bg-primary-900/30 flex items-center justify-center text-sm font-bold text-primary-700 dark:text-primary-300">
            {plan.day_number ?? '?'}
          </div>
          <div>
            <p className="text-sm font-semibold text-gray-900 dark:text-white">
              Day {plan.day_number ?? '?'} — {formatPlanDate(plan.plan_date)}
            </p>
            <p className="text-xs text-gray-400">
              {visits.length} visit{visits.length !== 1 ? 's' : ''}
              {isTravelDay ? ' · 🚆 Travel day' : ''}
            </p>
          </div>
        </div>
        {expanded ? <ChevronUp size={16} className="text-gray-400" /> : <ChevronDown size={16} className="text-gray-400" />}
      </button>

      {/* Expanded content */}
      {expanded && (
        <div className="border-t border-gray-100 dark:border-gray-800 px-4 py-3 space-y-4">
          {/* Travel day warning */}
          {isTravelDay && (
            <div className="rounded-lg bg-amber-50 dark:bg-amber-900/20 border border-amber-200 dark:border-amber-800 px-3 py-2 text-sm text-amber-800 dark:text-amber-300">
              🚆 Travel day — remember to check out and pack time for transport to the next city.
            </div>
          )}

          {/* Spiritual intention from AI */}
          {spiritualIntention && (
            <p className="text-xs text-violet-700 dark:text-violet-300 italic">🙏 {spiritualIntention}</p>
          )}

          {/* AI + Settings row */}
          <div className="flex items-center justify-between flex-wrap gap-2">
            <OptimizeDayButton
              plan={{ ...plan, visits }}
              onApplied={(reordered, intention) => {
                const ordered = [...visits].sort((a, b) => {
                  const ai = reordered.find(r => r.visit_id === a.id)
                  const bi = reordered.find(r => r.visit_id === b.id)
                  return (ai?.new_order ?? 99) - (bi?.new_order ?? 99)
                }).map((v, i) => ({ ...v, visit_order: i + 1 }))
                setVisits(ordered)
                setSpiritualIntention(intention)
              }}
            />
          </div>

          {/* Settings row */}
          <div className="flex items-center justify-between flex-wrap gap-2">
            <label className="flex items-center gap-2 text-sm text-gray-600 dark:text-gray-400 cursor-pointer select-none">
              <input type="checkbox" checked={isTravelDay} onChange={handleToggleTravelDay} className="rounded" />
              Mark as travel day
            </label>
            <div className="flex gap-2">
              <button onClick={() => setEditingNotes(v => !v)}
                className="flex items-center gap-1 text-xs text-gray-400 hover:text-primary-600 dark:hover:text-primary-400">
                <Edit2 size={11} /> Notes
              </button>
              <button onClick={() => setConfirmOpen(true)} disabled={deleting}
                className="flex items-center gap-1 text-xs text-red-400 hover:text-red-600 disabled:opacity-50">
                <Trash2 size={11} /> {deleting ? 'Deletando…' : 'Deletar dia'}
              </button>
            </div>
          </div>

          {/* Notes editing */}
          {editingNotes && (
            <div className="space-y-2">
              <textarea
                value={notes}
                onChange={e => setNotes(e.target.value)}
                placeholder="Day notes..."
                rows={2}
                className="w-full px-3 py-2 text-sm border border-gray-200 dark:border-gray-700 rounded-lg bg-white dark:bg-gray-900 focus:outline-none focus:ring-2 focus:ring-primary-500 resize-none"
              />
              {isTravelDay && (
                <input
                  value={transportNote}
                  onChange={e => setTransportNote(e.target.value)}
                  placeholder="Transport note (e.g. Train to Roma at 14:00)"
                  className="w-full px-3 py-2 text-sm border border-gray-200 dark:border-gray-700 rounded-lg bg-white dark:bg-gray-900 focus:outline-none focus:ring-2 focus:ring-primary-500"
                />
              )}
              <div className="flex justify-end gap-2">
                <button onClick={() => setEditingNotes(false)} className="flex items-center gap-1 text-xs text-gray-500 hover:text-gray-700">
                  <X size={11} /> Cancel
                </button>
                <button onClick={handleSaveNotes} disabled={saving}
                  className="flex items-center gap-1 px-3 py-1 text-xs font-medium bg-primary-600 text-white rounded-lg hover:bg-primary-700 disabled:opacity-50">
                  <Check size={11} /> {saving ? 'Saving…' : 'Save'}
                </button>
              </div>
            </div>
          )}

          {/* Notes display */}
          {!editingNotes && notes && (
            <p className="text-xs text-gray-500 dark:text-gray-400 italic">{notes}</p>
          )}
          {!editingNotes && isTravelDay && transportNote && (
            <p className="text-xs text-amber-700 dark:text-amber-400">🚆 {transportNote}</p>
          )}

          <ConfirmDeleteModal
            open={confirmOpen}
            title={`Deletar Dia ${plan.day_number ?? ''} — ${formatPlanDate(plan.plan_date)}?`}
            description={`${visits.length} visita${visits.length !== 1 ? 's' : ''} também serão removidas.`}
            confirmLabel="Sim, deletar dia"
            loading={deleting}
            onConfirm={handleDelete}
            onCancel={() => setConfirmOpen(false)}
          />

          {/* Visits */}
          <div className="space-y-2">
            {visits.map((visit, idx) => (
              <VisitCard
                key={visit.id}
                visit={visit}
                isFirst={idx === 0}
                isLast={idx === visits.length - 1}
                onMoveUp={() => handleMoveUp(idx)}
                onMoveDown={() => handleMoveDown(idx)}
                onUpdated={handleVisitUpdated}
                onDeleted={() => handleVisitDeleted(visit.id)}
              />
            ))}
          </div>

          {/* Add visit */}
          {showAddForm ? (
            <AddVisitForm
              planId={plan.id}
              nextOrder={visits.length + 1}
              onAdded={handleVisitAdded}
              onCancel={() => setShowAddForm(false)}
            />
          ) : (
            <button
              onClick={() => setShowAddForm(true)}
              className="w-full flex items-center justify-center gap-2 py-2 text-sm text-primary-600 dark:text-primary-400 border border-dashed border-primary-200 dark:border-primary-800 rounded-lg hover:bg-primary-50 dark:hover:bg-primary-900/10 transition-colors"
            >
              <PlusCircle size={14} /> Add Visit
            </button>
          )}
        </div>
      )}
    </div>
  )
}
