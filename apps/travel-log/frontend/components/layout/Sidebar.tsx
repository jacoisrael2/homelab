'use client'

import Link from 'next/link'
import { usePathname } from 'next/navigation'
import { Plane, LayoutDashboard, MapPin, Receipt, Briefcase, UtensilsCrossed, FolderLock, NotebookPen, X } from 'lucide-react'
import { cn } from '@/lib/utils'
import ThemeToggle from './ThemeToggle'

interface SidebarProps {
  open: boolean
  onClose: () => void
}

const navItems = [
  { href: '/',           label: 'Dashboard',  icon: LayoutDashboard, color: '' },
  { href: '/trips',      label: 'Viagens',    icon: MapPin,          color: '' },
  { href: '/expenses',   label: 'Gastos',     icon: Receipt,         color: '' },
  { href: '/reservations', label: 'Reservas', icon: Briefcase,       color: '' },
  { href: '/food',       label: 'Comidas',    icon: UtensilsCrossed, color: 'text-amber-600 dark:text-amber-400' },
  { href: '/documents',  label: 'Documentos', icon: FolderLock,      color: 'text-violet-600 dark:text-violet-400' },
  { href: '/notes',      label: 'Notas',      icon: NotebookPen,     color: 'text-teal-600 dark:text-teal-400' },
]

export default function Sidebar({ open, onClose }: SidebarProps) {
  const pathname = usePathname()

  return (
    <>
      {/* Mobile overlay */}
      {open && (
        <div
          className="fixed inset-0 z-20 bg-black/50 md:hidden"
          onClick={onClose}
        />
      )}

      {/* Sidebar panel */}
      <aside
        className={cn(
          'fixed top-0 left-0 z-30 h-full w-64 flex flex-col',
          'bg-white dark:bg-gray-900 border-r border-gray-200 dark:border-gray-800',
          'transition-transform duration-300',
          // On desktop: always visible. On mobile: slide in/out.
          'md:translate-x-0',
          open ? 'translate-x-0' : '-translate-x-full md:translate-x-0'
        )}
      >
        {/* Logo */}
        <div className="flex items-center justify-between px-4 py-5 border-b border-gray-200 dark:border-gray-800">
          <Link href="/" className="flex items-center gap-2" onClick={onClose}>
            <div className="w-8 h-8 bg-primary-600 rounded-lg flex items-center justify-center">
              <Plane size={16} className="text-white" />
            </div>
            <span className="font-bold text-gray-900 dark:text-white text-lg">TravelLog</span>
          </Link>
          <button
            onClick={onClose}
            className="md:hidden p-1 rounded-lg hover:bg-gray-100 dark:hover:bg-gray-800"
          >
            <X size={18} />
          </button>
        </div>

        {/* Nav */}
        <nav className="flex-1 px-3 py-4 space-y-1 overflow-y-auto scrollbar-thin">
          {navItems.map(({ href, label, icon: Icon, color }) => {
            const active = pathname === href || (href !== '/' && pathname.startsWith(href))
            return (
              <Link
                key={href}
                href={href}
                onClick={onClose}
                className={cn(
                  'flex items-center gap-3 px-3 py-2.5 rounded-lg text-sm font-medium transition-colors',
                  active
                    ? 'bg-primary-50 text-primary-700 dark:bg-primary-900/30 dark:text-primary-300'
                    : 'text-gray-600 dark:text-gray-400 hover:bg-gray-100 dark:hover:bg-gray-800 hover:text-gray-900 dark:hover:text-gray-100'
                )}
              >
                <Icon size={18} className={active ? '' : color} />
                {label}
              </Link>
            )
          })}
        </nav>

        {/* Footer */}
        <div className="px-4 py-3 border-t border-gray-200 dark:border-gray-800 flex items-center justify-between">
          <span className="text-xs text-gray-400">v0.1.0</span>
          <ThemeToggle />
        </div>
      </aside>
    </>
  )
}
