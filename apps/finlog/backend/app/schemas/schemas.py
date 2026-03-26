"""
Pydantic Schemas - Request/Response models
"""
from datetime import date, datetime
from decimal import Decimal
from typing import Optional
from uuid import UUID

from pydantic import BaseModel, EmailStr, Field

from app.models.transaction import TransactionType
from app.models.investment import InvestmentType, InvestmentCurrency


# ─── Auth ────────────────────────────────────────────────────────────────────

class UserCreate(BaseModel):
    email: EmailStr
    password: str = Field(min_length=8)
    full_name: str = Field(min_length=1, max_length=255)


class UserLogin(BaseModel):
    email: EmailStr
    password: str


class UserResponse(BaseModel):
    id: UUID
    email: str
    full_name: str
    is_active: bool
    created_at: datetime

    model_config = {"from_attributes": True}


class Token(BaseModel):
    access_token: str
    token_type: str = "bearer"
    user: UserResponse


# ─── Category ────────────────────────────────────────────────────────────────

class CategoryCreate(BaseModel):
    name: str = Field(min_length=1, max_length=100)
    icon: str = "📦"
    color: str = "#6366f1"
    is_income: bool = False


class CategoryUpdate(BaseModel):
    name: Optional[str] = None
    icon: Optional[str] = None
    color: Optional[str] = None


class CategoryResponse(BaseModel):
    id: UUID
    name: str
    icon: str
    color: str
    is_income: bool
    is_system: bool

    model_config = {"from_attributes": True}


# ─── Transaction ─────────────────────────────────────────────────────────────

class TransactionCreate(BaseModel):
    description: str = Field(min_length=1, max_length=500)
    amount: Decimal = Field(gt=0)
    type: TransactionType
    date: datetime
    category_id: Optional[UUID] = None
    account: Optional[str] = None
    bank: Optional[str] = None
    notes: Optional[str] = None
    source_name: Optional[str] = None
    source_document: Optional[str] = None
    source_type: Optional[str] = None
    payment_type: Optional[str] = None


class TransactionUpdate(BaseModel):
    description: Optional[str] = None
    amount: Optional[Decimal] = None
    type: Optional[TransactionType] = None
    date: Optional[datetime] = None
    category_id: Optional[UUID] = None
    account: Optional[str] = None
    notes: Optional[str] = None
    user_reviewed: Optional[bool] = None
    source_name: Optional[str] = None
    source_document: Optional[str] = None
    source_type: Optional[str] = None
    payment_type: Optional[str] = None


class TransactionResponse(BaseModel):
    id: UUID
    description: str
    amount: Decimal
    type: TransactionType
    date: datetime
    account: Optional[str]
    bank: Optional[str]
    category: Optional[CategoryResponse]
    ai_category_suggestion: Optional[str]
    ai_confidence: Optional[float]
    ai_classified: bool
    user_reviewed: bool
    notes: Optional[str]
    source_name: Optional[str]
    source_document: Optional[str]
    source_type: Optional[str]
    payment_type: Optional[str]
    created_at: datetime

    model_config = {"from_attributes": True}


class TransactionFilter(BaseModel):
    type: Optional[TransactionType] = None
    category_id: Optional[UUID] = None
    date_from: Optional[datetime] = None
    date_to: Optional[datetime] = None
    search: Optional[str] = None
    page: int = Field(default=1, ge=1)
    page_size: int = Field(default=20, ge=1, le=100)


# ─── Investment ───────────────────────────────────────────────────────────────

class InvestmentCreate(BaseModel):
    name: str = Field(min_length=1, max_length=200)
    ticker: Optional[str] = None
    type: InvestmentType
    currency: InvestmentCurrency = InvestmentCurrency.BRL
    quantity: Decimal = Field(ge=0)
    average_price: Decimal = Field(ge=0)
    current_price: Decimal = Field(ge=0)
    broker: Optional[str] = None


class InvestmentUpdate(BaseModel):
    name: Optional[str] = None
    quantity: Optional[Decimal] = None
    average_price: Optional[Decimal] = None
    current_price: Optional[Decimal] = None
    broker: Optional[str] = None


class InvestmentResponse(BaseModel):
    id: UUID
    name: str
    ticker: Optional[str]
    type: InvestmentType
    currency: InvestmentCurrency
    quantity: Decimal
    average_price: Decimal
    current_price: Decimal
    total_invested: Decimal
    current_value: Decimal
    broker: Optional[str]
    last_updated: datetime

    model_config = {"from_attributes": True}


# ─── Dashboard ───────────────────────────────────────────────────────────────

class DashboardSummary(BaseModel):
    total_income: Decimal
    total_expenses: Decimal
    net_balance: Decimal
    total_investments: Decimal
    savings_rate: float
    month: int
    year: int


class MonthlyTrend(BaseModel):
    month: str
    income: Decimal
    expenses: Decimal
    balance: Decimal
    debt_committed: Decimal = Decimal("0")


class CategoryBreakdown(BaseModel):
    category: str
    icon: str
    color: str
    amount: float
    percentage: float
    count: int


# ─── Import ───────────────────────────────────────────────────────────────────

class ImportResult(BaseModel):
    total_rows: int
    imported: int
    duplicates: int
    errors: int
    transactions: list[TransactionResponse]


# ─── AI ──────────────────────────────────────────────────────────────────────

class AIInsightResponse(BaseModel):
    insights: list[str]
    spending_alerts: list[str]
    suggestions: list[str]


class AIClassifyRequest(BaseModel):
    transaction_id: UUID


# ─── Debt ────────────────────────────────────────────────────────────────────

from app.models.debt import DebtType, DebtVariability  # noqa: E402


class DebtCreate(BaseModel):
    name: str = Field(min_length=1, max_length=200)
    type: DebtType
    variability: DebtVariability = DebtVariability.FIXED
    total_amount: Decimal = Field(default=0, ge=0)
    monthly_amount: Decimal = Field(gt=0)
    remaining_installments: Optional[int] = None
    due_day: int = Field(ge=1, le=31)
    start_date: date
    end_date: Optional[date] = None
    notes: Optional[str] = None


class DebtUpdate(BaseModel):
    name: Optional[str] = None
    variability: Optional[DebtVariability] = None
    monthly_amount: Optional[Decimal] = None
    remaining_installments: Optional[int] = None
    due_day: Optional[int] = None
    end_date: Optional[date] = None
    is_active: Optional[bool] = None
    notes: Optional[str] = None


class DebtResponse(BaseModel):
    id: UUID
    name: str
    type: DebtType
    variability: str
    total_amount: Decimal
    monthly_amount: Decimal
    remaining_installments: Optional[int]
    due_day: int
    start_date: date
    end_date: Optional[date]
    is_active: bool
    notes: Optional[str]
    created_at: datetime

    model_config = {"from_attributes": True}


class DebtSummary(BaseModel):
    total_monthly_committed: Decimal
    total_debt_amount: Decimal
    active_count: int
    next_due_name: Optional[str]
    next_due_day: Optional[int]
    next_due_amount: Optional[Decimal]
