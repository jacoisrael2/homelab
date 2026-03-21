from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.database.session import get_db
from app.models.currency import ExchangeRate
from app.schemas.currency import ExchangeRateRead, ConvertRequest, ConvertResponse
from app.services import exchange_rate_service
from app.services.currency_service import convert_amount

router = APIRouter(prefix="/exchange-rates", tags=["exchange-rates"])


@router.get("", response_model=list[ExchangeRateRead])
async def list_rates(db: AsyncSession = Depends(get_db)):
    """Return all cached exchange rates."""
    result = await db.execute(
        select(ExchangeRate).order_by(ExchangeRate.base_currency, ExchangeRate.target_currency)
    )
    return list(result.scalars().all())


@router.post("/convert", response_model=ConvertResponse)
async def convert(body: ConvertRequest, db: AsyncSession = Depends(get_db)):
    """
    Convert an amount between two currencies.
    If trip_id is provided, uses trip-specific custom stablecoin rates.
    """
    converted, rate = await convert_amount(
        db,
        body.amount,
        body.from_currency.upper(),
        body.to_currency.upper(),
        body.trip_id,
    )
    is_peg = body.from_currency.upper() in exchange_rate_service.STABLECOIN_USD_PEGS
    return ConvertResponse(
        amount=body.amount,
        from_currency=body.from_currency.upper(),
        to_currency=body.to_currency.upper(),
        converted_amount=converted,
        rate_used=rate,
        is_stablecoin_peg=is_peg,
    )


@router.post("/refresh")
async def refresh_rates(db: AsyncSession = Depends(get_db)):
    """
    Force-refresh exchange rates from the external API.
    Normally this happens automatically when rates are stale.
    Use this endpoint to manually trigger an update.
    """
    results = await exchange_rate_service.refresh_all_rates(db)
    return {"refreshed": True, "currencies_updated": results}
