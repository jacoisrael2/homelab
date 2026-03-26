from datetime import datetime
from typing import Optional
from pydantic import BaseModel


class TripBudgetCreate(BaseModel):
    currency_code: str
    amount: float
    notes: Optional[str] = None


class TripBudgetUpdate(BaseModel):
    amount: float
    notes: Optional[str] = None


class TripBudgetRead(BaseModel):
    trip_id: str
    currency_code: str
    amount: float
    notes: Optional[str] = None
    created_at: datetime

    model_config = {"from_attributes": True}


class BudgetAllocationSummary(BaseModel):
    """Per-currency budget vs actual spend — included in BudgetSummary."""
    currency_code: str
    symbol: str
    allocated: float      # amount the user budgeted in this currency
    spent: float          # sum of expenses logged in this currency (original amount)
    remaining: float      # allocated - spent
    percent_spent: float
