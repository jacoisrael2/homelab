from datetime import datetime, date, time
from typing import Optional
from sqlalchemy import String, Text, Numeric, Date, Time, Boolean, ForeignKey
from sqlalchemy.orm import Mapped, mapped_column, relationship
from sqlalchemy.dialects.postgresql import TIMESTAMP, UUID
from app.database.session import Base


class Reservation(Base):
    """
    Bookings, tickets, and reservations attached to a trip.
    type:   flight | hotel | transport | ticket | other
    status: BOOKED | PENDING | REQUIRED | CANCELLED
    """
    __tablename__ = "reservations"

    id: Mapped[str] = mapped_column(
        UUID(as_uuid=False), primary_key=True, server_default="gen_random_uuid()"
    )
    trip_id: Mapped[str] = mapped_column(
        UUID(as_uuid=False), ForeignKey("trips.id", ondelete="CASCADE"), nullable=False
    )
    destination_id: Mapped[Optional[str]] = mapped_column(
        UUID(as_uuid=False), ForeignKey("destinations.id", ondelete="SET NULL"), nullable=True
    )
    type: Mapped[str] = mapped_column(String(20), nullable=False)
    name: Mapped[str] = mapped_column(String(255), nullable=False)
    location: Mapped[Optional[str]] = mapped_column(String(255), nullable=True)
    address: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    date: Mapped[date] = mapped_column(Date, nullable=False)
    time: Mapped[Optional[time]] = mapped_column(Time, nullable=True)
    confirmation_code: Mapped[Optional[str]] = mapped_column(String(100), nullable=True)
    amount: Mapped[Optional[float]] = mapped_column(Numeric(15, 2), nullable=True)
    currency_code: Mapped[Optional[str]] = mapped_column(
        String(10), ForeignKey("currencies.code"), nullable=True
    )
    card_charge_date: Mapped[Optional[date]] = mapped_column(Date, nullable=True)
    payment_method: Mapped[Optional[str]] = mapped_column(String(50), nullable=True)
    is_scheduled_charge: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)
    already_charged: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)
    notes: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    url: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    status: Mapped[str] = mapped_column(String(20), default="PENDING", nullable=False)
    created_at: Mapped[datetime] = mapped_column(
        TIMESTAMP(timezone=True), default=datetime.utcnow, nullable=False
    )

    trip: Mapped[object] = relationship("Trip", back_populates="reservations")
