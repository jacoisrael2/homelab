from datetime import datetime, date
from typing import Optional, List
from sqlalchemy import String, Text, Date, Integer, Float, Numeric, ForeignKey
from sqlalchemy.orm import Mapped, mapped_column, relationship
from sqlalchemy.dialects.postgresql import TIMESTAMP, UUID
from app.database.session import Base


class Destination(Base):
    __tablename__ = "destinations"

    id: Mapped[str] = mapped_column(
        UUID(as_uuid=False), primary_key=True, server_default="gen_random_uuid()"
    )
    trip_id: Mapped[str] = mapped_column(
        UUID(as_uuid=False), ForeignKey("trips.id", ondelete="CASCADE"), nullable=False
    )
    city: Mapped[str] = mapped_column(String(255), nullable=False)
    country: Mapped[str] = mapped_column(String(255), nullable=False)
    arrival_date: Mapped[date] = mapped_column(Date, nullable=False)
    departure_date: Mapped[date] = mapped_column(Date, nullable=False)
    accommodation_name: Mapped[Optional[str]] = mapped_column(String(255), nullable=True)
    accommodation_address: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    accommodation_checkin_date: Mapped[Optional[date]] = mapped_column(Date, nullable=True)
    accommodation_checkin_time: Mapped[Optional[str]] = mapped_column(String(10), nullable=True)
    accommodation_checkout_date: Mapped[Optional[date]] = mapped_column(Date, nullable=True)
    accommodation_checkout_time: Mapped[Optional[str]] = mapped_column(String(10), nullable=True)
    accommodation_confirmation: Mapped[Optional[str]] = mapped_column(String(100), nullable=True)
    accommodation_url: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    accommodation_price: Mapped[Optional[float]] = mapped_column(Numeric(15, 2), nullable=True)
    accommodation_currency: Mapped[Optional[str]] = mapped_column(String(10), nullable=True, default="EUR")
    # How the traveller arrived to this city (flight, train, bus, car, ferry, other)
    transport_type: Mapped[Optional[str]] = mapped_column(String(100), nullable=True)
    notes: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    latitude: Mapped[Optional[float]] = mapped_column(Float, nullable=True)
    longitude: Mapped[Optional[float]] = mapped_column(Float, nullable=True)
    place_id: Mapped[Optional[str]] = mapped_column(String(200), nullable=True)
    maps_url: Mapped[Optional[str]] = mapped_column(String(500), nullable=True)
    address: Mapped[Optional[str]] = mapped_column(String(300), nullable=True)
    spiritual_guide: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    # upcoming → current → completed (drives UI color badge)
    status: Mapped[str] = mapped_column(String(20), default="upcoming", nullable=False)
    sort_order: Mapped[int] = mapped_column(Integer, default=0, nullable=False)
    created_at: Mapped[datetime] = mapped_column(
        TIMESTAMP(timezone=True), default=datetime.utcnow, nullable=False
    )

    # Relationships
    trip: Mapped[object] = relationship("Trip", back_populates="destinations")
    activities: Mapped[List["Activity"]] = relationship(
        "Activity", back_populates="destination", cascade="all, delete-orphan",
        order_by="Activity.activity_date"
    )
    daily_plans: Mapped[List["DailyPlan"]] = relationship(
        "DailyPlan", back_populates="destination", cascade="all, delete-orphan"
    )
    expenses: Mapped[List["Expense"]] = relationship("Expense", back_populates="destination")
    travel_notes: Mapped[list] = relationship("TravelNote", back_populates="destination")
