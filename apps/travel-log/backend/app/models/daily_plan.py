from datetime import datetime, date
from typing import Optional, List
from sqlalchemy import String, Text, Date, Integer, Float, Numeric, Boolean, ForeignKey
from sqlalchemy.orm import Mapped, mapped_column, relationship
from sqlalchemy.dialects.postgresql import TIMESTAMP, UUID
from app.database.session import Base


class DailyPlan(Base):
    __tablename__ = "daily_plans"

    id: Mapped[str] = mapped_column(
        UUID(as_uuid=False), primary_key=True, server_default="gen_random_uuid()"
    )
    destination_id: Mapped[str] = mapped_column(
        UUID(as_uuid=False), ForeignKey("destinations.id", ondelete="CASCADE"), nullable=False
    )
    trip_id: Mapped[str] = mapped_column(
        UUID(as_uuid=False), ForeignKey("trips.id", ondelete="CASCADE"), nullable=False
    )
    plan_date: Mapped[date] = mapped_column(Date, nullable=False)
    day_number: Mapped[Optional[int]] = mapped_column(Integer, nullable=True)
    notes: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    transport_note: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    is_travel_day: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False, server_default="false")
    created_at: Mapped[datetime] = mapped_column(
        TIMESTAMP(timezone=True), default=datetime.utcnow, nullable=False
    )

    destination: Mapped[object] = relationship("Destination", back_populates="daily_plans")
    visits: Mapped[List["PlanVisit"]] = relationship(
        "PlanVisit", back_populates="daily_plan", cascade="all, delete-orphan",
        order_by="PlanVisit.visit_order"
    )


class PlanVisit(Base):
    __tablename__ = "plan_visits"

    id: Mapped[str] = mapped_column(
        UUID(as_uuid=False), primary_key=True, server_default="gen_random_uuid()"
    )
    daily_plan_id: Mapped[str] = mapped_column(
        UUID(as_uuid=False), ForeignKey("daily_plans.id", ondelete="CASCADE"), nullable=False
    )
    name: Mapped[str] = mapped_column(String(255), nullable=False)
    category: Mapped[Optional[str]] = mapped_column(String(50), nullable=True)
    address: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    latitude: Mapped[Optional[float]] = mapped_column(Float, nullable=True)
    longitude: Mapped[Optional[float]] = mapped_column(Float, nullable=True)
    visit_order: Mapped[int] = mapped_column(Integer, default=1, nullable=False)
    estimated_duration_minutes: Mapped[Optional[int]] = mapped_column(Integer, nullable=True)
    opening_time: Mapped[Optional[str]] = mapped_column(String(10), nullable=True)
    closing_time: Mapped[Optional[str]] = mapped_column(String(10), nullable=True)
    ticket_required: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False, server_default="false")
    ticket_price: Mapped[Optional[float]] = mapped_column(Numeric(15, 2), nullable=True)
    ticket_currency: Mapped[Optional[str]] = mapped_column(String(10), nullable=True, server_default="'EUR'")
    reservation_id: Mapped[Optional[str]] = mapped_column(
        UUID(as_uuid=False), ForeignKey("reservations.id", ondelete="SET NULL"), nullable=True
    )
    notes: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    created_at: Mapped[datetime] = mapped_column(
        TIMESTAMP(timezone=True), default=datetime.utcnow, nullable=False
    )

    daily_plan: Mapped["DailyPlan"] = relationship("DailyPlan", back_populates="visits")
