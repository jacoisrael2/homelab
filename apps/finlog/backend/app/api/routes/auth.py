"""
Auth Routes - Register, Login, Me
"""
from datetime import timedelta

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.config import settings
from app.core.security import create_access_token, get_password_hash, verify_password
from app.db.session import get_db
from app.models.user import User
from app.models.category import Category
from app.schemas.schemas import Token, UserCreate, UserLogin, UserResponse

router = APIRouter()

DEFAULT_CATEGORIES = [
    ("🏠", "Moradia", "#ef4444", False),
    ("🍔", "Alimentação", "#f97316", False),
    ("🚗", "Transporte", "#eab308", False),
    ("💊", "Saúde", "#22c55e", False),
    ("🎮", "Entretenimento", "#8b5cf6", False),
    ("👕", "Vestuário", "#ec4899", False),
    ("📚", "Educação", "#06b6d4", False),
    ("💡", "Contas & Serviços", "#6366f1", False),
    ("✈️", "Viagem", "#14b8a6", False),
    ("💰", "Salário", "#22c55e", True),
    ("📈", "Investimentos", "#3b82f6", True),
    ("🎁", "Outros", "#9ca3af", False),
    ("📱", "Plano Móvel", "#6366f1", False),
    ("🌐", "Internet", "#6366f1", False),
    ("🏠", "Financiamento Imóvel", "#ef4444", False),
    ("🚗", "Financiamento Veículo", "#f97316", False),
    ("📋", "Impostos", "#dc2626", False),
    ("💳", "Fatura Cartão", "#8b5cf6", False),
    ("💼", "Salário", "#22c55e", True),
    ("🎁", "Bônus / 13º", "#16a34a", True),
    ("🏦", "Rendimento", "#3b82f6", True),
]


async def _seed_categories(user_id, db: AsyncSession):
    """Create default categories for new user."""
    for icon, name, color, is_income in DEFAULT_CATEGORIES:
        cat = Category(
            user_id=user_id,
            name=name,
            icon=icon,
            color=color,
            is_income=is_income,
            is_system=True,
        )
        db.add(cat)
    await db.commit()


async def seed_missing_categories(db: AsyncSession):
    """Add missing default categories to all existing users (idempotent)."""
    result = await db.execute(select(User))
    users = result.scalars().all()
    for user in users:
        existing = await db.execute(
            select(Category.name).where(Category.user_id == user.id)
        )
        existing_names = {row[0] for row in existing.all()}
        added = False
        for icon, name, color, is_income in DEFAULT_CATEGORIES:
            if name not in existing_names:
                db.add(Category(
                    user_id=user.id,
                    name=name,
                    icon=icon,
                    color=color,
                    is_income=is_income,
                    is_system=True,
                ))
                existing_names.add(name)
                added = True
        if added:
            await db.commit()


@router.post("/register", response_model=Token, status_code=status.HTTP_201_CREATED)
async def register(payload: UserCreate, db: AsyncSession = Depends(get_db)):
    result = await db.execute(select(User).where(User.email == payload.email))
    if result.scalar_one_or_none():
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST, detail="Email already registered"
        )

    user = User(
        email=payload.email,
        hashed_password=get_password_hash(payload.password),
        full_name=payload.full_name,
    )
    db.add(user)
    await db.commit()
    await db.refresh(user)

    await _seed_categories(user.id, db)

    token = create_access_token(
        data={"sub": str(user.id)},
        expires_delta=timedelta(minutes=settings.ACCESS_TOKEN_EXPIRE_MINUTES),
    )
    return Token(access_token=token, user=UserResponse.model_validate(user))


@router.post("/login", response_model=Token)
async def login(payload: UserLogin, db: AsyncSession = Depends(get_db)):
    result = await db.execute(select(User).where(User.email == payload.email))
    user = result.scalar_one_or_none()

    if not user or not verify_password(payload.password, user.hashed_password):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED, detail="Invalid credentials"
        )

    if not user.is_active:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="User inactive")

    token = create_access_token(
        data={"sub": str(user.id)},
        expires_delta=timedelta(minutes=settings.ACCESS_TOKEN_EXPIRE_MINUTES),
    )
    return Token(access_token=token, user=UserResponse.model_validate(user))


# ─── Dependency (get_current_user must be defined before get_me) ─────────────

from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
from app.core.security import decode_access_token

security = HTTPBearer()


async def get_current_user(
    credentials: HTTPAuthorizationCredentials = Depends(security),
    db: AsyncSession = Depends(get_db),
) -> User:
    token = credentials.credentials
    payload = decode_access_token(token)

    if not payload:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED, detail="Invalid or expired token"
        )

    user_id = payload.get("sub")
    result = await db.execute(select(User).where(User.id == user_id))
    user = result.scalar_one_or_none()

    if not user or not user.is_active:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="User not found")

    return user


@router.get("/me", response_model=UserResponse)
async def get_me(db: AsyncSession = Depends(get_db), current_user: User = Depends(get_current_user)):
    return current_user
