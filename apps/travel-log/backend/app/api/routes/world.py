from fastapi import APIRouter, Query
from app.data.world_data import get_countries, search_cities, search_global

router = APIRouter(prefix="/world", tags=["world"])


@router.get("/countries")
def list_countries():
    """Return all countries with ISO2 code, name, and flag emoji."""
    return get_countries()


@router.get("/cities")
def list_cities(
    country_code: str = Query(..., description="ISO2 country code"),
    q: str = Query("", description="City name prefix to filter by"),
    limit: int = Query(10, ge=1, le=50),
):
    """Search cities within a specific country."""
    return search_cities(country_code, q, limit)


@router.get("/search")
def search(
    q: str = Query(..., min_length=2, description="City name query (searches all countries)"),
    limit: int = Query(15, ge=1, le=30),
):
    """Global city search across all countries."""
    return search_global(q, limit)
