"""Debt / Recurring obligations routes"""
from datetime import date
from uuid import UUID

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.api.routes.auth import get_current_user
from app.db.session import get_db
from app.models.debt import Debt
from app.models.user import User
from app.schemas.schemas import DebtCreate, DebtUpdate, DebtResponse, DebtSummary

router = APIRouter()


@router.get("/summary", response_model=DebtSummary)
async def get_debt_summary(
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    result = await db.execute(
        select(Debt).where(Debt.user_id == current_user.id, Debt.is_active == True)
    )
    debts = result.scalars().all()
    total_monthly = sum(d.monthly_amount for d in debts)
    total_debt = sum(
        d.monthly_amount * d.remaining_installments if d.remaining_installments else d.total_amount
        for d in debts
    )
    today = date.today()
    upcoming = sorted(
        [d for d in debts],
        key=lambda d: d.due_day if d.due_day >= today.day else d.due_day + 31
    )
    next_due = upcoming[0] if upcoming else None
    return DebtSummary(
        total_monthly_committed=total_monthly,
        total_debt_amount=total_debt,
        active_count=len(debts),
        next_due_name=next_due.name if next_due else None,
        next_due_day=next_due.due_day if next_due else None,
        next_due_amount=next_due.monthly_amount if next_due else None,
    )


@router.get("", response_model=list[DebtResponse])
async def list_debts(
    active_only: bool = True,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    q = select(Debt).where(Debt.user_id == current_user.id)
    if active_only:
        q = q.where(Debt.is_active == True)
    result = await db.execute(q.order_by(Debt.due_day))
    return [DebtResponse.model_validate(d) for d in result.scalars().all()]


@router.post("", response_model=DebtResponse, status_code=status.HTTP_201_CREATED)
async def create_debt(
    payload: DebtCreate,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    debt = Debt(user_id=current_user.id, **payload.model_dump())
    db.add(debt)
    await db.commit()
    await db.refresh(debt)
    return DebtResponse.model_validate(debt)


@router.patch("/{debt_id}", response_model=DebtResponse)
async def update_debt(
    debt_id: UUID,
    payload: DebtUpdate,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    result = await db.execute(select(Debt).where(Debt.id == debt_id, Debt.user_id == current_user.id))
    debt = result.scalar_one_or_none()
    if not debt:
        raise HTTPException(status_code=404, detail="Debt not found")
    for field, value in payload.model_dump(exclude_unset=True).items():
        setattr(debt, field, value)
    await db.commit()
    await db.refresh(debt)
    return DebtResponse.model_validate(debt)


@router.delete("/{debt_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_debt(
    debt_id: UUID,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    result = await db.execute(select(Debt).where(Debt.id == debt_id, Debt.user_id == current_user.id))
    debt = result.scalar_one_or_none()
    if not debt:
        raise HTTPException(status_code=404, detail="Debt not found")
    debt.is_active = False
    await db.commit()
