'use client'

import { Menu } from 'lucide-react'

interface TopNavProps {
  onMenuClick: () => void
  title?: string
}

export default function TopNav({ onMenuClick, title }: TopNavProps) {
  return (
    <header className="sticky top-0 z-10 h-14 flex items-center gap-3 px-4 bg-white dark:bg-gray-900 border-b border-gray-200 dark:border-gray-800">
      <button
        onClick={onMenuClick}
        className="md:hidden p-2 rounded-lg hover:bg-gray-100 dark:hover:bg-gray-800"
        aria-label="Open menu"
      >
        <Menu size={20} />
      </button>
      {title && (
        <h1 className="text-base font-semibold text-gray-900 dark:text-white truncate">
          {title}
        </h1>
      )}
    </header>
  )
}
