'use client'

import { useRouter } from 'next/navigation'
import TripCard from '@/components/trips/TripCard'
import type { Trip } from '@/lib/types'

interface Props {
  trips: Trip[]
}

export default function DashboardTripList({ trips }: Props) {
  const router = useRouter()
  return (
    <>
      {trips.map(trip => (
        <TripCard key={trip.id} trip={trip} onDeleted={() => router.refresh()} />
      ))}
    </>
  )
}
