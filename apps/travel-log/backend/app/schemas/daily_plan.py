from datetime import date, datetime
from typing import Optional, List
from pydantic import BaseModel


class PlanVisitCreate(BaseModel):
    name: str
    category: Optional[str] = None
    address: Optional[str] = None
    latitude: Optional[float] = None
    longitude: Optional[float] = None
    visit_order: int = 1
    estimated_duration_minutes: Optional[int] = None
    opening_time: Optional[str] = None
    closing_time: Optional[str] = None
    ticket_required: bool = False
    ticket_price: Optional[float] = None
    ticket_currency: Optional[str] = "EUR"
    reservation_id: Optional[str] = None
    notes: Optional[str] = None


class PlanVisitUpdate(BaseModel):
    name: Optional[str] = None
    category: Optional[str] = None
    address: Optional[str] = None
    latitude: Optional[float] = None
    longitude: Optional[float] = None
    visit_order: Optional[int] = None
    estimated_duration_minutes: Optional[int] = None
    opening_time: Optional[str] = None
    closing_time: Optional[str] = None
    ticket_required: Optional[bool] = None
    ticket_price: Optional[float] = None
    ticket_currency: Optional[str] = None
    reservation_id: Optional[str] = None
    notes: Optional[str] = None


class PlanVisitRead(BaseModel):
    id: str
    daily_plan_id: str
    name: str
    category: Optional[str] = None
    address: Optional[str] = None
    latitude: Optional[float] = None
    longitude: Optional[float] = None
    visit_order: int
    estimated_duration_minutes: Optional[int] = None
    opening_time: Optional[str] = None
    closing_time: Optional[str] = None
    ticket_required: bool
    ticket_price: Optional[float] = None
    ticket_currency: Optional[str] = None
    reservation_id: Optional[str] = None
    notes: Optional[str] = None
    created_at: datetime

    model_config = {"from_attributes": True}


class DailyPlanCreate(BaseModel):
    plan_date: date
    day_number: Optional[int] = None
    notes: Optional[str] = None
    transport_note: Optional[str] = None
    is_travel_day: bool = False


class DailyPlanUpdate(BaseModel):
    notes: Optional[str] = None
    transport_note: Optional[str] = None
    is_travel_day: Optional[bool] = None


class DailyPlanRead(BaseModel):
    id: str
    destination_id: str
    trip_id: str
    plan_date: date
    day_number: Optional[int] = None
    notes: Optional[str] = None
    transport_note: Optional[str] = None
    is_travel_day: bool
    created_at: datetime
    visits: List[PlanVisitRead] = []

    model_config = {"from_attributes": True}


class ReorderItem(BaseModel):
    visit_id: str
    new_order: int
