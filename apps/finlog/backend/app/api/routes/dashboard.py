"""
Dashboard Routes
"""
from datetime import datetime, timezone
from decimal import Decimal

from fastapi import APIRouter, Depends
from sqlalchemy import select, func, and_, case
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

from app.api.routes.auth import get_current_user
from app.db.session import get_db
from app.models.category import Category
from app.models.investment import Investment
from app.models.transaction import Transaction, TransactionType
from app.models.user import User
from app.schemas.schemas import (
    CategoryBreakdown, DashboardSummary, MonthlyTrend
)

router = APIRouter()


@router.get("/summary", response_model=DashboardSummary)
async def get_summary(
    month: int = None,
    year: int = None,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    now = datetime.now(timezone.utc)
    month = month or now.month
    year = year or now.year

    # Transactions for the month
    filters = [
        Transaction.user_id == current_user.id,
        func.extract("month", Transaction.date) == month,
        func.extract("year", Transaction.date) == year,
    ]

    income_q = await db.execute(
        select(func.coalesce(func.sum(Transaction.amount), 0)).where(
            *filters, Transaction.type == TransactionType.INCOME
        )
    )
    expenses_q = await db.execute(
        select(func.coalesce(func.sum(Transaction.amount), 0)).where(
            *filters, Transaction.type == TransactionType.EXPENSE
        )
    )
    investments_q = await db.execute(
        select(func.coalesce(func.sum(Investment.current_value), 0)).where(
            Investment.user_id == current_user.id
        )
    )

    income = income_q.scalar() or Decimal("0")
    expenses = expenses_q.scalar() or Decimal("0")
    total_investments = investments_q.scalar() or Decimal("0")
    balance = income - expenses
    savings_rate = float(balance / income * 100) if income > 0 else 0.0

    return DashboardSummary(
        total_income=income,
        total_expenses=expenses,
        net_balance=balance,
        total_investments=total_investments,
        savings_rate=round(savings_rate, 1),
        month=month,
        year=year,
    )


@router.get("/category-breakdown", response_model=list[CategoryBreakdown])
async def get_category_breakdown(
    month: int = None,
    year: int = None,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    now = datetime.now(timezone.utc)
    month = month or now.month
    year = year or now.year

    result = await db.execute(
        select(
            Category.name,
            Category.icon,
            Category.color,
            func.sum(Transaction.amount).label("total"),
            func.count(Transaction.id).label("count"),
        )
        .join(Transaction, Transaction.category_id == Category.id)
        .where(
            Transaction.user_id == current_user.id,
            Transaction.type == TransactionType.EXPENSE,
            func.extract("month", Transaction.date) == month,
            func.extract("year", Transaction.date) == year,
        )
        .group_by(Category.name, Category.icon, Category.color)
        .order_by(func.sum(Transaction.amount).desc())
    )
    rows = result.all()

    total = sum(r.total for r in rows) or Decimal("1")
    return [
        CategoryBreakdown(
            category=r.name,
            icon=r.icon,
            color=r.color,
            amount=r.total,
            percentage=round(float(r.total / total * 100), 1),
            count=r.count,
        )
        for r in rows
    ]


@router.get("/monthly-trend", response_model=list[MonthlyTrend])
async def get_monthly_trend(
    months: int = 6,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    result = await db.execute(
        select(
            func.to_char(Transaction.date, "YYYY-MM").label("month"),
            func.sum(
                case((Transaction.type == TransactionType.INCOME, Transaction.amount), else_=0)
            ).label("income"),
            func.sum(
                case((Transaction.type == TransactionType.EXPENSE, Transaction.amount), else_=0)
            ).label("expenses"),
        )
        .where(Transaction.user_id == current_user.id)
        .group_by(func.to_char(Transaction.date, "YYYY-MM"))
        .order_by(func.to_char(Transaction.date, "YYYY-MM").desc())
        .limit(months)
    )
    rows = result.all()

    return [
        MonthlyTrend(
            month=r.month,
            income=r.income or Decimal("0"),
            expenses=r.expenses or Decimal("0"),
            balance=(r.income or Decimal("0")) - (r.expenses or Decimal("0")),
        )
        for r in reversed(rows)
    ]


@router.get("/available-months")
async def get_available_months(
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    result = await db.execute(
        select(func.to_char(Transaction.date, "YYYY-MM").label("month"))
        .where(Transaction.user_id == current_user.id)
        .group_by(func.to_char(Transaction.date, "YYYY-MM"))
        .order_by(func.to_char(Transaction.date, "YYYY-MM").desc())
    )
    months = [r.month for r in result.all()]
    return {"months": months, "latest": months[0] if months else None}
