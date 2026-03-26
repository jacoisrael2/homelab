import uuid
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy import select, text
from sqlalchemy.ext.asyncio import AsyncSession

from app.database.session import get_db
from app.models.trip import Trip
from app.models.currency import TripCurrencySettings
from app.schemas.trip import TripCreate, TripUpdate, TripRead, BudgetSummary, DailyAlert
from app.services.currency_service import get_budget_summary, get_daily_alert

router = APIRouter(prefix="/trips", tags=["trips"])


@router.get("", response_model=list[TripRead])
async def list_trips(db: AsyncSession = Depends(get_db)):
    result = await db.execute(select(Trip).order_by(Trip.start_date.desc()))
    return list(result.scalars().all())


@router.post("", response_model=TripRead, status_code=201)
async def create_trip(body: TripCreate, db: AsyncSession = Depends(get_db)):
    trip_id = str(uuid.uuid4())
    trip = Trip(
        id=trip_id,
        name=body.name,
        description=body.description,
        start_date=body.start_date,
        end_date=body.end_date,
        total_budget=body.total_budget,
        base_currency_code=body.base_currency_code,
        dietary_restrictions=body.dietary_restrictions,
        cuisine_notes=body.cuisine_notes,
    )
    db.add(trip)

    # Auto-create currency settings so the trip is fully configured from creation
    settings = TripCurrencySettings(
        trip_id=trip_id,
        base_currency_code=body.base_currency_code,
        auto_convert=True,
    )
    db.add(settings)

    await db.flush()
    await db.refresh(trip)
    return trip


@router.get("/{trip_id}", response_model=TripRead)
async def get_trip(trip_id: str, db: AsyncSession = Depends(get_db)):
    result = await db.execute(select(Trip).where(Trip.id == trip_id))
    trip = result.scalar_one_or_none()
    if not trip:
        raise HTTPException(status_code=404, detail="Trip not found")
    return trip


@router.put("/{trip_id}", response_model=TripRead)
async def update_trip(trip_id: str, body: TripUpdate, db: AsyncSession = Depends(get_db)):
    result = await db.execute(select(Trip).where(Trip.id == trip_id))
    trip = result.scalar_one_or_none()
    if not trip:
        raise HTTPException(status_code=404, detail="Trip not found")

    for field, value in body.model_dump(exclude_unset=True).items():
        setattr(trip, field, value)

    await db.flush()
    await db.refresh(trip)
    return trip


@router.delete("/{trip_id}", status_code=204)
async def delete_trip(trip_id: str, db: AsyncSession = Depends(get_db)):
    result = await db.execute(select(Trip).where(Trip.id == trip_id))
    trip = result.scalar_one_or_none()
    if not trip:
        raise HTTPException(status_code=404, detail="Trip not found")
    await db.delete(trip)


@router.get("/{trip_id}/budget-summary", response_model=BudgetSummary)
async def budget_summary(trip_id: str, db: AsyncSession = Depends(get_db)):
    """Full budget breakdown: total, by destination, by category, by currency."""
    try:
        return await get_budget_summary(db, trip_id)
    except ValueError as e:
        raise HTTPException(status_code=404, detail=str(e))


@router.get("/{trip_id}/daily-alert", response_model=DailyAlert)
async def daily_alert(trip_id: str, db: AsyncSession = Depends(get_db)):
    """Daily spending alert: compares today's spend vs safe daily limit."""
    try:
        return await get_daily_alert(db, trip_id)
    except ValueError as e:
        raise HTTPException(status_code=404, detail=str(e))


@router.get("/{trip_id}/daily-summaries")
async def daily_summaries(trip_id: str, db: AsyncSession = Depends(get_db)):
    """
    Aggregate daily spending from the daily_summaries view.
    Returns list of {expense_date, destination_id, total_in_base, total_by_category}.
    """
    result = await db.execute(
        text(
            "SELECT trip_id, destination_id, expense_date, total_in_base, total_by_category "
            "FROM daily_summaries WHERE trip_id = :trip_id ORDER BY expense_date"
        ),
        {"trip_id": trip_id},
    )
    rows = result.mappings().fetchall()
    return [dict(row) for row in rows]
