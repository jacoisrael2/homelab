from datetime import date, datetime
from typing import Optional, List
from pydantic import BaseModel
from app.schemas.activity import ActivityRead


class DestinationCreate(BaseModel):
    city: str
    country: str
    arrival_date: date
    departure_date: date
    accommodation_name: Optional[str] = None
    accommodation_address: Optional[str] = None
    accommodation_checkin_date: Optional[date] = None
    accommodation_checkin_time: Optional[str] = None
    accommodation_checkout_date: Optional[date] = None
    accommodation_checkout_time: Optional[str] = None
    accommodation_confirmation: Optional[str] = None
    accommodation_url: Optional[str] = None
    accommodation_price: Optional[float] = None
    accommodation_currency: Optional[str] = "EUR"
    transport_type: Optional[str] = None
    notes: Optional[str] = None
    latitude: Optional[float] = None
    longitude: Optional[float] = None
    place_id: Optional[str] = None
    maps_url: Optional[str] = None
    address: Optional[str] = None
    status: str = "upcoming"
    sort_order: int = 0


class DestinationUpdate(BaseModel):
    city: Optional[str] = None
    country: Optional[str] = None
    arrival_date: Optional[date] = None
    departure_date: Optional[date] = None
    accommodation_name: Optional[str] = None
    accommodation_address: Optional[str] = None
    accommodation_checkin_date: Optional[date] = None
    accommodation_checkin_time: Optional[str] = None
    accommodation_checkout_date: Optional[date] = None
    accommodation_checkout_time: Optional[str] = None
    accommodation_confirmation: Optional[str] = None
    accommodation_url: Optional[str] = None
    accommodation_price: Optional[float] = None
    accommodation_currency: Optional[str] = None
    transport_type: Optional[str] = None
    notes: Optional[str] = None
    latitude: Optional[float] = None
    longitude: Optional[float] = None
    place_id: Optional[str] = None
    maps_url: Optional[str] = None
    address: Optional[str] = None
    status: Optional[str] = None
    sort_order: Optional[int] = None


class DestinationRead(BaseModel):
    id: str
    trip_id: str
    city: str
    country: str
    arrival_date: date
    departure_date: date
    accommodation_name: Optional[str] = None
    accommodation_address: Optional[str] = None
    accommodation_checkin_date: Optional[date] = None
    accommodation_checkin_time: Optional[str] = None
    accommodation_checkout_date: Optional[date] = None
    accommodation_checkout_time: Optional[str] = None
    accommodation_confirmation: Optional[str] = None
    accommodation_url: Optional[str] = None
    accommodation_price: Optional[float] = None
    accommodation_currency: Optional[str] = None
    transport_type: Optional[str] = None
    notes: Optional[str] = None
    latitude: Optional[float] = None
    longitude: Optional[float] = None
    place_id: Optional[str] = None
    maps_url: Optional[str] = None
    address: Optional[str] = None
    google_maps_link: Optional[str] = None
    directions_link: Optional[str] = None
    status: str
    sort_order: int
    spiritual_guide: Optional[str] = None
    created_at: datetime
    activities: List[ActivityRead] = []

    model_config = {"from_attributes": True}
