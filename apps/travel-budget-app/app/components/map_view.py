import folium
from streamlit_folium import st_folium

from app.models.entities import ItineraryDay


class MapView:
    @staticmethod
    def render_day_map(day: ItineraryDay):
        points = [a for a in day.activities if a.latitude and a.longitude]
        if not points:
            return None
        center = [float(points[0].latitude), float(points[0].longitude)]
        fmap = folium.Map(location=center, zoom_start=13)
        for activity in points:
            folium.Marker(
                [float(activity.latitude), float(activity.longitude)],
                popup=f"{activity.title} ({activity.neighborhood or 'General'})",
            ).add_to(fmap)
        st_folium(fmap, width=700, height=400)
