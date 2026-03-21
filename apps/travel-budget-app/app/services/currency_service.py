from __future__ import annotations

from datetime import date
from decimal import Decimal, ROUND_HALF_UP

import requests
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.config import get_settings
from app.models.entities import CurrencyRate
from app.models.enums import CurrencyCode

settings = get_settings()


class CurrencyService:
    def __init__(self, db: Session):
        self.db = db

    def get_rate(self, base: CurrencyCode, target: CurrencyCode, rate_date: date | None = None) -> Decimal:
        rate_date = rate_date or date.today()
        if base == target:
            return Decimal("1.000000")

        stmt = select(CurrencyRate).where(
            CurrencyRate.rate_date == rate_date,
            CurrencyRate.base_currency == base,
            CurrencyRate.target_currency == target,
        )
        cached = self.db.execute(stmt).scalar_one_or_none()
        if cached:
            return Decimal(cached.rate)

        params = {"base": base.value, "symbols": target.value, "access_key": settings.exchange_rate_api_key}
        try:
            response = requests.get(settings.exchange_rate_api_url, params=params, timeout=10)
            response.raise_for_status()
            payload = response.json()
            fetched_rate = Decimal(str(payload.get("rates", {}).get(target.value, "1")))
        except Exception:
            fallback = {
                (CurrencyCode.USD, CurrencyCode.EUR): Decimal("0.92"),
                (CurrencyCode.BRL, CurrencyCode.EUR): Decimal("0.16"),
                (CurrencyCode.EUR, CurrencyCode.USD): Decimal("1.09"),
                (CurrencyCode.EUR, CurrencyCode.BRL): Decimal("6.10"),
                (CurrencyCode.USD, CurrencyCode.BRL): Decimal("5.60"),
                (CurrencyCode.BRL, CurrencyCode.USD): Decimal("0.18"),
            }
            fetched_rate = fallback[(base, target)]

        model = CurrencyRate(
            rate_date=rate_date,
            base_currency=base,
            target_currency=target,
            rate=fetched_rate,
            source="api_or_fallback",
        )
        self.db.add(model)
        self.db.commit()
        return fetched_rate

    def convert(self, amount: Decimal, base: CurrencyCode, target: CurrencyCode) -> Decimal:
        rate = self.get_rate(base, target)
        return (amount * rate).quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)
