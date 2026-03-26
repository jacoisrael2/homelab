from datetime import datetime
from typing import Optional
from sqlalchemy import String, Text, Integer, ForeignKey
from sqlalchemy.orm import Mapped, mapped_column, relationship
from sqlalchemy.dialects.postgresql import TIMESTAMP, UUID
from app.database.session import Base


class FoodSuggestion(Base):
    __tablename__ = "food_suggestions"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    trip_id: Mapped[str] = mapped_column(
        UUID(as_uuid=False), ForeignKey("trips.id", ondelete="CASCADE"), nullable=False
    )
    destination_id: Mapped[str] = mapped_column(
        UUID(as_uuid=False), ForeignKey("destinations.id", ondelete="CASCADE"), nullable=False
    )
    city: Mapped[str] = mapped_column(String(200), nullable=False)
    suggestions_json: Mapped[str] = mapped_column(Text, nullable=False)
    created_at: Mapped[datetime] = mapped_column(
        TIMESTAMP(timezone=True), default=datetime.utcnow, nullable=False
    )

    trip: Mapped[object] = relationship("Trip", back_populates="food_suggestions")
