"""
Investment Model - BR + International
"""
import uuid
from datetime import datetime, timezone
from decimal import Decimal
from enum import Enum

from sqlalchemy import DateTime, ForeignKey, Numeric, String
from sqlalchemy import Enum as SAEnum
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db.session import Base


class InvestmentType(str, Enum):
    # BR
    TESOURO_DIRETO = "tesouro_direto"
    CDB = "cdb"
    LCI_LCA = "lci_lca"
    FUNDO = "fundo"
    ACAO_BR = "acao_br"
    FII = "fii"
    # International
    STOCK = "stock"
    ETF = "etf"
    CRYPTO = "crypto"
    OTHER = "other"


class InvestmentCurrency(str, Enum):
    BRL = "BRL"
    USD = "USD"
    EUR = "EUR"
    BTC = "BTC"
    OTHER = "OTHER"


class Investment(Base):
    __tablename__ = "investments"

    id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), primary_key=True, default=uuid.uuid4
    )
    user_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), ForeignKey("users.id", ondelete="CASCADE"), nullable=False
    )

    name: Mapped[str] = mapped_column(String(200), nullable=False)
    ticker: Mapped[str | None] = mapped_column(String(20), nullable=True)
    type: Mapped[InvestmentType] = mapped_column(SAEnum(InvestmentType), nullable=False)
    currency: Mapped[InvestmentCurrency] = mapped_column(
        SAEnum(InvestmentCurrency), default=InvestmentCurrency.BRL
    )

    # Position
    quantity: Mapped[Decimal] = mapped_column(Numeric(20, 8), default=0)
    average_price: Mapped[Decimal] = mapped_column(Numeric(15, 6), default=0)
    current_price: Mapped[Decimal] = mapped_column(Numeric(15, 6), default=0)
    total_invested: Mapped[Decimal] = mapped_column(Numeric(15, 2), default=0)
    current_value: Mapped[Decimal] = mapped_column(Numeric(15, 2), default=0)

    # Broker/institution
    broker: Mapped[str | None] = mapped_column(String(100), nullable=True)

    last_updated: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), default=lambda: datetime.now(timezone.utc)
    )
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), default=lambda: datetime.now(timezone.utc)
    )

    # Relationships
    user: Mapped["User"] = relationship(back_populates="investments")  # noqa
