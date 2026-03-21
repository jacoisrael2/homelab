from datetime import date, time, datetime
from typing import Optional
from pydantic import BaseModel


class ActivityCreate(BaseModel):
    name: str
    activity_date: Optional[date] = None
    activity_time: Optional[time] = None
    description: Optional[str] = None
    estimated_cost: Optional[float] = None
    currency_code: Optional[str] = None


class ActivityUpdate(BaseModel):
    name: Optional[str] = None
    activity_date: Optional[date] = None
    activity_time: Optional[time] = None
    description: Optional[str] = None
    estimated_cost: Optional[float] = None
    currency_code: Optional[str] = None


class ActivityRead(BaseModel):
    id: str
    destination_id: str
    name: str
    activity_date: Optional[date] = None
    activity_time: Optional[time] = None
    description: Optional[str] = None
    estimated_cost: Optional[float] = None
    currency_code: Optional[str] = None
    created_at: datetime

    model_config = {"from_attributes": True}
