from datetime import datetime
from typing import Optional, List, Any
from pydantic import BaseModel


class FoodDish(BaseModel):
    name: str
    local_name: Optional[str] = None
    description: str
    where_to_find: Optional[str] = None
    price_range_eur: Optional[str] = None
    spicy_level: int = 0
    is_safe: bool = True
    warning: Optional[str] = None


class FoodSuggestionRequest(BaseModel):
    destination_id: str
    force_refresh: bool = False


class FoodSuggestionOut(BaseModel):
    id: int
    trip_id: str
    destination_id: str
    city: str
    dishes: List[FoodDish]
    created_at: datetime
    cached: bool = False
