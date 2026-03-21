"""
Exchange Rate Service
=====================
Handles fetching and caching of exchange rates.

Key design decisions:
- Rates are ALWAYS cached in PostgreSQL. We never call the external API on
  every request — that would exhaust free-tier limits instantly.
- Cache TTL is configurable via EXCHANGE_RATE_CACHE_HOURS (default: 24h).
- Stablecoins (USDC, USDT) are pegged 1:1 to USD. No API call needed for them.
- If an API key is configured (EXCHANGE_RATE_API_KEY), we use the premium
  ExchangeRate-API endpoint. Otherwise we fall back to open.er-api.com which
  is completely free and requires no key (but has lower rate limits).
"""

from datetime import datetime, timezone, timedelta
from typing import Optional

import httpx
from sqlalchemy import select, delete
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.dialects.postgresql import insert as pg_insert

from app.config import settings
from app.models.currency import ExchangeRate, Currency


# Stablecoins that are pegged 1:1 to USD. No external fetch needed.
STABLECOIN_USD_PEGS = {"USDC", "USDT"}


async def get_cached_rate(
    db: AsyncSession, base: str, target: str
) -> Optional[ExchangeRate]:
    """Return a cached rate if it exists and is still fresh."""
    result = await db.execute(
        select(ExchangeRate).where(
            ExchangeRate.base_currency == base,
            ExchangeRate.target_currency == target,
        )
    )
    rate_row = result.scalar_one_or_none()
    if rate_row is None:
        return None

    cutoff = datetime.now(timezone.utc) - timedelta(
        hours=settings.exchange_rate_cache_hours
    )
    if rate_row.fetched_at < cutoff:
        return None  # stale — caller should refresh

    return rate_row


async def fetch_and_cache_rates(db: AsyncSession, base: str) -> dict[str, float]:
    """
    Fetch all rates for a given base currency from the external API and
    upsert them into the exchange_rates table.

    Returns a dict of {target_currency: rate}.
    """
    # Resolve stablecoins to their peg before fetching
    effective_base = "USD" if base in STABLECOIN_USD_PEGS else base

    if settings.exchange_rate_api_key:
        url = f"https://v6.exchangerate-api.com/v6/{settings.exchange_rate_api_key}/latest/{effective_base}"
        source = "exchangerate-api.com"
    else:
        url = f"https://open.er-api.com/v6/latest/{effective_base}"
        source = "open.er-api.com"

    async with httpx.AsyncClient(timeout=10.0) as client:
        resp = await client.get(url)
        resp.raise_for_status()
        data = resp.json()

    rates: dict[str, float] = data.get("rates", {})

    # Add stablecoin entries: USDC and USDT have the same rates as USD
    if effective_base == "USD":
        rates["USDC"] = 1.0
        rates["USDT"] = 1.0

    now = datetime.now(timezone.utc)

    # Fetch all active currency codes so we only store rows for known currencies
    currency_result = await db.execute(
        select(Currency.code).where(Currency.is_active == True)
    )
    valid_codes = {row[0] for row in currency_result.fetchall()}

    for target, rate in rates.items():
        if target not in valid_codes:
            continue
        # PostgreSQL upsert: insert or update on conflict
        stmt = pg_insert(ExchangeRate).values(
            base_currency=base,
            target_currency=target,
            rate=rate,
            source=source,
            fetched_at=now,
        ).on_conflict_do_update(
            index_elements=["base_currency", "target_currency"],
            set_={"rate": rate, "source": source, "fetched_at": now},
        )
        await db.execute(stmt)

    await db.commit()
    return rates


async def get_rate(
    db: AsyncSession,
    base: str,
    target: str,
    custom_rate: Optional[float] = None,
) -> float:
    """
    Get the conversion rate from base to target.

    Priority order:
    1. custom_rate (user-defined override, e.g. for stablecoins)
    2. 1:1 for same currency
    3. 1:1 for USDC/USDT → USD (or USD → USDC/USDT)
    4. Cached DB rate (if fresh)
    5. Fetch from external API → cache → return
    """
    if custom_rate is not None:
        return custom_rate

    if base == target:
        return 1.0

    # Stablecoin peg logic: USDC/USDT ↔ USD = 1:1
    if base in STABLECOIN_USD_PEGS and target == "USD":
        return 1.0
    if base == "USD" and target in STABLECOIN_USD_PEGS:
        return 1.0
    if base in STABLECOIN_USD_PEGS and target in STABLECOIN_USD_PEGS:
        return 1.0

    # Resolve stablecoin to USD for lookups
    effective_base = "USD" if base in STABLECOIN_USD_PEGS else base
    effective_target = "USD" if target in STABLECOIN_USD_PEGS else target

    # Try cache
    cached = await get_cached_rate(db, effective_base, effective_target)
    if cached:
        return float(cached.rate)

    # Cache miss or stale: fetch from API, fall back to hardcoded approximations
    FALLBACK_TO_EUR = {
        "USD": 0.92, "BRL": 0.17, "GBP": 1.17, "JPY": 0.0063,
        "CHF": 1.07, "CAD": 0.68, "AUD": 0.59, "MXN": 0.047,
    }
    try:
        rates = await fetch_and_cache_rates(db, effective_base)
        rate = rates.get(effective_target)
        if rate is not None:
            return float(rate)
    except Exception:
        pass  # fall through to fallback

    # Fallback: base→EUR or EUR→base
    if effective_target == "EUR" and effective_base in FALLBACK_TO_EUR:
        return FALLBACK_TO_EUR[effective_base]
    if effective_base == "EUR" and effective_target in FALLBACK_TO_EUR:
        return round(1.0 / FALLBACK_TO_EUR[effective_target], 6)
    return 1.0


async def refresh_all_rates(db: AsyncSession) -> dict:
    """Force-refresh rates for all base currencies we support."""
    bases = ["BRL", "EUR", "USD"]
    results = {}
    for base in bases:
        rates = await fetch_and_cache_rates(db, base)
        results[base] = len(rates)
    return results
