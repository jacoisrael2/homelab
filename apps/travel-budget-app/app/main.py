from importlib import import_module

import streamlit as st

from app.database.init_db import init_db
from app.database.session import SessionLocal
from app.models.entities import Trip
from app.services.seed_service import SeedService

st.set_page_config(page_title="Travel Budget & Itinerary Manager", layout="wide")

PAGES = {
    "Dashboard": "app.pages.1_Dashboard",
    "Expenses": "app.pages.2_Expenses",
    "Itinerary": "app.pages.3_Itinerary",
    "Reports": "app.pages.4_Reports",
}


def bootstrap() -> int:
    init_db()
    with SessionLocal() as db:
        SeedService(db).seed()
        trip = db.query(Trip).first()
        return trip.id


def main() -> None:
    trip_id = bootstrap()
    st.sidebar.title("Eurotrip 2026")
    selected_page = st.sidebar.radio("Navigation", options=list(PAGES.keys()))
    with SessionLocal() as db:
        module = import_module(PAGES[selected_page])
        module.render(db, trip_id)


if __name__ == "__main__":
    main()
