"""
Currency Service
================
High-level currency operations: conversion, budget summaries.
Wraps the exchange_rate_service with trip-aware logic (custom rates).
"""

from datetime import date as date_type
from typing import Optional
from sqlalchemy import select, func
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.budget import TripBudget
from app.models.currency import Currency, TripCurrencySettings
from app.models.expense import Expense, ExpenseCategory
from app.models.destination import Destination
from app.models.trip import Trip
from app.models.committed_expense import CommittedExpense
from app.schemas.budget import BudgetAllocationSummary
from app.schemas.trip import BudgetSummary, DestinationBudget, CategoryBudget, CurrencyBudget, DailyAlert
from app.services import exchange_rate_service


async def get_active_currencies(db: AsyncSession) -> list[Currency]:
    result = await db.execute(
        select(Currency).where(Currency.is_active == True).order_by(Currency.type, Currency.code)
    )
    return list(result.scalars().all())


async def convert_amount(
    db: AsyncSession,
    amount: float,
    from_currency: str,
    to_currency: str,
    trip_id: Optional[str] = None,
) -> tuple[float, float]:
    """
    Convert amount from from_currency to to_currency.

    If trip_id is provided, checks trip_currency_settings for custom stablecoin rates.

    Returns (converted_amount, rate_used).
    """
    custom_rate: Optional[float] = None

    if trip_id:
        result = await db.execute(
            select(TripCurrencySettings).where(TripCurrencySettings.trip_id == trip_id)
        )
        settings_row = result.scalar_one_or_none()
        if settings_row:
            if from_currency == "USDC" and settings_row.custom_usdc_rate:
                custom_rate = settings_row.custom_usdc_rate
            elif from_currency == "USDT" and settings_row.custom_usdt_rate:
                custom_rate = settings_row.custom_usdt_rate

    rate = await exchange_rate_service.get_rate(db, from_currency, to_currency, custom_rate)
    return round(amount * rate, 2), rate


async def get_budget_summary(db: AsyncSession, trip_id: str) -> BudgetSummary:
    """
    Build a complete budget breakdown for a trip:
    - Total spent vs budget (in base currency)
    - Breakdown by destination city
    - Breakdown by expense category
    - Breakdown by original currency (to see fiat vs stablecoin split)
    """
    # Fetch the trip
    trip_result = await db.execute(select(Trip).where(Trip.id == trip_id))
    trip = trip_result.scalar_one_or_none()
    if not trip:
        raise ValueError(f"Trip {trip_id} not found")

    # Total spent
    total_result = await db.execute(
        select(func.coalesce(func.sum(Expense.amount_in_base), 0.0))
        .where(Expense.trip_id == trip_id)
    )
    total_spent = float(total_result.scalar())

    # By destination
    dest_result = await db.execute(
        select(
            Destination.id,
            Destination.city,
            Destination.country,
            func.coalesce(func.sum(Expense.amount_in_base), 0.0).label("total_spent"),
        )
        .join(Expense, Expense.destination_id == Destination.id, isouter=True)
        .where(Destination.trip_id == trip_id)
        .group_by(Destination.id, Destination.city, Destination.country)
        .order_by(Destination.sort_order)
    )
    by_destination = [
        DestinationBudget(
            destination_id=row.id,
            city=row.city,
            country=row.country,
            total_spent=float(row.total_spent),
        )
        for row in dest_result.fetchall()
    ]

    # By category
    cat_result = await db.execute(
        select(
            ExpenseCategory.id,
            ExpenseCategory.name,
            ExpenseCategory.icon,
            ExpenseCategory.color,
            func.coalesce(func.sum(Expense.amount_in_base), 0.0).label("total_spent"),
        )
        .join(Expense, Expense.category_id == ExpenseCategory.id, isouter=True)
        .where(Expense.trip_id == trip_id)
        .group_by(ExpenseCategory.id, ExpenseCategory.name, ExpenseCategory.icon, ExpenseCategory.color)
        .order_by(func.sum(Expense.amount_in_base).desc())
    )
    by_category = [
        CategoryBudget(
            category_id=row.id,
            category_name=row.name,
            icon=row.icon or "",
            color=row.color or "#6b7280",
            total_spent=float(row.total_spent),
        )
        for row in cat_result.fetchall()
    ]

    # By original currency
    cur_result = await db.execute(
        select(
            Expense.currency_code,
            Currency.symbol,
            func.sum(Expense.amount).label("total_original"),
            func.sum(Expense.amount_in_base).label("total_in_base"),
        )
        .join(Currency, Currency.code == Expense.currency_code)
        .where(Expense.trip_id == trip_id)
        .group_by(Expense.currency_code, Currency.symbol)
    )
    by_currency = [
        CurrencyBudget(
            currency_code=row.currency_code,
            symbol=row.symbol,
            total_original=float(row.total_original),
            total_in_base=float(row.total_in_base),
        )
        for row in cur_result.fetchall()
    ]

    # Per-currency budget allocations vs actual spend
    budget_result = await db.execute(
        select(
            TripBudget.currency_code,
            TripBudget.amount,
            Currency.symbol,
        )
        .join(Currency, Currency.code == TripBudget.currency_code)
        .where(TripBudget.trip_id == trip_id)
        .order_by(TripBudget.currency_code)
    )
    spent_by_currency = {c.currency_code: c.total_original for c in by_currency}
    by_budget = [
        BudgetAllocationSummary(
            currency_code=row.currency_code,
            symbol=row.symbol,
            allocated=float(row.amount),
            spent=spent_by_currency.get(row.currency_code, 0.0),
            remaining=float(row.amount) - spent_by_currency.get(row.currency_code, 0.0),
            percent_spent=round(
                spent_by_currency.get(row.currency_code, 0.0) / float(row.amount) * 100, 1
            ) if float(row.amount) > 0 else 0.0,
        )
        for row in budget_result.fetchall()
    ]

    total_budget = float(trip.total_budget)
    remaining = total_budget - total_spent
    percent_spent = round((total_spent / total_budget * 100), 1) if total_budget > 0 else 0.0

    return BudgetSummary(
        trip_id=trip_id,
        trip_name=trip.name,
        total_budget=total_budget,
        total_spent=total_spent,
        remaining=remaining,
        base_currency_code=trip.base_currency_code,
        percent_spent=percent_spent,
        by_destination=by_destination,
        by_category=by_category,
        by_currency=by_currency,
        by_budget=by_budget,
    )


