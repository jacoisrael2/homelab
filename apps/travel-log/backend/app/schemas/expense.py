from datetime import date, datetime
from typing import Optional
from pydantic import BaseModel


class ExpenseCategoryRead(BaseModel):
    id: int
    name: str
    icon: Optional[str] = None
    color: Optional[str] = None
    is_default: bool
    group_name: Optional[str] = None
    sort_order: int = 0

    model_config = {"from_attributes": True}


class ExpenseCreate(BaseModel):
    destination_id: Optional[str] = None
    category_id: int
    amount: float
    currency_code: str
    description: Optional[str] = None
    expense_date: date
    receipt_url: Optional[str] = None
    payment_method: Optional[str] = None


class ExpenseUpdate(BaseModel):
    destination_id: Optional[str] = None
    category_id: Optional[int] = None
    amount: Optional[float] = None
    currency_code: Optional[str] = None
    description: Optional[str] = None
    expense_date: Optional[date] = None
    receipt_url: Optional[str] = None
    payment_method: Optional[str] = None


class ExpenseRead(BaseModel):
    id: str
    trip_id: str
    destination_id: Optional[str] = None
    category_id: int
    category: Optional[ExpenseCategoryRead] = None
    amount: float
    currency_code: str
    amount_in_base: float
    exchange_rate_used: Optional[float] = None
    description: Optional[str] = None
    expense_date: date
    receipt_url: Optional[str] = None
    payment_method: Optional[str] = None
    created_at: datetime
    updated_at: datetime

    model_config = {"from_attributes": True}
