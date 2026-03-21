import streamlit as st
from sqlalchemy.orm import Session

from app.services.planner_service import PlannerService
from app.services.trip_service import TripService


def render(db: Session, trip_id: int):
    st.title("Itinerary Management")
    service = TripService(db)
    days = service.itinerary_for_trip(trip_id)

    for day in days:
        with st.expander(f"{day.day_date} — {day.city}, {day.country}"):
            st.write(f"**Lodging:** {day.lodging or '-'}")
            st.write(f"**Transit Notes:** {day.transit_notes or '-'}")
            st.write(f"**Church Visited:** {day.church_visited or '-'}")
            st.write(f"**Spiritual Reflection:** {day.spiritual_reflection or '-'}")
            st.write(f"**Prayer Notes:** {day.prayer_notes or '-'}")
            for activity in day.activities:
                st.markdown(f"- **{activity.title}** ({activity.activity_type}) — {activity.neighborhood or 'General'}")

            grouped = PlannerService.group_activities_by_area(day)
            st.write("**Smart Planner Suggestion**")
            for area, names in grouped.items():
                st.write(f"{area}: {', '.join(names)}")
