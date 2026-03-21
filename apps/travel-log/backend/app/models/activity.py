from datetime import datetime, date, time
from typing import Optional
from sqlalchemy import String, Text, Date, Time, Numeric, ForeignKey
from sqlalchemy.orm import Mapped, mapped_column, relationship
from sqlalchemy.dialects.postgresql import TIMESTAMP, UUID
from app.database.session import Base


class Activity(Base):
    __tablename__ = "activities"

    id: Mapped[str] = mapped_column(
        UUID(as_uuid=False), primary_key=True, server_default="gen_random_uuid()"
    )
    destination_id: Mapped[str] = mapped_column(
        UUID(as_uuid=False), ForeignKey("destinations.id", ondelete="CASCADE"), nullable=False
    )
    name: Mapped[str] = mapped_column(String(255), nullable=False)
    activity_date: Mapped[Optional[date]] = mapped_column(Date, nullable=True)
    activity_time: Mapped[Optional[time]] = mapped_column(Time, nullable=True)
    description: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    estimated_cost: Mapped[Optional[float]] = mapped_column(Numeric(15, 2), nullable=True)
    currency_code: Mapped[Optional[str]] = mapped_column(
        String(10), ForeignKey("currencies.code"), nullable=True
    )
    created_at: Mapped[datetime] = mapped_column(
        TIMESTAMP(timezone=True), default=datetime.utcnow, nullable=False
    )

    destination: Mapped[object] = relationship("Destination", back_populates="activities")
