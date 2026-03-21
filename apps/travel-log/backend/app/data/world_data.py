"""
World cities/countries data loaded from the bundled JSON (downloaded at Docker build time).
Source: dr5hn/countries-states-cities-database (countries+cities.json)
"""

import json
from pathlib import Path
from functools import lru_cache
from typing import Any

DATA_FILE = Path(__file__).parent / "world_cities.json"


@lru_cache(maxsize=1)
def _load() -> tuple[list[dict[str, Any]], dict[str, dict[str, Any]]]:
    if not DATA_FILE.exists():
        return [], {}
    with DATA_FILE.open(encoding="utf-8") as f:
        countries: list[dict[str, Any]] = json.load(f)
    country_map = {c["iso2"]: c for c in countries if c.get("iso2")}
    return countries, country_map


def get_countries() -> list[dict[str, str]]:
    countries, _ = _load()
    return [
        {"code": c["iso2"], "name": c["name"], "emoji": c.get("emoji", "")}
        for c in countries
        if c.get("iso2")
    ]


def search_cities(country_code: str, q: str, limit: int = 10) -> list[dict]:
    _, country_map = _load()
    country = country_map.get(country_code.upper())
    if not country:
        return []
    q_lower = q.strip().lower()
    results = []
    for city in country.get("cities", []):
        if not q_lower or q_lower in city["name"].lower():
            results.append(_city_result(city, country))
            if len(results) >= limit:
                break
    return results


def search_global(q: str, limit: int = 15) -> list[dict]:
    countries, _ = _load()
    q_lower = q.strip().lower()
    results = []
    for country in countries:
        for city in country.get("cities", []):
            if q_lower in city["name"].lower():
                results.append(_city_result(city, country))
                if len(results) >= limit:
                    return results
    return results


def _city_result(city: dict, country: dict) -> dict:
    lat = city.get("latitude")
    lng = city.get("longitude")
    return {
        "city": city["name"],
        "country": country["name"],
        "country_code": country["iso2"],
        "emoji": country.get("emoji", ""),
        "latitude": float(lat) if lat else None,
        "longitude": float(lng) if lng else None,
    }
