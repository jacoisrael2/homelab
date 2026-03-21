'use client'

import { useState } from 'react'
import { Sparkles, RefreshCw, ChevronDown, ChevronUp } from 'lucide-react'
import { getSpiritualGuide } from '@/lib/api'

interface Props {
  destId: string
  cityName: string
  cachedGuide?: string
}

function renderGuide(content: string) {
  // Convert **heading** to styled headings and line breaks to paragraphs
  const lines = content.split('\n')
  return lines.map((line, i) => {
    if (line.startsWith('**') && line.endsWith('**')) {
      return (
        <p key={i} className="font-semibold text-violet-700 dark:text-violet-300 mt-3 mb-1 text-sm">
          {line.replace(/\*\*/g, '')}
        </p>
      )
    }
    if (line.trim() === '') return <br key={i} />
    return <p key={i} className="text-sm text-gray-700 dark:text-gray-300">{line}</p>
  })
}

export default function SpiritualGuideCard({ destId, cityName, cachedGuide }: Props) {
  const [loading, setLoading] = useState(false)
  const [content, setContent] = useState<string | null>(cachedGuide || null)
  const [expanded, setExpanded] = useState(false)
  const [error, setError] = useState<string | null>(null)

  const generate = async (refresh = false) => {
    setLoading(true)
    setError(null)
    try {
      const res = await getSpiritualGuide(destId, refresh)
      setContent(res.content)
      setExpanded(true)
    } catch (e: unknown) {
      const msg = e instanceof Error ? e.message : 'Failed to generate guide'
      if (msg.includes('not configured')) {
        setError('AI not configured — API key needed.')
      } else {
        setError(msg)
      }
    } finally {
      setLoading(false)
    }
  }

  return (
    <div className="bg-white dark:bg-gray-900 rounded-xl border border-violet-100 dark:border-violet-900 overflow-hidden">
      <div className="flex items-center justify-between px-4 py-3">
        <div className="flex items-center gap-2">
          <span className="text-base">🙏</span>
          <span className="text-sm font-semibold text-gray-900 dark:text-white">Spiritual Guide</span>
          {content && <span className="text-xs text-gray-400">{cityName}</span>}
        </div>
        <div className="flex items-center gap-2">
          {content && (
            <button onClick={() => generate(true)} disabled={loading}
              className="p-1 text-gray-400 hover:text-violet-600 dark:hover:text-violet-400" title="Refresh">
              <RefreshCw size={13} className={loading ? 'animate-spin' : ''} />
            </button>
          )}
          {content && (
            <button onClick={() => setExpanded(v => !v)}
              className="p-1 text-gray-400 hover:text-gray-600">
              {expanded ? <ChevronUp size={14} /> : <ChevronDown size={14} />}
            </button>
          )}
          {!content && (
            <button
              onClick={() => generate(false)}
              disabled={loading}
              className="flex items-center gap-1.5 px-3 py-1.5 text-xs font-medium text-violet-700 dark:text-violet-400 border border-violet-200 dark:border-violet-800 rounded-lg hover:bg-violet-50 dark:hover:bg-violet-900/20 disabled:opacity-50 transition-colors"
            >
              <Sparkles size={12} className={loading ? 'animate-spin' : ''} />
              {loading ? 'Generating…' : `Generate for ${cityName}`}
            </button>
          )}
        </div>
      </div>

      {error && (
        <div className="px-4 pb-3 text-xs text-red-500">{error}</div>
      )}

      {content && expanded && (
        <div className="border-t border-violet-50 dark:border-violet-900/50 px-4 py-3 space-y-1 bg-violet-50/30 dark:bg-violet-900/5">
          {renderGuide(content)}
        </div>
      )}

      {content && !expanded && (
        <button onClick={() => setExpanded(true)}
          className="w-full px-4 py-2 text-xs text-violet-600 dark:text-violet-400 hover:bg-violet-50 dark:hover:bg-violet-900/10 text-center border-t border-violet-50 dark:border-violet-900/50">
          Show spiritual guide ↓
        </button>
      )}
    </div>
  )
}
