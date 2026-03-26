from datetime import date, datetime
from typing import Optional, List
from pydantic import BaseModel
from app.schemas.currency import CurrencyRead
from app.schemas.budget import BudgetAllocationSummary


class TripCreate(BaseModel):
    name: str
    description: Optional[str] = None
    start_date: date
    end_date: date
    total_budget: float
    base_currency_code: str
    dietary_restrictions: Optional[str] = None
    cuisine_notes: Optional[str] = None


class TripUpdate(BaseModel):
    name: Optional[str] = None
    description: Optional[str] = None
    start_date: Optional[date] = None
    end_date: Optional[date] = None
    total_budget: Optional[float] = None
    base_currency_code: Optional[str] = None
    dietary_restrictions: Optional[str] = None
    cuisine_notes: Optional[str] = None


class TripRead(BaseModel):
    id: str
    name: str
    description: Optional[str] = None
    start_date: date
    end_date: date
    total_budget: float
    base_currency_code: str
    dietary_restrictions: Optional[str] = None
    cuisine_notes: Optional[str] = None
    created_at: datetime
    updated_at: datetime

    model_config = {"from_attributes": True}


class DestinationBudget(BaseModel):
    destination_id: str
    city: str
    country: str
    total_spent: float


class CategoryBudget(BaseModel):
    category_id: int
    category_name: str
    icon: str
    color: str
    total_spent: float


class CurrencyBudget(BaseModel):
    currency_code: str
    symbol: str
    total_original: float
    total_in_base: float


class BudgetSummary(BaseModel):
    trip_id: str
    trip_name: str
    total_budget: float
    total_spent: float
    remaining: float
    base_currency_code: str
    percent_spent: float
    by_destination: List[DestinationBudget]
    by_category: List[CategoryBudget]
    by_currency: List[CurrencyBudget]
    by_budget: List[BudgetAllocationSummary]


class DailyAlert(BaseModel):
    status: str           # "ok" | "warning" | "danger"
    safe_daily_limit: float
    today_spent: float
    remaining: float
    committed_pending: float = 0.0
    days_remaining: int
    base_currency_code: str
    trip_end_date: date
