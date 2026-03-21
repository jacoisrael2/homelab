from decimal import Decimal

import streamlit as st
from sqlalchemy.orm import Session

from app.components.charts import Charts
from app.services.trip_service import TripService


def render(db: Session, trip_id: int):
    st.title("Dashboard")
    service = TripService(db)
    summary = service.dashboard_summary(trip_id)
    c1, c2, c3, c4 = st.columns(4)
    c1.metric("Total Budget", f"€{summary['trip'].total_budget}")
    c2.metric("Spent", f"€{Decimal(summary['total_spent']):,.2f}")
    c3.metric("Remaining", f"€{Decimal(summary['remaining']):,.2f}")
    c4.metric("Daily Average", f"€{summary['daily_average']}")

    ts = service.expense_timeseries(trip_id)
    fig = Charts.cumulative_expense_chart(ts)
    if fig:
        st.plotly_chart(fig, use_container_width=True)

    city_df = service.expenses_by_dimension(trip_id, "city")
    city_fig = Charts.bar_chart(city_df, "city", "amount_eur", "Expenses by City")
    if city_fig:
        st.plotly_chart(city_fig, use_container_width=True)