async def get_daily_alert(db: AsyncSession, trip_id: str) -> DailyAlert:
    """
    Compute today's spending status vs the safe daily limit for the base currency.

    Uses only expenses in base_currency so USDT/BRL spending does not pollute the
    EUR daily limit. Budget is sourced from trip_budgets (per-currency allocation)
    with trips.total_budget as fallback.
    """
    trip_result = await db.execute(select(Trip).where(Trip.id == trip_id))
    trip = trip_result.scalar_one_or_none()
    if not trip:
        raise ValueError(f"Trip {trip_id} not found")

    base = trip.base_currency_code

    # Use the per-currency budget allocation for the base currency when available
    budget_row = await db.execute(
        select(TripBudget).where(
            TripBudget.trip_id == trip_id,
            TripBudget.currency_code == base,
        )
    )
    budget_entry = budget_row.scalar_one_or_none()
    budget_amount = float(budget_entry.amount) if budget_entry else float(trip.total_budget)

    # Total spent in base currency only (USDT/BRL spending is isolated in its own cofrinho)
    total_result = await db.execute(
        select(func.coalesce(func.sum(Expense.amount), 0.0))
        .where(Expense.trip_id == trip_id, Expense.currency_code == base)
    )
    total_spent = float(total_result.scalar())
    remaining = budget_amount - total_spent

    # Committed but not yet charged, in base currency only
    committed_result = await db.execute(
        select(func.coalesce(func.sum(CommittedExpense.amount), 0.0))
        .where(
            CommittedExpense.trip_id == trip_id,
            CommittedExpense.status == "pending",
            CommittedExpense.currency_code == base,
        )
    )
    committed_pending = float(committed_result.scalar())

    today = date_type.today()
    days_remaining = max(0, (trip.end_date - today).days)

    # Safe daily limit accounts for committed charges not yet debited
    available_for_daily = remaining - committed_pending
    safe_daily_limit = (available_for_daily / days_remaining) if days_remaining > 0 else 0.0

    # Today's spending in base currency only
    today_result = await db.execute(
        select(func.coalesce(func.sum(Expense.amount), 0.0))
        .where(Expense.trip_id == trip_id, Expense.expense_date == today, Expense.currency_code == base)
    )
    today_spent = float(today_result.scalar())

    if days_remaining <= 0 or safe_daily_limit <= 0:
        status = "ok"
    elif today_spent > safe_daily_limit * 1.2:
        status = "danger"
    elif today_spent > safe_daily_limit:
        status = "warning"
    else:
        status = "ok"

    return DailyAlert(
        status=status,
        safe_daily_limit=round(safe_daily_limit, 2),
        today_spent=round(today_spent, 2),
        remaining=round(remaining, 2),
        committed_pending=round(committed_pending, 2),
        days_remaining=days_remaining,
        base_currency_code=trip.base_currency_code,
        trip_end_date=trip.end_date,
    )
