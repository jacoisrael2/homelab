import uuid
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.database.session import get_db
from app.models.committed_expense import CommittedExpense
from app.schemas.committed_expense import (
    CommittedExpenseCreate,
    CommittedExpenseUpdate,
    CommittedExpenseRead,
)

router = APIRouter(tags=["committed_expenses"])


@router.get("/trips/{trip_id}/committed-expenses", response_model=list[CommittedExpenseRead])
async def list_committed_expenses(trip_id: str, db: AsyncSession = Depends(get_db)):
    result = await db.execute(
        select(CommittedExpense)
        .where(CommittedExpense.trip_id == trip_id)
        .order_by(CommittedExpense.due_date, CommittedExpense.name)
    )
    return list(result.scalars().all())


@router.post("/trips/{trip_id}/committed-expenses", response_model=CommittedExpenseRead, status_code=201)
async def create_committed_expense(
    trip_id: str, body: CommittedExpenseCreate, db: AsyncSession = Depends(get_db)
):
    data = body.model_dump()
    # If amount_in_base not provided and currency is EUR, use amount directly
    if data.get("amount_in_base") is None:
        data["amount_in_base"] = data["amount"]
    expense = CommittedExpense(
        id=str(uuid.uuid4()),
        trip_id=trip_id,
        **data,
    )
    db.add(expense)
    await db.flush()
    await db.refresh(expense)
    return expense


@router.put("/committed-expenses/{expense_id}", response_model=CommittedExpenseRead)
async def update_committed_expense(
    expense_id: str, body: CommittedExpenseUpdate, db: AsyncSession = Depends(get_db)
):
    result = await db.execute(
        select(CommittedExpense).where(CommittedExpense.id == expense_id)
    )
    expense = result.scalar_one_or_none()
    if not expense:
        raise HTTPException(status_code=404, detail="Committed expense not found")

    for field, value in body.model_dump(exclude_unset=True).items():
        setattr(expense, field, value)

    await db.flush()
    await db.refresh(expense)
    return expense


@router.delete("/committed-expenses/{expense_id}", status_code=204)
async def delete_committed_expense(expense_id: str, db: AsyncSession = Depends(get_db)):
    result = await db.execute(
        select(CommittedExpense).where(CommittedExpense.id == expense_id)
    )
    expense = result.scalar_one_or_none()
    if not expense:
        raise HTTPException(status_code=404, detail="Committed expense not found")
    await db.delete(expense)


@router.post("/committed-expenses/{expense_id}/mark-charged", response_model=CommittedExpenseRead)
async def mark_charged(expense_id: str, db: AsyncSession = Depends(get_db)):
    result = await db.execute(
        select(CommittedExpense).where(CommittedExpense.id == expense_id)
    )
    expense = result.scalar_one_or_none()
    if not expense:
        raise HTTPException(status_code=404, detail="Committed expense not found")
    expense.status = "charged"
    await db.flush()
    await db.refresh(expense)
    return expense
