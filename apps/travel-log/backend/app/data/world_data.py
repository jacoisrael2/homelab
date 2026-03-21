"""
World cities/countries data loaded from files bundled at Docker build time.
  countries.json  — dr5hn/countries-states-cities-database: id, name, iso2, emoji, ...
  cities.json     — dr5hn/countries-states-cities-database: id, name, country_code, latitude, longitude, ...
"""

import json
from pathlib import Path
from functools import lru_cache
from typing import Any

_DATA_DIR = Path(__file__).parent
_COUNTRIES_FILE = _DATA_DIR / "countries.json"
_CITIES_FILE    = _DATA_DIR / "cities.json"


def _load_json(path: Path) -> list:
    if not path.exists():
        return []
    with path.open(encoding="utf-8") as f:
        return json.load(f)


@lru_cache(maxsize=1)
def _load() -> tuple[list[dict], dict[str, dict], dict[str, list[dict]]]:
    """
    Returns:
        countries      — list of country dicts (iso2, name, emoji)
        country_map    — iso2 → country dict
        cities_by_code — iso2 → list of city dicts
    """
    raw_countries = _load_json(_COUNTRIES_FILE)
    raw_cities    = _load_json(_CITIES_FILE)

    countries: list[dict] = []
    country_map: dict[str, dict] = {}
    for c in raw_countries:
        iso2 = c.get("iso2", "")
        if not iso2:
            continue
        entry = {"code": iso2, "name": c.get("name", ""), "emoji": c.get("emoji", "")}
        countries.append(entry)
        country_map[iso2.upper()] = entry

    cities_by_code: dict[str, list[dict]] = {}
    for city in raw_cities:
        code = (city.get("country_code") or "").upper()
        if not code:
            continue
        lat = city.get("latitude")
        lng = city.get("longitude")
        entry = {
            "city":         city.get("name", ""),
            "country_code": code,
            "latitude":     float(lat) if lat else None,
            "longitude":    float(lng) if lng else None,
        }
        cities_by_code.setdefault(code, []).append(entry)

    return countries, country_map, cities_by_code


def get_countries() -> list[dict]:
    countries, _, _ = _load()
    return countries


def search_cities(country_code: str, q: str, limit: int = 10) -> list[dict]:
    _, country_map, cities_by_code = _load()
    code = country_code.upper()
    country = country_map.get(code, {})
    cities  = cities_by_code.get(code, [])
    q_lower = q.strip().lower()

    results = []
    for city in cities:
        if not q_lower or q_lower in city["city"].lower():
            results.append({
                "city":         city["city"],
                "country":      country.get("name", ""),
                "country_code": code,
                "emoji":        country.get("emoji", ""),
                "latitude":     city["latitude"],
                "longitude":    city["longitude"],
            })
            if len(results) >= limit:
                break
    return results


def search_global(q: str, limit: int = 15) -> list[dict]:
    _, country_map, cities_by_code = _load()
    q_lower = q.strip().lower()
    results = []
    for code, cities in cities_by_code.items():
        country = country_map.get(code, {})
        for city in cities:
            if q_lower in city["city"].lower():
                results.append({
                    "city":         city["city"],
                    "country":      country.get("name", ""),
                    "country_code": code,
                    "emoji":        country.get("emoji", ""),
                    "latitude":     city["latitude"],
                    "longitude":    city["longitude"],
                })
                if len(results) >= limit:
                    return results
    return results
