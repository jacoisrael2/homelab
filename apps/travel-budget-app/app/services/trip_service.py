from __future__ import annotations

from datetime import date
from decimal import Decimal

import pandas as pd
from sqlalchemy import func, select
from sqlalchemy.orm import Session, joinedload

from app.models.entities import Expense, ItineraryDay, Trip
from app.models.enums import CurrencyCode
from app.services.currency_service import CurrencyService


class TripService:
    def __init__(self, db: Session):
        self.db = db
        self.currency_service = CurrencyService(db)

    def get_default_trip(self) -> Trip | None:
        return self.db.execute(select(Trip).order_by(Trip.start_date.asc())).scalar_one_or_none()

    def create_expense(
        self,
        trip_id: int,
        expense_date: date,
        city: str,
        country: str,
        category: str,
        description: str,
        amount_original: Decimal,
        currency_original: CurrencyCode,
        payment_source: str,
        is_fixed_cost: bool,
    ) -> Expense:
        rate = self.currency_service.get_rate(currency_original, CurrencyCode.EUR, expense_date)
        amount_eur = (amount_original * rate).quantize(Decimal("0.01"))
        expense = Expense(
            trip_id=trip_id,
            expense_date=expense_date,
            city=city,
            country=country,
            category=category,
            description=description,
            amount_original=amount_original,
            currency_original=currency_original,
            fx_rate_to_eur=rate,
            amount_eur=amount_eur,
            payment_source=payment_source,
            is_fixed_cost=is_fixed_cost,
        )
        self.db.add(expense)
        self.db.commit()
        self.db.refresh(expense)
        return expense

    def dashboard_summary(self, trip_id: int) -> dict:
        trip = self.db.get(Trip, trip_id)
        total_spent = self.db.execute(
            select(func.coalesce(func.sum(Expense.amount_eur), 0)).where(Expense.trip_id == trip_id)
        ).scalar_one()
        total_days = max((trip.end_date - trip.start_date).days + 1, 1)
        elapsed_days = min(max((date.today() - trip.start_date).days + 1, 1), total_days)
        remaining = Decimal(trip.total_budget) - Decimal(total_spent)
        daily_average = (Decimal(total_spent) / Decimal(elapsed_days)).quantize(Decimal("0.01"))
        target_daily = (Decimal(trip.total_budget) / Decimal(total_days)).quantize(Decimal("0.01"))
        return {
            "trip": trip,
            "total_spent": Decimal(total_spent),
            "remaining": remaining,
            "daily_average": daily_average,
            "target_daily": target_daily,
            "total_days": total_days,
            "elapsed_days": elapsed_days,
        }

    def expense_timeseries(self, trip_id: int) -> pd.DataFrame:
        rows = self.db.execute(
            select(Expense.expense_date, Expense.amount_eur).where(Expense.trip_id == trip_id).order_by(Expense.expense_date)
        ).all()
        df = pd.DataFrame(rows, columns=["date", "amount_eur"])
        if df.empty:
            return pd.DataFrame(columns=["date", "amount_eur", "cumulative_eur"])
        grouped = df.groupby("date", as_index=False)["amount_eur"].sum()
        grouped["cumulative_eur"] = grouped["amount_eur"].cumsum()
        return grouped

    def expenses_by_dimension(self, trip_id: int, dimension: str) -> pd.DataFrame:
        if dimension not in {"city", "category"}:
            raise ValueError("Unsupported dimension")
        col = getattr(Expense, dimension)
        rows = self.db.execute(
            select(col, func.sum(Expense.amount_eur)).where(Expense.trip_id == trip_id).group_by(col)
        ).all()
        return pd.DataFrame(rows, columns=[dimension, "amount_eur"]).sort_values("amount_eur", ascending=False)

    def itinerary_for_trip(self, trip_id: int) -> list[ItineraryDay]:
        stmt = (
            select(ItineraryDay)
            .where(ItineraryDay.trip_id == trip_id)
            .order_by(ItineraryDay.day_date)
            .options(joinedload(ItineraryDay.activities))
        )
        return list(self.db.execute(stmt).scalars().unique().all())
