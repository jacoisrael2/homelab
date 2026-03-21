import streamlit as st
from sqlalchemy.orm import Session

from app.components.charts import Charts
from app.services.trip_service import TripService


def render(db: Session, trip_id: int):
    st.title("Reporting")
    service = TripService(db)

    category_df = service.expenses_by_dimension(trip_id, "category")
    city_df = service.expenses_by_dimension(trip_id, "city")

    st.subheader("Expenses by Category")
    fig1 = Charts.bar_chart(category_df, "category", "amount_eur", "Expenses by Category")
    if fig1:
        st.plotly_chart(fig1, use_container_width=True)

    st.subheader("Expenses by City")
    fig2 = Charts.bar_chart(city_df, "city", "amount_eur", "Expenses by City")
    if fig2:
        st.plotly_chart(fig2, use_container_width=True)
