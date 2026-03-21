from collections import defaultdict

from app.models.entities import ItineraryDay


class PlannerService:
    @staticmethod
    def group_activities_by_area(itinerary_day: ItineraryDay) -> dict[str, list[str]]:
        grouped: dict[str, list[str]] = defaultdict(list)
        for activity in itinerary_day.activities:
            key = activity.neighborhood or "General"
            grouped[key].append(activity.title)
        return dict(grouped)
