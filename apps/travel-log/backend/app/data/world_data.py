"""
World cities/countries data loaded from files bundled at Docker build time.

  countries.json         — iso2, name, emoji per country
  countries_cities.json  — country name + city name list (cities are strings, no lat/lng)

cities.json from the same repo is stored in Git LFS and cannot be fetched
via raw.githubusercontent.com from CI — lat/lng will be null until an
alternative source is added.
"""

import json
from pathlib import Path
from functools import lru_cache

_DATA_DIR             = Path(__file__).parent
_COUNTRIES_FILE       = _DATA_DIR / "countries.json"
_COUNTRIES_CITIES_FILE = _DATA_DIR / "countries_cities.json"


def _load_json(path: Path) -> list:
    if not path.exists():
        return []
    with path.open(encoding="utf-8") as f:
        return json.load(f)


@lru_cache(maxsize=1)
def _load() -> tuple[list[dict], dict[str, dict], dict[str, list[str]]]:
    """
    Returns:
        countries      — ordered list of {code, name, emoji}
        country_map    — iso2 → {code, name, emoji}
        cities_by_code — iso2 → [city_name, ...]
    """
    raw_countries        = _load_json(_COUNTRIES_FILE)
    raw_countries_cities = _load_json(_COUNTRIES_CITIES_FILE)

    # Build iso2 → meta from countries.json
    country_map: dict[str, dict] = {}
    for c in raw_countries:
        iso2 = (c.get("iso2") or "").upper()
        if iso2:
            country_map[iso2] = {"code": iso2, "name": c.get("name", ""), "emoji": c.get("emoji", "")}

    # Build name → iso2 lookup (lowercase) for matching with countries_cities.json
    name_to_iso2: dict[str, str] = {v["name"].lower(): k for k, v in country_map.items()}

    # Build iso2 → [city_name] from countries+cities.json
    cities_by_code: dict[str, list[str]] = {}
    for entry in raw_countries_cities:
        cname = entry.get("name", "")
        iso2  = name_to_iso2.get(cname.lower(), "")
        if iso2 and isinstance(entry.get("cities"), list):
            cities_by_code[iso2] = entry["cities"]

    # Final ordered country list (preserve countries.json order)
    countries = list(country_map.values())

    return countries, country_map, cities_by_code


def get_countries() -> list[dict]:
    countries, _, _ = _load()
    return countries


def search_cities(country_code: str, q: str, limit: int = 10) -> list[dict]:
    _, country_map, cities_by_code = _load()
    code    = country_code.upper()
    country = country_map.get(code, {})
    cities  = cities_by_code.get(code, [])
    q_lower = q.strip().lower()

    results = []
    for city_name in cities:
        if not q_lower or q_lower in city_name.lower():
            results.append(_make_result(city_name, country))
            if len(results) >= limit:
                break
    return results


def search_global(q: str, limit: int = 15) -> list[dict]:
    _, country_map, cities_by_code = _load()
    q_lower = q.strip().lower()
    results = []
    for code, cities in cities_by_code.items():
        country = country_map.get(code, {})
        for city_name in cities:
            if q_lower in city_name.lower():
                results.append(_make_result(city_name, country))
                if len(results) >= limit:
                    return results
    return results


def _make_result(city_name: str, country: dict) -> dict:
    return {
        "city":         city_name,
        "country":      country.get("name", ""),
        "country_code": country.get("code", ""),
        "emoji":        country.get("emoji", ""),
        "latitude":     None,
        "longitude":    None,
    }
