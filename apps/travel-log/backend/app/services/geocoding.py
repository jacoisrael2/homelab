"""
Geocoding Service
Generates Google Maps links without an API key.
Uses Nominatim (OpenStreetMap) for free lat/lng lookups.
"""
import httpx
import urllib.parse
from typing import Optional, Tuple

NOMINATIM_UA = "TravelLog/1.0 (homelab)"
NOMINATIM_URL = "https://nominatim.openstreetmap.org/search"


def build_google_maps_link(
    city: str,
    country: str,
    place_id: Optional[str] = None,
    lat: Optional[float] = None,
    lng: Optional[float] = None,
) -> str:
    """Link to view a place on Google Maps. Uses place_id if available, else lat/lng, else name search."""
    if place_id:
        return f"https://www.google.com/maps/place/?q=place_id:{place_id}"
    if lat and lng:
        return f"https://www.google.com/maps/search/?api=1&query={lat},{lng}"
    query = urllib.parse.quote(f"{city}, {country}")
    return f"https://www.google.com/maps/search/?api=1&query={query}"


def build_directions_link(
    city: str,
    country: str,
    lat: Optional[float] = None,
    lng: Optional[float] = None,
) -> str:
    """Link for Google Maps navigation (opens native app on iOS/Android)."""
    if lat and lng:
        return f"https://maps.google.com/?q={lat},{lng}"
    destination = urllib.parse.quote(f"{city}, {country}")
    return f"https://maps.google.com/?q={destination}"


async def geocode_city(city: str, country: str) -> Tuple[Optional[float], Optional[float]]:
    """
    Fetch lat/lng for a city via Nominatim (OpenStreetMap).
    Free, no API key needed. Returns (lat, lng) or (None, None) on failure.
    """
    try:
        params = {"q": f"{city}, {country}", "format": "json", "limit": 1, "addressdetails": 0}
        headers = {"User-Agent": NOMINATIM_UA}
        async with httpx.AsyncClient(timeout=8.0) as client:
            r = await client.get(NOMINATIM_URL, params=params, headers=headers)
            r.raise_for_status()
            results = r.json()
            if results:
                return float(results[0]["lat"]), float(results[0]["lon"])
    except Exception as e:
        print(f"[geocoding] Nominatim error for {city}, {country}: {e}")
    return None, None


def enrich_with_map_links(dest: object) -> dict:
    """
    Build google_maps_link and directions_link for a Destination ORM object.
    Returns a dict of computed fields to merge into the response.
    """
    city = getattr(dest, "city", "") or ""
    country = getattr(dest, "country", "") or ""
    lat = getattr(dest, "latitude", None)
    lng = getattr(dest, "longitude", None)
    place_id = getattr(dest, "place_id", None)
    return {
        "google_maps_link": build_google_maps_link(city, country, place_id, lat, lng),
        "directions_link": build_directions_link(city, country, lat, lng),
    }
