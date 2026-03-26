"""
FinLog - Main FastAPI Application
"""
from contextlib import asynccontextmanager
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.middleware.gzip import GZipMiddleware

from app.core.config import settings
from app.core.logging import setup_logging
from app.db.session import init_db, migrate_db
from app.api.routes import (
    auth,
    transactions,
    categories,
    investments,
    imports,
    ai_insights,
    dashboard,
    debts,
)
from app.api.routes.auth import seed_missing_categories

logger = setup_logging()


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Application lifespan - startup and shutdown."""
    logger.info("Starting FinLog backend...")
    await init_db()
    await migrate_db()
    logger.info("Database initialized.")
    from app.db.session import AsyncSessionLocal
    async with AsyncSessionLocal() as db:
        await seed_missing_categories(db)
    logger.info("Categories seeded.")
    yield
    logger.info("Shutting down FinLog backend...")


app = FastAPI(
    title="FinLog",
    description="Personal Finance Manager with AI",
    version="1.0.0",
    lifespan=lifespan,
    docs_url="/api/docs" if settings.ENVIRONMENT != "production" else None,
    redoc_url="/api/redoc" if settings.ENVIRONMENT != "production" else None,
)

# Middlewares
app.add_middleware(GZipMiddleware, minimum_size=1000)
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.ALLOWED_ORIGINS,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Routers
app.include_router(auth.router, prefix="/api/auth", tags=["auth"])
app.include_router(transactions.router, prefix="/api/transactions", tags=["transactions"])
app.include_router(categories.router, prefix="/api/categories", tags=["categories"])
app.include_router(investments.router, prefix="/api/investments", tags=["investments"])
app.include_router(imports.router, prefix="/api/imports", tags=["imports"])
app.include_router(ai_insights.router, prefix="/api/ai", tags=["ai"])
app.include_router(dashboard.router, prefix="/api/dashboard", tags=["dashboard"])
app.include_router(debts.router, prefix="/api/debts", tags=["debts"])


@app.get("/health", tags=["health"])
async def health_check():
    return {"status": "healthy", "version": "1.0.0"}


@app.get("/ready", tags=["health"])
async def readiness_check():
    return {"status": "ready"}
