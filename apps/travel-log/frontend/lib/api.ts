import type {
  Trip, Destination, Activity, Expense, ExpenseCategory,
  Currency, BudgetSummary, ExchangeRate, ConvertResponse, DailySummary,
  TripBudget, Reservation, ScheduledChargesSummary, WorldCountry, WorldCity, DailyAlert,
  DailyPlan, PlanVisit, OptimizeResponse, SpiritualGuideResponse, ChatResponse,
  CommittedExpense, FoodSuggestion, TravelDocumentMeta, TravelNote,
} from './types'

// Server components run inside the pod — use internal cluster DNS.
// Client components run in the browser — use the public ingress URL (baked at build time).
const BASE =
  typeof window === 'undefined'
    ? (process.env.INTERNAL_API_URL || 'http://backend.travel-log.svc.cluster.local:8000/api')
    : (process.env.NEXT_PUBLIC_API_URL || 'http://travel-log.jaco.lab/api')

async function req<T>(path: string, options?: RequestInit): Promise<T> {
  const res = await fetch(`${BASE}${path}`, {
    headers: { 'Content-Type': 'application/json' },
    ...options,
  })
  if (!res.ok) {
    const error = await res.text()
    throw new Error(`API error ${res.status}: ${error}`)
  }
  if (res.status === 204) return undefined as T
  return res.json()
}

// ── Trips ──────────────────────────────────────────────────────────────────
export const getTrips = () => req<Trip[]>('/trips', { cache: 'no-store' })
export const getTrip = (id: string) => req<Trip>(`/trips/${id}`, { cache: 'no-store' })
export const createTrip = (data: Partial<Trip>) =>
  req<Trip>('/trips', { method: 'POST', body: JSON.stringify(data) })
export const updateTrip = (id: string, data: Partial<Trip>) =>
  req<Trip>(`/trips/${id}`, { method: 'PUT', body: JSON.stringify(data) })
export const deleteTrip = (id: string) =>
  req<void>(`/trips/${id}`, { method: 'DELETE' })

// ── Budget ─────────────────────────────────────────────────────────────────
export const getBudgetSummary = (tripId: string) =>
  req<BudgetSummary>(`/trips/${tripId}/budget-summary`, { cache: 'no-store' })
export const getDailySummaries = (tripId: string) =>
  req<DailySummary[]>(`/trips/${tripId}/daily-summaries`, { cache: 'no-store' })
export const getDailyAlert = (tripId: string) =>
  req<DailyAlert>(`/trips/${tripId}/daily-alert`, { cache: 'no-store' })

// ── Destinations ───────────────────────────────────────────────────────────
export const getDestinations = (tripId: string) =>
  req<Destination[]>(`/trips/${tripId}/destinations`, { cache: 'no-store' })
export const createDestination = (tripId: string, data: Partial<Destination>) =>
  req<Destination>(`/trips/${tripId}/destinations`, { method: 'POST', body: JSON.stringify(data) })
export const updateDestination = (id: string, data: Partial<Destination>) =>
  req<Destination>(`/destinations/${id}`, { method: 'PUT', body: JSON.stringify(data) })
export const deleteDestination = (id: string) =>
  req<void>(`/destinations/${id}`, { method: 'DELETE' })
export const geocodeDestination = (id: string) =>
  req<Destination>(`/destinations/${id}/geocode`, { method: 'POST' })
export const geocodeAllDestinations = (tripId: string) =>
  req<{ updated: number; total: number }>(
    `/destinations/geocode-all?trip_id=${tripId}`,
    { method: 'POST' }
  )

// ── Activities ─────────────────────────────────────────────────────────────
export const getActivities = (destId: string) =>
  req<Activity[]>(`/destinations/${destId}/activities`, { cache: 'no-store' })
export const createActivity = (destId: string, data: Partial<Activity>) =>
  req<Activity>(`/destinations/${destId}/activities`, { method: 'POST', body: JSON.stringify(data) })
export const updateActivity = (id: string, data: Partial<Activity>) =>
  req<Activity>(`/activities/${id}`, { method: 'PUT', body: JSON.stringify(data) })
export const deleteActivity = (id: string) =>
  req<void>(`/activities/${id}`, { method: 'DELETE' })

// ── Expenses ───────────────────────────────────────────────────────────────
export const getExpenses = (tripId: string, destId?: string) => {
  const params = destId ? `?destination_id=${destId}` : ''
  return req<Expense[]>(`/trips/${tripId}/expenses${params}`, { cache: 'no-store' })
}
export const createExpense = (tripId: string, data: Partial<Expense>) =>
  req<Expense>(`/trips/${tripId}/expenses`, { method: 'POST', body: JSON.stringify(data) })
export const updateExpense = (id: string, data: Partial<Expense>) =>
  req<Expense>(`/expenses/${id}`, { method: 'PUT', body: JSON.stringify(data) })
