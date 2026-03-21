import TripForm from '@/components/trips/TripForm'
import Link from 'next/link'
import { ArrowLeft } from 'lucide-react'

export default function NewTripPage() {
  return (
    <div className="max-w-lg mx-auto">
      <Link href="/trips" className="inline-flex items-center gap-1.5 text-sm text-gray-500 hover:text-gray-700 dark:text-gray-400 dark:hover:text-gray-200 mb-5">
        <ArrowLeft size={14} /> Back to trips
      </Link>
      <div className="bg-white dark:bg-gray-900 rounded-xl border border-gray-200 dark:border-gray-800 p-6">
        <h1 className="text-xl font-bold text-gray-900 dark:text-white mb-6">New Trip</h1>
        <TripForm />
      </div>
    </div>
  )
}
