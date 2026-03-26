"""Debt / recurring obligation model"""
import uuid
from datetime import date, datetime
from decimal import Decimal
from enum import Enum

from sqlalchemy import Boolean, Date, DateTime, ForeignKey, Integer, Numeric, String, Text, func
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db.session import Base


class DebtVariability(str, Enum):
    FIXED = "fixed"
    VARIABLE = "variable"


class DebtType(str, Enum):
    CREDIT_CARD = "credit_card"
    FINANCING = "financing"
    PERSONAL_LOAN = "personal_loan"
    TAX = "tax"
    SUBSCRIPTION = "subscription"
    OTHER = "other"
    ENERGY = "energy"
    WATER = "water"
    MOBILE = "mobile"
    INTERNET = "internet"
    HEALTH_PLAN = "health_plan"
    CNPJ_TAX = "cnpj_tax"
    VEHICLE_TAX = "vehicle_tax"
    PROPERTY_TAX = "property_tax"
    CONDO = "condo"


class Debt(Base):
    __tablename__ = "debts"

    id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    user_id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), ForeignKey("users.id", ondelete="CASCADE"), nullable=False)
    name: Mapped[str] = mapped_column(String(200), nullable=False)
    type: Mapped[DebtType] = mapped_column(String(50), nullable=False)
    variability: Mapped[str] = mapped_column(String(20), default="fixed", nullable=False)
    total_amount: Mapped[Decimal] = mapped_column(Numeric(15, 2), default=0)
    monthly_amount: Mapped[Decimal] = mapped_column(Numeric(15, 2), nullable=False)
    remaining_installments: Mapped[int | None] = mapped_column(Integer, nullable=True)
    due_day: Mapped[int] = mapped_column(Integer, nullable=False)
    start_date: Mapped[date] = mapped_column(Date, nullable=False)
    end_date: Mapped[date | None] = mapped_column(Date, nullable=True)
    is_active: Mapped[bool] = mapped_column(Boolean, default=True, nullable=False)
    notes: Mapped[str | None] = mapped_column(Text, nullable=True)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now())
    updated_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now(), onupdate=func.now())

    user = relationship("User", back_populates="debts")
