from datetime import datetime
from typing import Optional
from sqlalchemy import String, Numeric, Text, ForeignKey
from sqlalchemy.orm import Mapped, mapped_column, relationship
from sqlalchemy.dialects.postgresql import TIMESTAMP, UUID
from app.database.session import Base


class TripBudget(Base):
    """
    Per-currency budget allocation for a trip.
    One row per (trip, currency) pair — the user decides how much
    they want to spend in each currency they'll be using.
    """
    __tablename__ = "trip_budgets"

    trip_id: Mapped[str] = mapped_column(
        UUID(as_uuid=False), ForeignKey("trips.id", ondelete="CASCADE"), primary_key=True
    )
    currency_code: Mapped[str] = mapped_column(
        String(10), ForeignKey("currencies.code"), primary_key=True
    )
    amount: Mapped[float] = mapped_column(Numeric(15, 2), nullable=False)
    notes: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    created_at: Mapped[datetime] = mapped_column(
        TIMESTAMP(timezone=True), default=datetime.utcnow, nullable=False
    )

    trip: Mapped[object] = relationship("Trip", back_populates="budgets")
    currency: Mapped[object] = relationship("Currency")
