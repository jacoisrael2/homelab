"""
AI Insights Routes
"""
from datetime import datetime, timezone
from decimal import Decimal

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy import select, func
from sqlalchemy.ext.asyncio import AsyncSession

from app.ai.classifier import ai_service
from app.api.routes.auth import get_current_user
from app.db.session import get_db
from app.models.category import Category
from app.models.transaction import Transaction, TransactionType
from app.models.user import User
from app.schemas.schemas import AIClassifyRequest, AIInsightResponse, TransactionResponse
from sqlalchemy.orm import selectinload

router = APIRouter()


@router.get("/insights", response_model=AIInsightResponse)
async def get_insights(
    month: int = None,
    year: int = None,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    now = datetime.now(timezone.utc)
    month = month or now.month
    year = year or now.year

    # Aggregate data
    income_q = await db.execute(
        select(func.coalesce(func.sum(Transaction.amount), 0)).where(
            Transaction.user_id == current_user.id,
            Transaction.type == TransactionType.INCOME,
            func.extract("month", Transaction.date) == month,
            func.extract("year", Transaction.date) == year,
        )
    )
    expenses_q = await db.execute(
        select(func.coalesce(func.sum(Transaction.amount), 0)).where(
            Transaction.user_id == current_user.id,
            Transaction.type == TransactionType.EXPENSE,
            func.extract("month", Transaction.date) == month,
            func.extract("year", Transaction.date) == year,
        )
    )

    # Top categories
    cat_result = await db.execute(
        select(
            Category.name,
            func.sum(Transaction.amount).label("total"),
        )
        .join(Transaction, Transaction.category_id == Category.id)
        .where(
            Transaction.user_id == current_user.id,
            Transaction.type == TransactionType.EXPENSE,
            func.extract("month", Transaction.date) == month,
            func.extract("year", Transaction.date) == year,
        )
        .group_by(Category.name)
        .order_by(func.sum(Transaction.amount).desc())
        .limit(5)
    )

    income = float(income_q.scalar() or 0)
    expenses = float(expenses_q.scalar() or 0)
    balance = income - expenses
    savings_rate = (balance / income * 100) if income > 0 else 0.0
    top_categories = [{"name": r.name, "amount": float(r.total)} for r in cat_result.all()]

    result = await ai_service.generate_insights({
        "income": income,
        "expenses": expenses,
        "balance": balance,
        "savings_rate": savings_rate,
        "top_categories": top_categories,
        "month": month,
        "year": year,
    })

    return AIInsightResponse(**result)


@router.post("/classify/{transaction_id}", response_model=TransactionResponse)
async def classify_transaction(
    transaction_id: str,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    result = await db.execute(
        select(Transaction)
        .options(selectinload(Transaction.category))
        .where(Transaction.id == transaction_id, Transaction.user_id == current_user.id)
    )
    txn = result.scalar_one_or_none()
    if not txn:
        raise HTTPException(status_code=404, detail="Transaction not found")

    cat_result = await db.execute(
        select(Category).where(Category.user_id == current_user.id)
    )
    categories = cat_result.scalars().all()
    category_names = [c.name for c in categories]
    category_map = {c.name: c for c in categories}

    ai_result = await ai_service.classify_transaction(
        description=txn.description,
        amount=float(txn.amount),
        txn_type=txn.type.value,
        available_categories=category_names,
    )

    ai_category = ai_result.get("category")
    if ai_category and ai_category in category_map:
        txn.category_id = category_map[ai_category].id
    txn.ai_category_suggestion = ai_category
    txn.ai_confidence = float(ai_result.get("confidence", 0))
    txn.ai_classified = True

    await db.commit()
    await db.refresh(txn)

    result = await db.execute(
        select(Transaction)
        .options(selectinload(Transaction.category))
        .where(Transaction.id == txn.id)
    )
    return TransactionResponse.model_validate(result.scalar_one())
