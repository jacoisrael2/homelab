"""
Investments Routes
"""
from decimal import Decimal
from uuid import UUID

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.api.routes.auth import get_current_user
from app.db.session import get_db
from app.models.investment import Investment
from app.models.user import User
from app.schemas.schemas import InvestmentCreate, InvestmentResponse, InvestmentUpdate

router = APIRouter()


def _calc_totals(investment: Investment) -> Investment:
    investment.total_invested = investment.quantity * investment.average_price
    investment.current_value = investment.quantity * investment.current_price
    return investment


@router.get("", response_model=list[InvestmentResponse])
async def list_investments(
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    result = await db.execute(
        select(Investment)
        .where(Investment.user_id == current_user.id)
        .order_by(Investment.current_value.desc())
    )
    return [InvestmentResponse.model_validate(i) for i in result.scalars().all()]


@router.post("", response_model=InvestmentResponse, status_code=status.HTTP_201_CREATED)
async def create_investment(
    payload: InvestmentCreate,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    inv = Investment(user_id=current_user.id, **payload.model_dump())
    _calc_totals(inv)
    db.add(inv)
    await db.commit()
    await db.refresh(inv)
    return InvestmentResponse.model_validate(inv)


@router.patch("/{investment_id}", response_model=InvestmentResponse)
async def update_investment(
    investment_id: UUID,
    payload: InvestmentUpdate,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    result = await db.execute(
        select(Investment).where(
            Investment.id == investment_id, Investment.user_id == current_user.id
        )
    )
    inv = result.scalar_one_or_none()
    if not inv:
        raise HTTPException(status_code=404, detail="Investment not found")

    for field, value in payload.model_dump(exclude_unset=True).items():
        setattr(inv, field, value)
    _calc_totals(inv)

    await db.commit()
    await db.refresh(inv)
    return InvestmentResponse.model_validate(inv)


@router.delete("/{investment_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_investment(
    investment_id: UUID,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    result = await db.execute(
        select(Investment).where(
            Investment.id == investment_id, Investment.user_id == current_user.id
        )
    )
    inv = result.scalar_one_or_none()
    if not inv:
        raise HTTPException(status_code=404, detail="Investment not found")
    await db.delete(inv)
    await db.commit()
