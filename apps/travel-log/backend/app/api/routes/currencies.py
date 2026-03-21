from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.database.session import get_db
from app.models.currency import Currency
from app.schemas.currency import CurrencyRead
from app.services.currency_service import get_active_currencies

router = APIRouter(prefix="/currencies", tags=["currencies"])


@router.get("", response_model=list[CurrencyRead])
async def list_currencies(db: AsyncSession = Depends(get_db)):
    """List all active supported currencies (fiat + stablecoins)."""
    return await get_active_currencies(db)


@router.get("/{code}", response_model=CurrencyRead)
async def get_currency(code: str, db: AsyncSession = Depends(get_db)):
    result = await db.execute(select(Currency).where(Currency.code == code.upper()))
    currency = result.scalar_one_or_none()
    if not currency:
        raise HTTPException(status_code=404, detail=f"Currency {code} not found")
    return currency
