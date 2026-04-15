from datetime import datetime, date
from typing import Optional
from sqlalchemy import String, Text, Date, Integer, Numeric, Boolean, ForeignKey
from sqlalchemy.orm import Mapped, mapped_column, relationship
from sqlalchemy.dialects.postgresql import TIMESTAMP, UUID
from app.database.session import Base


class ExpenseCategory(Base):
    __tablename__ = "expense_categories"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    name: Mapped[str] = mapped_column(String(100), nullable=False)
    icon: Mapped[Optional[str]] = mapped_column(String(50), nullable=True)   # emoji
    color: Mapped[Optional[str]] = mapped_column(String(20), nullable=True)  # hex
    is_default: Mapped[bool] = mapped_column(Boolean, default=True, nullable=False)
    group_name: Mapped[Optional[str]] = mapped_column(String(50), nullable=True)
    sort_order: Mapped[int] = mapped_column(Integer, default=0, nullable=False)

    expenses: Mapped[list] = relationship("Expense", back_populates="category")


class Expense(Base):
    __tablename__ = "expenses"

    id: Mapped[str] = mapped_column(
        UUID(as_uuid=False), primary_key=True, server_default="gen_random_uuid()"
    )
    trip_id: Mapped[str] = mapped_column(
        UUID(as_uuid=False), ForeignKey("trips.id", ondelete="CASCADE"), nullable=False
    )
    # Optional: some expenses aren't tied to a specific city (e.g. travel insurance)
    destination_id: Mapped[Optional[str]] = mapped_column(
        UUID(as_uuid=False), ForeignKey("destinations.id", ondelete="SET NULL"), nullable=True
    )
    category_id: Mapped[int] = mapped_column(
        Integer, ForeignKey("expense_categories.id"), nullable=False
    )
    # amount: what the user actually paid, in the currency they selected
    amount: Mapped[float] = mapped_column(Numeric(15, 2), nullable=False)
    currency_code: Mapped[str] = mapped_column(
        String(10), ForeignKey("currencies.code"), nullable=False
    )
    # amount_in_base: converted at time of logging — stored permanently for historical accuracy
    # If the user later changes exchange rates, past expenses are unaffected
    amount_in_base: Mapped[float] = mapped_column(Numeric(15, 2), nullable=False)
    # exchange_rate_used: the exact rate applied — auditable record
    exchange_rate_used: Mapped[Optional[float]] = mapped_column(
        Numeric(20, 10), nullable=True
    )
    description: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    expense_date: Mapped[date] = mapped_column(Date, nullable=False)
    payment_method: Mapped[Optional[str]] = mapped_column(String(50), nullable=True)
    receipt_url: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    created_at: Mapped[datetime] = mapped_column(
        TIMESTAMP(timezone=True), default=datetime.utcnow, nullable=False
    )
    updated_at: Mapped[datetime] = mapped_column(
        TIMESTAMP(timezone=True), default=datetime.utcnow, onupdate=datetime.utcnow, nullable=False
    )

    # Relationships
    trip: Mapped[object] = relationship("Trip", back_populates="expenses")
    destination: Mapped[Optional[object]] = relationship(
        "Destination", back_populates="expenses"
    )
    category: Mapped[object] = relationship("ExpenseCategory", back_populates="expenses")
