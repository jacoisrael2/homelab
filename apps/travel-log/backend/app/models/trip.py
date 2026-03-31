from datetime import datetime, date
from typing import Optional
from sqlalchemy import String, Text, Date, Numeric, ForeignKey
from sqlalchemy.orm import Mapped, mapped_column, relationship
from sqlalchemy.dialects.postgresql import TIMESTAMP, UUID
from app.database.session import Base


class Trip(Base):
    __tablename__ = "trips"

    id: Mapped[str] = mapped_column(
        UUID(as_uuid=False), primary_key=True, server_default="gen_random_uuid()"
    )
    name: Mapped[str] = mapped_column(String(255), nullable=False)
    description: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    start_date: Mapped[date] = mapped_column(Date, nullable=False)
    end_date: Mapped[date] = mapped_column(Date, nullable=False)
    total_budget: Mapped[float] = mapped_column(Numeric(15, 2), nullable=False)
    base_currency_code: Mapped[str] = mapped_column(
        String(10), ForeignKey("currencies.code"), nullable=False
    )
    dietary_restrictions: Mapped[Optional[str]] = mapped_column(Text, nullable=True)  # JSON array as text
    cuisine_notes: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    created_at: Mapped[datetime] = mapped_column(
        TIMESTAMP(timezone=True), default=datetime.utcnow, nullable=False
    )
    updated_at: Mapped[datetime] = mapped_column(
        TIMESTAMP(timezone=True), default=datetime.utcnow, onupdate=datetime.utcnow, nullable=False
    )

    # Relationships
    destinations: Mapped[list] = relationship(
        "Destination", back_populates="trip", cascade="all, delete-orphan",
        passive_deletes=True, order_by="Destination.sort_order"
    )
    expenses: Mapped[list] = relationship(
        "Expense", back_populates="trip", cascade="all, delete-orphan",
        passive_deletes=True
    )
    currency_settings: Mapped[Optional[object]] = relationship(
        "TripCurrencySettings", uselist=False,
        foreign_keys="TripCurrencySettings.trip_id",
        cascade="all, delete-orphan", passive_deletes=True
    )
    budgets: Mapped[list] = relationship(
        "TripBudget", back_populates="trip", cascade="all, delete-orphan",
        passive_deletes=True
    )
    reservations: Mapped[list] = relationship(
        "Reservation", back_populates="trip", cascade="all, delete-orphan",
        passive_deletes=True
    )
    committed_expenses: Mapped[list] = relationship(
        "CommittedExpense", back_populates="trip", cascade="all, delete-orphan",
        passive_deletes=True
    )
    food_suggestions: Mapped[list] = relationship(
        "FoodSuggestion", back_populates="trip", cascade="all, delete-orphan",
        passive_deletes=True
    )
    travel_documents: Mapped[list] = relationship(
        "TravelDocument", back_populates="trip", cascade="all, delete-orphan",
        passive_deletes=True
    )
    notes: Mapped[list] = relationship(
        "TravelNote", back_populates="trip", cascade="all, delete-orphan",
        passive_deletes=True
    )