export const deleteExpense = (id: string) =>
  req<void>(`/expenses/${id}`, { method: 'DELETE' })
export const getExpenseCategories = () =>
  req<ExpenseCategory[]>('/expense-categories', { cache: 'force-cache' })

// ── Reservations ───────────────────────────────────────────────────────────
export const getReservations = (tripId: string) =>
  req<Reservation[]>(`/trips/${tripId}/reservations`, { cache: 'no-store' })
export const createReservation = (tripId: string, data: Partial<Reservation>) =>
  req<Reservation>(`/trips/${tripId}/reservations`, { method: 'POST', body: JSON.stringify(data) })
export const updateReservation = (id: string, data: Partial<Reservation>) =>
  req<Reservation>(`/reservations/${id}`, { method: 'PUT', body: JSON.stringify(data) })
export const deleteReservation = (id: string) =>
  req<void>(`/reservations/${id}`, { method: 'DELETE' })
export const getScheduledCharges = (tripId: string) =>
  req<ScheduledChargesSummary>(`/trips/${tripId}/scheduled-charges`, { cache: 'no-store' })
export const markReservationCharged = (id: string) =>
  req<Reservation>(`/reservations/${id}`, {
    method: 'PUT',
    body: JSON.stringify({ already_charged: true }),
  })

// ── Trip Budgets ────────────────────────────────────────────────────────────
export const getTripBudgets = (tripId: string) =>
  req<TripBudget[]>(`/trips/${tripId}/budgets`, { cache: 'no-store' })
export const createTripBudget = (tripId: string, data: { currency_code: string; amount: number }) =>
  req<TripBudget>(`/trips/${tripId}/budgets`, { method: 'POST', body: JSON.stringify(data) })
export const updateTripBudget = (tripId: string, currencyCode: string, amount: number) =>
  req<TripBudget>(`/trips/${tripId}/budgets/${currencyCode}`, {
    method: 'PUT',
    body: JSON.stringify({ amount }),
  })
export const deleteTripBudget = (tripId: string, currencyCode: string) =>
  req<void>(`/trips/${tripId}/budgets/${currencyCode}`, { method: 'DELETE' })

// ── Daily Plans ─────────────────────────────────────────────────────────────
export const getDailyPlans = (destId: string) =>
  req<DailyPlan[]>(`/destinations/${destId}/daily-plans`, { cache: 'no-store' })
export const createDailyPlan = (destId: string, data: Partial<DailyPlan>) =>
  req<DailyPlan>(`/destinations/${destId}/daily-plans`, { method: 'POST', body: JSON.stringify(data) })
export const updateDailyPlan = (planId: string, data: Partial<DailyPlan>) =>
  req<DailyPlan>(`/daily-plans/${planId}`, { method: 'PUT', body: JSON.stringify(data) })
export const deleteDailyPlan = (planId: string) =>
  req<void>(`/daily-plans/${planId}`, { method: 'DELETE' })
export const addVisit = (planId: string, data: Partial<PlanVisit>) =>
  req<PlanVisit>(`/daily-plans/${planId}/visits`, { method: 'POST', body: JSON.stringify(data) })
export const updateVisit = (visitId: string, data: Partial<PlanVisit>) =>
  req<PlanVisit>(`/visits/${visitId}`, { method: 'PUT', body: JSON.stringify(data) })
export const deleteVisit = (visitId: string) =>
  req<void>(`/visits/${visitId}`, { method: 'DELETE' })
export const reorderVisits = (planId: string, items: { visit_id: string; new_order: number }[]) =>
  req<void>(`/daily-plans/${planId}/reorder`, { method: 'POST', body: JSON.stringify(items) })

// ── AI ──────────────────────────────────────────────────────────────────────
export const optimizeDay = (planId: string) =>
  req<OptimizeResponse>(`/ai/optimize-day/${planId}`, { method: 'POST' })
export const getSpiritualGuide = (destId: string, forceRefresh = false) =>
  req<SpiritualGuideResponse>(`/ai/spiritual-guide/${destId}${forceRefresh ? '?force_refresh=true' : ''}`, { method: 'POST' })
export const tripChat = (tripId: string, message: string) =>
  req<ChatResponse>(`/ai/chat/${tripId}`, { method: 'POST', body: JSON.stringify({ message }) })

// ── Committed Expenses ──────────────────────────────────────────────────────
export const getCommittedExpenses = (tripId: string) =>
  req<CommittedExpense[]>(`/trips/${tripId}/committed-expenses`, { cache: 'no-store' })
export const createCommittedExpense = (tripId: string, data: Partial<CommittedExpense>) =>
  req<CommittedExpense>(`/trips/${tripId}/committed-expenses`, { method: 'POST', body: JSON.stringify(data) })
