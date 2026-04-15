export interface Currency {
  code: string
  name: string
  symbol: string
  type: 'fiat' | 'stablecoin'
  is_active: boolean
  peg_to?: string
}

export interface Trip {
  id: string
  name: string
  description?: string
  start_date: string
  end_date: string
  total_budget: number
  base_currency_code: string
  dietary_restrictions?: string
  cuisine_notes?: string
  created_at: string
  updated_at: string
}

export interface Destination {
  id: string
  trip_id: string
  city: string
  country: string
  arrival_date: string
  departure_date: string
  accommodation_name?: string
  accommodation_address?: string
  accommodation_checkin_date?: string
  accommodation_checkin_time?: string
  accommodation_checkout_date?: string
  accommodation_checkout_time?: string
  accommodation_confirmation?: string
  accommodation_url?: string
  accommodation_price?: number
  accommodation_currency?: string
  transport_type?: string
  notes?: string
  latitude?: number
  longitude?: number
  place_id?: string
  maps_url?: string
  address?: string
  google_maps_link?: string
  directions_link?: string
  status: 'upcoming' | 'current' | 'completed'
  sort_order: number
  spiritual_guide?: string
  activities?: Activity[]
  created_at: string
}

export interface WorldCountry {
  code: string
  name: string
  emoji: string
}

export interface WorldCity {
  city: string
  country: string
  country_code: string
  emoji: string
  latitude: number | null
  longitude: number | null
}

export interface Activity {
  id: string
  destination_id: string
  name: string
  activity_date?: string
  activity_time?: string
  description?: string
  estimated_cost?: number
  currency_code?: string
  created_at: string
}

export interface ExpenseCategory {
  id: number
  name: string
  icon: string
  color: string
  is_default: boolean
  group_name?: string
  sort_order?: number
}

export interface Expense {
  id: string
  trip_id: string
  destination_id?: string
  category_id: number
  category?: ExpenseCategory
  amount: number
  currency_code: string
  amount_in_base: number
  exchange_rate_used?: number
  description?: string
  expense_date: string
  receipt_url?: string
  payment_method?: string
  created_at: string
  updated_at: string
}

export interface DestinationBudget {
  destination_id: string
  city: string
  country: string
  total_spent: number
}

export interface CategoryBudget {
  category_id: number
  category_name: string
  icon: string
  color: string
  total_spent: number
}

export interface CurrencyBudget {
  currency_code: string
  symbol: string
  total_original: number
  total_in_base: number
}

export interface Reservation {
  id: string
  trip_id: string
  destination_id?: string
  type: 'flight' | 'hotel' | 'transport' | 'ticket' | 'other'
  name: string
  location?: string
  address?: string
  date: string
  time?: string
  confirmation_code?: string
  amount?: number
  currency_code?: string
  card_charge_date?: string
  payment_method?: string
  is_scheduled_charge: boolean
  already_charged: boolean
  notes?: string
  url?: string
  status: 'BOOKED' | 'PENDING' | 'REQUIRED' | 'CANCELLED'
  created_at: string
}

export interface ScheduledChargesSummary {
  pending_items: Reservation[]
  pending_total: number
  pending_currency: string
  already_charged_total: number
  available_after_all?: number
  strategy_tip: string
}

export interface TripBudget {
  trip_id: string
  currency_code: string
  amount: number
  notes?: string
  created_at: string
}

export interface BudgetAllocationSummary {
  currency_code: string
  symbol: string
  allocated: number
  spent: number
  remaining: number
  percent_spent: number
}

export interface BudgetSummary {
  trip_id: string
  trip_name: string
  total_budget: number
  total_spent: number
  remaining: number
  base_currency_code: string
  percent_spent: number
  by_destination: DestinationBudget[]
  by_category: CategoryBudget[]
  by_currency: CurrencyBudget[]
  by_budget: BudgetAllocationSummary[]
}

export interface ExchangeRate {
  id: number
  base_currency: string
  target_currency: string
  rate: number
  source?: string
  fetched_at: string
}

export interface TripCurrencySettings {
  trip_id: string
  base_currency_code: string
  auto_convert: boolean
  custom_usdc_rate?: number
  custom_usdt_rate?: number
}

export interface ConvertResponse {
  amount: number
  from_currency: string
  to_currency: string
  converted_amount: number
  rate_used: number
  is_stablecoin_peg: boolean
}

export interface DailySummary {
  trip_id: string
  destination_id?: string
  expense_date: string
  total_in_base: number
  total_by_category: Record<string, number>
}

export interface OptimizedVisit {
  visit_id: string
  name?: string
  suggested_arrival?: string
  suggested_departure?: string
  travel_from_previous?: string
  travel_mode?: string
  neighborhood?: string
  notes?: string
  // backward compat
  suggested_time?: string
  travel_time_from_previous?: string
}

export interface OptimizeResponse {
  hotel_departure_time?: string
  optimized_order: OptimizedVisit[]
  total_route_distance?: string
  total_walking_time: string
  warnings: string[]
  spiritual_intention: string
  summary: string
}

export interface SpiritualGuideResponse {
  content: string
  cached: boolean
}

export interface ChatResponse {
  reply: string
}

export interface PlanVisit {
  id: string
  daily_plan_id: string
  name: string
  category?: string
  address?: string
  latitude?: number
  longitude?: number
  visit_order: number
  estimated_duration_minutes?: number
  opening_time?: string
  closing_time?: string
  ticket_required: boolean
  ticket_price?: number
  ticket_currency?: string
  reservation_id?: string
  notes?: string
  created_at: string
}

export interface DailyPlan {
  id: string
  destination_id: string
  trip_id: string
  plan_date: string
  day_number?: number
  notes?: string
  transport_note?: string
  is_travel_day: boolean
  created_at: string
  visits: PlanVisit[]
}

export interface DailyAlert {
  status: 'ok' | 'warning' | 'danger'
  safe_daily_limit: number
  today_spent: number
  remaining: number
  committed_pending: number
  days_remaining: number
  base_currency_code: string
  trip_end_date: string
}

export interface CommittedExpense {
  id: string
  trip_id: string
  name: string
  category: string
  amount: number
  currency_code: string
  amount_in_base?: number
  due_date: string
  destination?: string
  confirmation_code?: string
  payment_method: string
  notes?: string
  status: 'pending' | 'charged' | 'cancelled'
  created_at: string
}

export interface FoodDish {
  name: string
  local_name?: string
  description: string
  where_to_find?: string
  price_range_eur?: string
  spicy_level: number
  is_safe: boolean
  warning?: string
}

export interface FoodSuggestion {
  id: number
  trip_id: string
  destination_id: string
  city: string
  dishes: FoodDish[]
  created_at: string
  cached: boolean
}

export type NoteCategory = 'general' | 'sightseeing' | 'restaurant' | 'tip' | 'memory' | 'todo' | 'transport' | 'emergency'
export type NotePriority = 'low' | 'medium' | 'high'

export interface TravelNote {
  id: number
  trip_id: string
  destination_id?: string
  destination_city?: string
  title: string
  content: string
  category: NoteCategory
  priority: NotePriority
  is_done: boolean
  tags?: string
  order_index: number
  created_at: string
  updated_at: string
}

export interface TravelDocumentMeta {
  id: number
  trip_id: string
  name: string
  category: string
  file_name: string
  file_type: string
  file_size: number
  notes?: string
  is_sensitive: boolean
  created_at: string
  has_thumbnail: boolean
}
