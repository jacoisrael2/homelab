from pydantic import BaseModel
from datetime import datetime
from typing import Optional, List
from enum import Enum

class TransactionType(str, Enum):
    INCOME = "income"
    EXPENSE = "expense"
    INVESTMENT = "investment"

class CategoryBase(BaseModel):
    name: str
    description: Optional[str] = None

class Category(CategoryBase):
    id: int
    class Config:
        from_attributes = True

class TransactionBase(BaseModel):
    date: datetime
    description: str
    amount: float
    type: TransactionType
    category_id: Optional[int] = None
    is_ai_classified: bool = False
    raw_data: Optional[str] = None

class Transaction(TransactionBase):
    id: int
    category: Optional[Category] = None
    class Config:
        from_attributes = True

class InvestmentBase(BaseModel):
    symbol: str
    quantity: float
    average_price: float
    current_price: Optional[float] = None
    type: str
    location: str

class Investment(InvestmentBase):
    id: int
    class Config:
        from_attributes = True