export const updateCommittedExpense = (id: string, data: Partial<CommittedExpense>) =>
  req<CommittedExpense>(`/committed-expenses/${id}`, { method: 'PUT', body: JSON.stringify(data) })
export const deleteCommittedExpense = (id: string) =>
  req<void>(`/committed-expenses/${id}`, { method: 'DELETE' })
export const markCommittedExpenseCharged = (id: string) =>
  req<CommittedExpense>(`/committed-expenses/${id}/mark-charged`, { method: 'POST' })

// ── World Cities / Countries ────────────────────────────────────────────────
export const getWorldCountries = () =>
  req<WorldCountry[]>('/world/countries', { cache: 'force-cache' })
export const searchWorldCities = (countryCode: string, q: string, limit = 10) =>
  req<WorldCity[]>(`/world/cities?country_code=${encodeURIComponent(countryCode)}&q=${encodeURIComponent(q)}&limit=${limit}`)
export const searchWorldGlobal = (q: string, limit = 15) =>
  req<WorldCity[]>(`/world/search?q=${encodeURIComponent(q)}&limit=${limit}`)

// ── Currencies ─────────────────────────────────────────────────────────────
export const getCurrencies = () =>
  req<Currency[]>('/currencies', { cache: 'force-cache' })

// ── Exchange Rates ─────────────────────────────────────────────────────────
export const getExchangeRates = () =>
  req<ExchangeRate[]>('/exchange-rates', { cache: 'no-store' })
export const convertAmount = (
  amount: number,
  from_currency: string,
  to_currency: string,
  trip_id?: string,
) =>
  req<ConvertResponse>('/exchange-rates/convert', {
    method: 'POST',
    body: JSON.stringify({ amount, from_currency, to_currency, trip_id }),
  })
export const refreshExchangeRates = () =>
  req('/exchange-rates/refresh', { method: 'POST' })

// ── Food Suggestions ──────────────────────────────────────────────────────
export const getFoodSuggestions = (tripId: string) =>
  req<FoodSuggestion[]>(`/trips/${tripId}/food-suggestions`, { cache: 'no-store' })

export const generateFoodSuggestions = (tripId: string, destination_id: string, force_refresh = false) =>
  req<FoodSuggestion>(`/trips/${tripId}/food-suggestions`, {
    method: 'POST',
    body: JSON.stringify({ destination_id, force_refresh }),
  })

// ── Travel Documents ───────────────────────────────────────────────────────
export const getDocuments = (tripId: string) =>
  req<TravelDocumentMeta[]>(`/documents?trip_id=${tripId}`, { cache: 'no-store' })

export const getDocumentViewUrl = (docId: number) => `${BASE}/documents/${docId}/view`
export const getDocumentDownloadUrl = (docId: number) => `${BASE}/documents/${docId}/download`
export const getDocumentThumbnailUrl = (docId: number) => `${BASE}/documents/${docId}/thumbnail`

export const uploadDocument = async (formData: FormData): Promise<TravelDocumentMeta> => {
  const res = await fetch(`${BASE}/documents/upload`, {
    method: 'POST',
    body: formData,
    // NO Content-Type header — let browser set multipart boundary
  })
  if (!res.ok) {
    const error = await res.text()
    throw new Error(`API error ${res.status}: ${error}`)
  }
  return res.json()
}

export const updateDocument = (docId: number, data: { name?: string; category?: string; notes?: string }) =>
  req<TravelDocumentMeta>(`/documents/${docId}`, { method: 'PUT', body: JSON.stringify(data) })

export const deleteDocument = (docId: number) =>
  req<void>(`/documents/${docId}`, { method: 'DELETE' })

// ── Travel Notes ───────────────────────────────────────────────────────────
export const getNotes = (
  tripId: string,
  filters?: { destination_id?: string; category?: string; is_done?: boolean },
) => {
  const params = new URLSearchParams({ trip_id: tripId })
  if (filters?.destination_id) params.append('destination_id', filters.destination_id)
  if (filters?.category) params.append('category', filters.category)
  if (filters?.is_done !== undefined) params.append('is_done', String(filters.is_done))
  return req<TravelNote[]>(`/notes?${params}`, { cache: 'no-store' })
}
export const createNote = (data: Partial<TravelNote>) =>
  req<TravelNote>('/notes', { method: 'POST', body: JSON.stringify(data) })
export const updateNote = (id: number, data: Partial<TravelNote>) =>
  req<TravelNote>(`/notes/${id}`, { method: 'PUT', body: JSON.stringify(data) })
export const toggleNote = (id: number) =>
  req<TravelNote>(`/notes/${id}/toggle`, { method: 'PATCH' })
export const deleteNote = (id: number) =>
  req<void>(`/notes/${id}`, { method: 'DELETE' })
