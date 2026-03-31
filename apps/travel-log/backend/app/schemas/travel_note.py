import datetime as dt
from typing import Optional
from pydantic import BaseModel, Field, field_validator


class TravelNoteCreate(BaseModel):
    trip_id: str
    destination_id: Optional[str] = None
    title: str = Field(..., min_length=1, max_length=300)
    content: str = Field(..., min_length=1)
    category: str = "general"
    priority: str = "medium"
    is_done: bool = False
    tags: Optional[str] = None
    order_index: int = 0

    @field_validator("destination_id", "tags", mode="before")
    @classmethod
    def empty_str_to_none(cls, v):
        return None if v == "" else v


class TravelNoteUpdate(BaseModel):
    title: Optional[str] = None
    content: Optional[str] = None
    category: Optional[str] = None
    priority: Optional[str] = None
    is_done: Optional[bool] = None
    tags: Optional[str] = None
    order_index: Optional[int] = None
    destination_id: Optional[str] = None

    @field_validator("destination_id", "tags", mode="before")
    @classmethod
    def empty_str_to_none(cls, v):
        return None if v == "" else v


class TravelNoteRead(BaseModel):
    id: int
    trip_id: str
    destination_id: Optional[str] = None
    destination_city: Optional[str] = None
    title: str
    content: str
    category: str
    priority: str
    is_done: bool
    tags: Optional[str] = None
    order_index: int
    created_at: dt.datetime
    updated_at: dt.datetime

    model_config = {"from_attributes": True}
