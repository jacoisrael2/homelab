from datetime import date
from decimal import Decimal

from sqlalchemy.orm import Session

from app.models.entities import Activity, ItineraryDay, Trip, User
from app.models.enums import CurrencyCode, ReflectionMood


class SeedService:
    def __init__(self, db: Session):
        self.db = db

    def seed(self) -> None:
        if self.db.query(User).first():
            return

        user = User(email="owner@example.com", full_name="Portfolio Owner", home_currency=CurrencyCode.EUR)
        trip = Trip(
            user=user,
            name="Eurotrip 2026",
            start_date=date(2026, 4, 7),
            end_date=date(2026, 5, 5),
            base_currency=CurrencyCode.EUR,
            total_budget=Decimal("6000.00"),
            notes="Real-world portfolio project trip.",
        )

        day1 = ItineraryDay(
            trip=trip,
            day_date=date(2026, 4, 8),
            city="Lisbon",
            country="Portugal",
            lodging="Lisbon Center Hotel",
            transit_notes="Airport to hotel via metro.",
            spiritual_reflection="Grateful for a peaceful first day in Europe.",
            prayer_notes="Pray for safe travel and discernment.",
            church_visited="Sé Cathedral",
            mood=ReflectionMood.GRATEFUL,
        )
        day1.activities = [
            Activity(title="Sé Cathedral", activity_type="church", neighborhood="Alfama", estimated_cost_eur=0),
            Activity(title="São Domingos", activity_type="church", neighborhood="Baixa", estimated_cost_eur=0),
            Activity(title="National Pantheon", activity_type="museum", neighborhood="Alfama", estimated_cost_eur=10),
        ]

        day2 = ItineraryDay(
            trip=trip,
            day_date=date(2026, 4, 13),
            city="Rome",
            country="Italy",
            lodging="Rome Termini Hotel",
            transit_notes="Metro and walking.",
            spiritual_reflection="Rome feels dense with history and faith.",
            prayer_notes="Thanksgiving for pilgrimage moments.",
            church_visited="St Peter’s Basilica",
            mood=ReflectionMood.INSPIRED,
        )
        day2.activities = [
            Activity(title="Colosseum", activity_type="landmark", neighborhood="Centro Storico", estimated_cost_eur=18),
            Activity(title="Roman Forum", activity_type="landmark", neighborhood="Centro Storico", estimated_cost_eur=0),
            Activity(title="St Peter’s Basilica", activity_type="church", neighborhood="Vatican", estimated_cost_eur=0),
        ]

        self.db.add_all([user, trip, day1, day2])
        self.db.commit()
