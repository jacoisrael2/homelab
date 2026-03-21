from datetime import date
from decimal import Decimal

import pandas as pd
import streamlit as st
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models.entities import Expense
from app.models.enums import CurrencyCode, ExpenseCategory
from app.services.trip_service import TripService


def render(db: Session, trip_id: int):
    st.title("Daily Expense Tracking")
    service = TripService(db)

    with st.form("expense_form"):
        expense_date = st.date_input("Date", value=date.today())
        city = st.text_input("City", value="Lisbon")
        country = st.text_input("Country", value="Portugal")
        category = st.selectbox("Category", options=[c.value for c in ExpenseCategory])
        description = st.text_input("Description", value="Lunch")
        amount = st.number_input("Amount", min_value=0.0, step=1.0, value=10.0)
        currency = st.selectbox("Currency", options=[c.value for c in CurrencyCode], index=0)
        payment_source = st.text_input("Payment Source", value="Wise")
        is_fixed_cost = st.checkbox("Fixed Cost")
        submitted = st.form_submit_button("Add Expense")

    if submitted:
        expense = service.create_expense(
            trip_id=trip_id,
            expense_date=expense_date,
            city=city,
            country=country,
            category=category,
            description=description,
            amount_original=Decimal(str(amount)),
            currency_original=CurrencyCode(currency),
            payment_source=payment_source,
            is_fixed_cost=is_fixed_cost,
        )
        st.success(f"Expense saved: {expense.description} -> €{expense.amount_eur}")

    rows = db.execute(
        select(Expense).where(Expense.trip_id == trip_id).order_by(Expense.expense_date.desc())
    ).scalars().all()
    if rows:
        df = pd.DataFrame(
            [
                {
                    "date": r.expense_date,
                    "city": r.city,
                    "category": r.category.value,
                    "description": r.description,
                    "amount_original": float(r.amount_original),
                    "currency": r.currency_original.value,
                    "amount_eur": float(r.amount_eur),
                    "source": r.payment_source,
                }
                for r in rows
            ]
        )
        st.dataframe(df, use_container_width=True)
