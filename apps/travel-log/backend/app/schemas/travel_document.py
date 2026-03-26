from datetime import datetime
from typing import Optional
from pydantic import BaseModel


class TravelDocumentMeta(BaseModel):
    id: int
    trip_id: str
    name: str
    category: str
    file_name: str
    file_type: str
    file_size: int
    notes: Optional[str] = None
    is_sensitive: bool
    created_at: datetime
    has_thumbnail: bool

    model_config = {"from_attributes": True}


class TravelDocumentUpdate(BaseModel):
    name: Optional[str] = None
    category: Optional[str] = None
    notes: Optional[str] = None
