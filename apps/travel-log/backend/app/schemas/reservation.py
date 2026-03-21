from datetime import date, time, datetime
from typing import Optional
from pydantic import BaseModel


RESERVATION_TYPES = {"flight", "hotel", "transport", "ticket", "other"}
RESERVATION_STATUSES = {"BOOKED", "PENDING", "REQUIRED", "CANCELLED"}


class ReservationCreate(BaseModel):
    destination_id: Optional[str] = None
    type: str
    name: str
    location: Optional[str] = None
    address: Optional[str] = None
    date: date
    time: Optional[time] = None
    confirmation_code: Optional[str] = None
    amount: Optional[float] = None
    currency_code: Optional[str] = None
    card_charge_date: Optional[date] = None
    notes: Optional[str] = None
    url: Optional[str] = None
    status: str = "PENDING"


class ReservationUpdate(BaseModel):
    destination_id: Optional[str] = None
    type: Optional[str] = None
    name: Optional[str] = None
    location: Optional[str] = None
    address: Optional[str] = None
    date: Optional[date] = None
    time: Optional[time] = None
    confirmation_code: Optional[str] = None
    amount: Optional[float] = None
    currency_code: Optional[str] = None
    card_charge_date: Optional[date] = None
    notes: Optional[str] = None
    url: Optional[str] = None
    status: Optional[str] = None


class ReservationRead(BaseModel):
    id: str
    trip_id: str
    destination_id: Optional[str] = None
    type: str
    name: str
    location: Optional[str] = None
    address: Optional[str] = None
    date: date
    time: Optional[time] = None
    confirmation_code: Optional[str] = None
    amount: Optional[float] = None
    currency_code: Optional[str] = None
    card_charge_date: Optional[date] = None
    notes: Optional[str] = None
    url: Optional[str] = None
    status: str
    created_at: datetime

    model_config = {"from_attributes": True}
