"""
Dashboard Routes
"""
from datetime import date, datetime, timezone
from decimal import Decimal

from fastapi import APIRouter, Depends
from sqlalchemy import select, func, and_, case, text
from sqlalchemy.ext.asyncio import AsyncSession

from app.api.routes.auth import get_current_user
from app.db.session import get_db
from app.models.category import Category
from app.models.debt import Debt
from app.models.investment import Investment
from app.models.transaction import Transaction, TransactionType
from app.models.user import User
from app.schemas.schemas import (
    CategoryBreakdown, DashboardSummary, MonthlyTrend
)

router = APIRouter()


def _period_date_filters(
    period: str,
    year: int,
    month: int | None,
    quarter: int | None,
    semester: int | None,
):
    """Return SQLAlchemy filter conditions for a given period."""
    if period == "quarter":
        q = quarter or 1
        start_month = (q - 1) * 3 + 1
        end_month = q * 3
        return [
            func.extract("year", Transaction.date) == year,
            func.extract("month", Transaction.date) >= start_month,
            func.extract("month", Transaction.date) <= end_month,
        ]
    elif period == "semester":
        s = semester or 1
        start_month = 1 if s == 1 else 7
        end_month = 6 if s == 1 else 12
        return [
            func.extract("year", Transaction.date) == year,
            func.extract("month", Transaction.date) >= start_month,
            func.extract("month", Transaction.date) <= end_month,
        ]
    elif period == "year":
        return [func.extract("year", Transaction.date) == year]
    else:  # month (default)
        now = datetime.now(timezone.utc)
        m = month or now.month
        return [
            func.extract("month", Transaction.date) == m,
            func.extract("year", Transaction.date) == year,
        ]


@router.get("/summary", response_model=DashboardSummary)
async def get_summary(
    period: str = "month",
    month: int = None,
    year: int = None,
    quarter: int = None,
    semester: int = None,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    now = datetime.now(timezone.utc)
    year = year or now.year
    month = month or now.month

    period_filters = _period_date_filters(period, year, month, quarter, semester)
    filters = [Transaction.user_id == current_user.id] + period_filters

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
        month=month if period == "month" else 0,
        year=year,
    )


@router.get("/category-breakdown", response_model=list[CategoryBreakdown])
async def get_category_breakdown(
    period: str = "month",
    month: int = None,
    year: int = None,
    quarter: int = None,
    semester: int = None,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    now = datetime.now(timezone.utc)
    year = year or now.year
    month = month or now.month

    period_filters = _period_date_filters(period, year, month, quarter, semester)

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
            *period_filters,
        )
        .group_by(Category.name, Category.icon, Category.color)
        .order_by(func.sum(Transaction.amount).desc())
    )
    rows = result.all()

    if not rows:
        return []

    grand_total = sum(float(r.total) for r in rows) or 1.0

    # Top 6 + Others
    top = rows[:6]
    others = rows[6:]
    breakdown = []
    for r in top:
        breakdown.append(CategoryBreakdown(
            category=r.name,
            icon=r.icon,
            color=r.color,
            amount=round(float(r.total), 2),
            percentage=round(float(r.total) / grand_total * 100, 1),
            count=r.count,
        ))
    if others:
        other_total = sum(float(r.total) for r in others)
        breakdown.append(CategoryBreakdown(
            category="Outros",
            icon="📦",
            color="#94a3b8",
            amount=round(other_total, 2),
            percentage=round(other_total / grand_total * 100, 1),
            count=sum(r.count for r in others),
        ))
    return breakdown


@router.get("/monthly-trend", response_model=list[MonthlyTrend])
async def get_monthly_trend(
    months: int = 6,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    # Get active debts monthly total
    debts_result = await db.execute(
        select(func.coalesce(func.sum(Debt.monthly_amount), 0)).where(
            Debt.user_id == current_user.id, Debt.is_active == True
        )
    )
    debt_committed = debts_result.scalar() or Decimal("0")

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
        .group_by(text("1"))
        .order_by(text("1 desc"))
        .limit(months)
    )
    rows = result.all()

    return [
        MonthlyTrend(
            month=r.month,
            income=r.income or Decimal("0"),
            expenses=r.expenses or Decimal("0"),
            balance=(r.income or Decimal("0")) - (r.expenses or Decimal("0")),
            debt_committed=debt_committed,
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
        .group_by(text("1"))
        .order_by(text("1 desc"))
    )
    months = [r.month for r in result.all()]
    return {"months": months, "latest": months[0] if months else None}


@router.get("/debts-summary")
async def get_debts_summary(
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    result = await db.execute(
        select(Debt).where(Debt.user_id == current_user.id, Debt.is_active == True)
    )
    debts = result.scalars().all()
    monthly_total = sum(d.monthly_amount for d in debts)
    fixed_total = sum(d.monthly_amount for d in debts if d.variability == "fixed")
    variable_total = sum(d.monthly_amount for d in debts if d.variability == "variable")
    today = date.today()
    upcoming = sorted(debts, key=lambda d: d.due_day if d.due_day >= today.day else d.due_day + 31)
    next_due = upcoming[0] if upcoming else None
    return {
        "monthly_total": float(monthly_total),
        "fixed_total": float(fixed_total),
        "variable_total": float(variable_total),
        "active_count": len(debts),
        "next_due": next_due.name if next_due else None,
        "next_due_day": next_due.due_day if next_due else None,
    }
