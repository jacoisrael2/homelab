import datetime as dt
from typing import Optional
from pydantic import BaseModel, field_validator


class CommittedExpenseCreate(BaseModel):
    name: str
    category: str = "other"
    amount: float
    currency_code: str = "EUR"
    amount_in_base: Optional[float] = None
    due_date: dt.date
    destination: Optional[str] = None
    confirmation_code: Optional[str] = None
    payment_method: str = "wise"
    notes: Optional[str] = None
    status: str = "pending"

    @field_validator("destination", "confirmation_code", "notes", mode="before")
    @classmethod
    def empty_str_to_none(cls, v):
        return None if v == "" or v is None else v


class CommittedExpenseUpdate(BaseModel):
    name: Optional[str] = None
    category: Optional[str] = None
    amount: Optional[float] = None
    currency_code: Optional[str] = None
    amount_in_base: Optional[float] = None
    due_date: Optional[dt.date] = None
    destination: Optional[str] = None
    confirmation_code: Optional[str] = None
    payment_method: Optional[str] = None
    notes: Optional[str] = None
    status: Optional[str] = None

    @field_validator("destination", "confirmation_code", "notes", mode="before")
    @classmethod
    def empty_str_to_none(cls, v):
        return None if v == "" or v is None else v


class CommittedExpenseRead(BaseModel):
    id: str
    trip_id: str
    name: str
    category: str
    amount: float
    currency_code: str
    amount_in_base: Optional[float] = None
    due_date: dt.date
    destination: Optional[str] = None
    confirmation_code: Optional[str] = None
    payment_method: str
    notes: Optional[str] = None
    status: str
    created_at: dt.datetime

    model_config = {"from_attributes": True}
