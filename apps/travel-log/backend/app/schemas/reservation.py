import datetime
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
    date: str
    time: Optional[str] = None
    confirmation_code: Optional[str] = None
    amount: Optional[float] = None
    currency_code: Optional[str] = None
    card_charge_date: Optional[str] = None
    notes: Optional[str] = None
    url: Optional[str] = None
    status: str = "PENDING"

    @field_validator(
        'time', 'location', 'address', 'confirmation_code',
        'notes', 'url', 'card_charge_date', 'destination_id',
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
    date: Optional[str] = None
    time: Optional[str] = None
    confirmation_code: Optional[str] = None
    amount: Optional[float] = None
    currency_code: Optional[str] = None
    card_charge_date: Optional[str] = None
    notes: Optional[str] = None
    url: Optional[str] = None
    status: Optional[str] = None

    @field_validator(
        'time', 'location', 'address', 'confirmation_code',
        'notes', 'url', 'card_charge_date', 'destination_id',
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
    date: datetime.date
    time: Optional[datetime.time] = None
    confirmation_code: Optional[str] = None
    amount: Optional[float] = None
    currency_code: Optional[str] = None
    card_charge_date: Optional[datetime.date] = None
    notes: Optional[str] = None
    url: Optional[str] = None
    status: str
    created_at: datetime.datetime

    model_config = {"from_attributes": True}
