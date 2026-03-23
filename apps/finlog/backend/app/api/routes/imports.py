"""
Import Routes - Upload OFX, CSV, Excel
"""
import os
from uuid import UUID

from fastapi import APIRouter, Depends, File, HTTPException, UploadFile, status
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

from app.ai.classifier import ai_service
from app.api.routes.auth import get_current_user
from app.core.config import settings
from app.db.session import get_db
from app.models.category import Category
from app.models.transaction import Transaction
from app.models.user import User
from app.schemas.schemas import ImportResult, TransactionResponse
from app.services.import_service import ImportService

router = APIRouter()
import_service = ImportService()

MAX_SIZE = settings.MAX_UPLOAD_SIZE_MB * 1024 * 1024


@router.post("/upload", response_model=ImportResult)
async def import_file(
    file: UploadFile = File(...),
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """Upload and import a bank statement (OFX, CSV, Excel)."""

    content = await file.read()
    if len(content) > MAX_SIZE:
        raise HTTPException(
            status_code=status.HTTP_413_REQUEST_ENTITY_TOO_LARGE,
            detail=f"File too large. Max {settings.MAX_UPLOAD_SIZE_MB}MB.",
        )

    filename = file.filename or "upload"

    try:
        parsed = import_service.parse_file(filename, content)
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))

    # Get user categories for AI classification
    cat_result = await db.execute(
        select(Category).where(Category.user_id == current_user.id)
    )
    categories = cat_result.scalars().all()
    category_map = {cat.name: cat for cat in categories}
    category_names = list(category_map.keys())

    # Batch AI classify
    txn_dicts = [{"description": t.description, "amount": float(t.amount), "type": t.type} for t in parsed]
    ai_results = await ai_service.classify_batch(txn_dicts, category_names)

    imported = 0
    duplicates = 0
    errors = 0
    saved_transactions = []

    for parsed_txn, ai_result in zip(parsed, ai_results):
        try:
            # Check duplicate by reference_id
            if parsed_txn.reference_id:
                dup = await db.execute(
                    select(Transaction).where(
                        Transaction.user_id == current_user.id,
                        Transaction.reference_id == parsed_txn.reference_id,
                    )
                )
                if dup.scalar_one_or_none():
                    duplicates += 1
                    continue

            ai_category = ai_result.get("category")
            ai_confidence = float(ai_result.get("confidence", 0))
            category_id = None
            if ai_category and ai_category in category_map:
                category_id = category_map[ai_category].id

            txn = Transaction(
                user_id=current_user.id,
                description=parsed_txn.description,
                amount=parsed_txn.amount,
                type=parsed_txn.type,
                date=parsed_txn.date,
                account=parsed_txn.account,
                bank=parsed_txn.bank,
                reference_id=parsed_txn.reference_id,
                category_id=category_id,
                ai_category_suggestion=ai_category,
                ai_confidence=ai_confidence,
                ai_classified=bool(ai_category),
            )
            db.add(txn)
            imported += 1
        except Exception as e:
            errors += 1

    await db.commit()

    # Load saved transactions with categories
    result = await db.execute(
        select(Transaction)
        .options(selectinload(Transaction.category))
        .where(Transaction.user_id == current_user.id)
        .order_by(Transaction.created_at.desc())
        .limit(imported)
    )
    recent = result.scalars().all()

    return ImportResult(
        total_rows=len(parsed),
        imported=imported,
        duplicates=duplicates,
        errors=errors,
        transactions=[TransactionResponse.model_validate(t) for t in recent],
    )
