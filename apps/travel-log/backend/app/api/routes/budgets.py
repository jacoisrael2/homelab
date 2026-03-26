from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.database.session import get_db
from app.models.budget import TripBudget
from app.schemas.budget import TripBudgetCreate, TripBudgetUpdate, TripBudgetRead

router = APIRouter(tags=["budgets"])


@router.get("/trips/{trip_id}/budgets", response_model=list[TripBudgetRead])
async def list_budgets(trip_id: str, db: AsyncSession = Depends(get_db)):
    result = await db.execute(
        select(TripBudget)
        .where(TripBudget.trip_id == trip_id)
        .order_by(TripBudget.currency_code)
    )
    return list(result.scalars().all())


@router.post("/trips/{trip_id}/budgets", response_model=TripBudgetRead, status_code=201)
async def create_budget(
    trip_id: str, body: TripBudgetCreate, db: AsyncSession = Depends(get_db)
):
    code = body.currency_code.upper()
    existing = await db.execute(
        select(TripBudget).where(
            TripBudget.trip_id == trip_id, TripBudget.currency_code == code
        )
    )
    if existing.scalar_one_or_none():
        raise HTTPException(
            status_code=409,
            detail=f"Budget allocation for {code} already exists on this trip",
        )

    budget = TripBudget(trip_id=trip_id, currency_code=code, amount=body.amount, notes=body.notes)
    db.add(budget)
    await db.flush()
    await db.refresh(budget)
    return budget


@router.put("/trips/{trip_id}/budgets/{currency_code}", response_model=TripBudgetRead)
async def update_budget(
    trip_id: str,
    currency_code: str,
    body: TripBudgetUpdate,
    db: AsyncSession = Depends(get_db),
):
    result = await db.execute(
        select(TripBudget).where(
            TripBudget.trip_id == trip_id,
            TripBudget.currency_code == currency_code.upper(),
        )
    )
    budget = result.scalar_one_or_none()
    if not budget:
        raise HTTPException(status_code=404, detail="Budget allocation not found")

    budget.amount = body.amount
    if body.notes is not None:
        budget.notes = body.notes
    await db.flush()
    await db.refresh(budget)
    return budget


@router.delete("/trips/{trip_id}/budgets/{currency_code}", status_code=204)
async def delete_budget(
    trip_id: str, currency_code: str, db: AsyncSession = Depends(get_db)
):
    result = await db.execute(
        select(TripBudget).where(
            TripBudget.trip_id == trip_id,
            TripBudget.currency_code == currency_code.upper(),
        )
    )
    budget = result.scalar_one_or_none()
    if not budget:
        raise HTTPException(status_code=404, detail="Budget allocation not found")
    await db.delete(budget)
