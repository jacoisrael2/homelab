import datetime as dt
from typing import Optional
from pydantic import BaseModel, field_validator


RESERVATION_TYPES = {"flight", "hotel", "transport", "ticket", "other"}
RESERVATION_STATUSES = {"BOOKED", "PENDING", "REQUIRED", "CANCELLED"}


class ReservationCreate(BaseModel):
    destination_id: Optional[str] = None
    type: str
    name: str
    location: Optional[str] = None
    address: Optional[str] = None
    date: dt.date
    time: Optional[dt.time] = None
    confirmation_code: Optional[str] = None
    amount: Optional[float] = None
    currency_code: Optional[str] = None
    card_charge_date: Optional[dt.date] = None
    payment_method: Optional[str] = None
    is_scheduled_charge: bool = False
    already_charged: bool = False
    notes: Optional[str] = None
    url: Optional[str] = None
    status: str = "PENDING"

    @field_validator(
        'time', 'location', 'address', 'confirmation_code',
        'notes', 'url', 'card_charge_date', 'destination_id', 'payment_method',
        mode='before'
    )
    @classmethod
    def empty_str_to_none(cls, v):
        if v == '' or v is None:
            return None
        return v


class ReservationUpdate(BaseModel):
    destination_id: Optional[str] = None
    type: Optional[str] = None
    name: Optional[str] = None
    location: Optional[str] = None
    address: Optional[str] = None
    date: Optional[dt.date] = None
    time: Optional[dt.time] = None
    confirmation_code: Optional[str] = None
    amount: Optional[float] = None
    currency_code: Optional[str] = None
    card_charge_date: Optional[dt.date] = None
    payment_method: Optional[str] = None
    is_scheduled_charge: Optional[bool] = None
    already_charged: Optional[bool] = None
    notes: Optional[str] = None
    url: Optional[str] = None
    status: Optional[str] = None

    @field_validator(
        'time', 'location', 'address', 'confirmation_code',
        'notes', 'url', 'card_charge_date', 'destination_id', 'payment_method',
        mode='before'
    )
    @classmethod
    def empty_str_to_none(cls, v):
        if v == '' or v is None:
            return None
        return v


class ReservationRead(BaseModel):
    id: str
    trip_id: str
    destination_id: Optional[str] = None
    type: str
    name: str
    location: Optional[str] = None
    address: Optional[str] = None
    date: dt.date
    time: Optional[dt.time] = None
    confirmation_code: Optional[str] = None
    amount: Optional[float] = None
    currency_code: Optional[str] = None
    card_charge_date: Optional[dt.date] = None
    payment_method: Optional[str] = None
    is_scheduled_charge: bool = False
    already_charged: bool = False
    notes: Optional[str] = None
    url: Optional[str] = None
    status: str
    created_at: dt.datetime

    model_config = {"from_attributes": True}


class ScheduledChargesSummary(BaseModel):
    pending_items: list[ReservationRead]
    pending_total: float
    pending_currency: str
    already_charged_total: float
    available_after_all: Optional[float]
    strategy_tip: str
