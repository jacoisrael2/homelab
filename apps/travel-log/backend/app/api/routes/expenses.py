import uuid
from typing import Optional
from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy import select
from sqlalchemy.orm import selectinload
from sqlalchemy.ext.asyncio import AsyncSession

from app.database.session import get_db
from app.models.expense import Expense, ExpenseCategory
from app.models.trip import Trip
from app.schemas.expense import ExpenseCreate, ExpenseUpdate, ExpenseRead, ExpenseCategoryRead
from app.services.currency_service import convert_amount

router = APIRouter(tags=["expenses"])


@router.get("/expense-categories", response_model=list[ExpenseCategoryRead])
async def list_categories(db: AsyncSession = Depends(get_db)):
    result = await db.execute(
        select(ExpenseCategory).order_by(ExpenseCategory.sort_order, ExpenseCategory.id)
    )
    return list(result.scalars().all())


@router.get("/trips/{trip_id}/expenses", response_model=list[ExpenseRead])
async def list_expenses(
    trip_id: str,
    destination_id: Optional[str] = Query(None),
    db: AsyncSession = Depends(get_db),
):
    query = (
        select(Expense)
        .where(Expense.trip_id == trip_id)
        .options(selectinload(Expense.category))
        .order_by(Expense.expense_date.desc(), Expense.created_at.desc())
    )
    if destination_id:
        query = query.where(Expense.destination_id == destination_id)

    result = await db.execute(query)
    return list(result.scalars().all())


@router.post("/trips/{trip_id}/expenses", response_model=ExpenseRead, status_code=201)
async def create_expense(
    trip_id: str, body: ExpenseCreate, db: AsyncSession = Depends(get_db)
):
    # Fetch the trip to get base currency
    trip_result = await db.execute(select(Trip).where(Trip.id == trip_id))
    trip = trip_result.scalar_one_or_none()
    if not trip:
        raise HTTPException(status_code=404, detail="Trip not found")

    # Convert to base currency at time of logging
    # This rate is stored permanently — even if rates change later, this expense
    # will always reflect what it actually cost at the time.
    amount_in_base, rate_used = await convert_amount(
        db,
        body.amount,
        body.currency_code.upper(),
        trip.base_currency_code,
        trip_id,
    )

    expense = Expense(
        id=str(uuid.uuid4()),
        trip_id=trip_id,
        destination_id=body.destination_id,
        category_id=body.category_id,
        amount=body.amount,
        currency_code=body.currency_code.upper(),
        amount_in_base=amount_in_base,
        exchange_rate_used=rate_used,
        description=body.description,
        expense_date=body.expense_date,
        receipt_url=body.receipt_url,
        payment_method=body.payment_method,
    )
    db.add(expense)
    await db.flush()

    # Reload with category relationship
    result = await db.execute(
        select(Expense)
        .where(Expense.id == expense.id)
        .options(selectinload(Expense.category))
    )
    return result.scalar_one()


@router.get("/expenses/{expense_id}", response_model=ExpenseRead)
async def get_expense(expense_id: str, db: AsyncSession = Depends(get_db)):
    result = await db.execute(
        select(Expense)
        .where(Expense.id == expense_id)
        .options(selectinload(Expense.category))
    )
    expense = result.scalar_one_or_none()
    if not expense:
        raise HTTPException(status_code=404, detail="Expense not found")
    return expense


@router.put("/expenses/{expense_id}", response_model=ExpenseRead)
async def update_expense(
    expense_id: str, body: ExpenseUpdate, db: AsyncSession = Depends(get_db)
):
    result = await db.execute(
        select(Expense)
        .where(Expense.id == expense_id)
        .options(selectinload(Expense.category))
    )
    expense = result.scalar_one_or_none()
    if not expense:
        raise HTTPException(status_code=404, detail="Expense not found")

    updates = body.model_dump(exclude_unset=True)

    # If amount or currency changed, recalculate base amount
    if "amount" in updates or "currency_code" in updates:
        trip_result = await db.execute(select(Trip).where(Trip.id == expense.trip_id))
        trip = trip_result.scalar_one()
        new_amount = updates.get("amount", expense.amount)
        new_currency = updates.get("currency_code", expense.currency_code).upper()
        amount_in_base, rate_used = await convert_amount(
            db, new_amount, new_currency, trip.base_currency_code, expense.trip_id
        )
        updates["amount_in_base"] = amount_in_base
        updates["exchange_rate_used"] = rate_used

    for field, value in updates.items():
        setattr(expense, field, value)

    await db.flush()
    result = await db.execute(
        select(Expense)
        .where(Expense.id == expense.id)
        .options(selectinload(Expense.category))
    )
    return result.scalar_one()


@router.delete("/expenses/{expense_id}", status_code=204)
async def delete_expense(expense_id: str, db: AsyncSession = Depends(get_db)):
    result = await db.execute(select(Expense).where(Expense.id == expense_id))
    expense = result.scalar_one_or_none()
    if not expense:
        raise HTTPException(status_code=404, detail="Expense not found")
    await db.delete(expense)
