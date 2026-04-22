import uuid
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy import select, text
from sqlalchemy.ext.asyncio import AsyncSession

from app.database.session import get_db
from app.models.trip import Trip
from app.models.currency import TripCurrencySettings
from app.models.reservation import Reservation
from app.models.budget import TripBudget
from app.schemas.trip import TripCreate, TripUpdate, TripRead, BudgetSummary, DailyAlert
from app.schemas.reservation import ReservationRead, ScheduledChargesSummary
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

    updated_fields = body.model_dump(exclude_unset=True)
    for field, value in updated_fields.items():
        setattr(trip, field, value)

    if "total_budget" in updated_fields:
        base_code = trip.base_currency_code
        new_budget = trip.total_budget
        budget_result = await db.execute(
            select(TripBudget).where(
                TripBudget.trip_id == trip_id,
                TripBudget.currency_code == base_code,
            )
        )
        budget_alloc = budget_result.scalar_one_or_none()
        if budget_alloc:
            budget_alloc.amount = new_budget
        else:
            db.add(TripBudget(trip_id=trip_id, currency_code=base_code, amount=new_budget))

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


@router.get("/{trip_id}/scheduled-charges", response_model=ScheduledChargesSummary)
async def scheduled_charges(trip_id: str, db: AsyncSession = Depends(get_db)):
    """Wise Card / scheduled charges summary for a trip."""
    trip_result = await db.execute(select(Trip).where(Trip.id == trip_id))
    trip = trip_result.scalar_one_or_none()
    if not trip:
        raise HTTPException(status_code=404, detail="Trip not found")

    # All scheduled charge reservations
    res_result = await db.execute(
        select(Reservation)
        .where(Reservation.trip_id == trip_id, Reservation.is_scheduled_charge == True)
        .order_by(Reservation.card_charge_date.asc().nullslast())
    )
    all_scheduled = list(res_result.scalars().all())

    # Use trip base currency for totals
    base_currency = trip.base_currency_code

    pending_items = [r for r in all_scheduled if not r.already_charged]
    charged_items = [r for r in all_scheduled if r.already_charged]

    def _sum_base(items):
        total = 0.0
        for r in items:
            if r.amount:
                # If same currency as base, use directly; otherwise approximate (no live rate here)
                total += float(r.amount)
        return total

    pending_total = _sum_base(pending_items)
    charged_total = _sum_base(charged_items)

    # Get total budget in base currency for "available after all" calculation
    budget_result = await db.execute(
        select(TripBudget).where(
            TripBudget.trip_id == trip_id,
            TripBudget.currency_code == base_currency,
        )
    )
    budget = budget_result.scalar_one_or_none()

    available_after_all = None
    if budget:
        # rough: budget - pending (committed but not yet charged)
        available_after_all = float(budget.amount) - pending_total

    # Strategy tip based on amounts
    if pending_total == 0:
        tip = "Nenhuma cobrança programada. Seu saldo disponível está intacto."
    elif available_after_all is not None and available_after_all < 0:
        tip = f"Atenção: as cobranças programadas excedem seu orçamento em {abs(available_after_all):.2f} {base_currency}."
    else:
        tip = (
            f"Você tem {pending_total:.2f} {base_currency} comprometido em cobranças futuras. "
            f"Mantenha esse valor reservado no cartão até as datas de débito."
        )

    return ScheduledChargesSummary(
        pending_items=[ReservationRead.model_validate(r) for r in pending_items],
        pending_total=pending_total,
        pending_currency=base_currency,
        already_charged_total=charged_total,
        available_after_all=available_after_all,
        strategy_tip=tip,
    )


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
