from datetime import datetime
from typing import Optional
from sqlalchemy import String, Boolean, Numeric, ForeignKey, UniqueConstraint
from sqlalchemy.orm import Mapped, mapped_column, relationship
from sqlalchemy.dialects.postgresql import TIMESTAMP, UUID
from app.database.session import Base


class Currency(Base):
    __tablename__ = "currencies"

    code: Mapped[str] = mapped_column(String(10), primary_key=True)
    name: Mapped[str] = mapped_column(String(100), nullable=False)
    symbol: Mapped[str] = mapped_column(String(10), nullable=False)
    # type: 'fiat' or 'stablecoin'
    type: Mapped[str] = mapped_column(String(20), nullable=False)
    is_active: Mapped[bool] = mapped_column(Boolean, default=True, nullable=False)
    # peg_to: for stablecoins, the fiat currency they mirror (e.g. USDC -> USD)
    peg_to: Mapped[Optional[str]] = mapped_column(
        String(10), ForeignKey("currencies.code"), nullable=True
    )


class ExchangeRate(Base):
    """
    Cached exchange rates. We store one row per (base, target) pair.
    The row is upserted each time we refresh from the external API.
    fetched_at tells the service whether the cache is still fresh.
    """
    __tablename__ = "exchange_rates"
    __table_args__ = (
        UniqueConstraint("base_currency", "target_currency", name="uq_rate_pair"),
    )

    id: Mapped[int] = mapped_column(primary_key=True, autoincrement=True)
    base_currency: Mapped[str] = mapped_column(
        String(10), ForeignKey("currencies.code"), nullable=False
    )
    target_currency: Mapped[str] = mapped_column(
        String(10), ForeignKey("currencies.code"), nullable=False
    )
    rate: Mapped[float] = mapped_column(Numeric(20, 10), nullable=False)
    source: Mapped[Optional[str]] = mapped_column(String(50), nullable=True)
    fetched_at: Mapped[datetime] = mapped_column(
        TIMESTAMP(timezone=True), default=datetime.utcnow, nullable=False
    )


class TripCurrencySettings(Base):
    """
    Per-trip currency configuration.
    custom_usdc_rate / custom_usdt_rate: override the 1:1 USD peg.
    NULL means "use the default 1:1 peg".
    """
    __tablename__ = "trip_currency_settings"

    trip_id: Mapped[str] = mapped_column(
        UUID(as_uuid=False), ForeignKey("trips.id", ondelete="CASCADE"), primary_key=True
    )
    base_currency_code: Mapped[str] = mapped_column(
        String(10), ForeignKey("currencies.code"), nullable=False
    )
    auto_convert: Mapped[bool] = mapped_column(Boolean, default=True, nullable=False)
    custom_usdc_rate: Mapped[Optional[float]] = mapped_column(
        Numeric(20, 10), nullable=True
    )
    custom_usdt_rate: Mapped[Optional[float]] = mapped_column(
        Numeric(20, 10), nullable=True
    )
