from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.config import settings
from app.api.routes import trips, destinations, activities, expenses, currencies, exchange_rates, budgets, reservations, world, daily_plans, ai, committed_expenses, food, documents, notes

app = FastAPI(
    title="TravelLog API",
    description="Travel itinerary and budget tracker with multi-currency support.",
    version="0.1.0",
    docs_url="/api/docs",
    redoc_url="/api/redoc",
    openapi_url="/api/openapi.json",
)

# CORS — allow the frontend origins to call the API.
# In production this is the Traefik-fronted domain; in dev it's localhost:3000.
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Register all routers under /api prefix
app.include_router(trips.router, prefix="/api")
app.include_router(destinations.router, prefix="/api")
app.include_router(activities.router, prefix="/api")
app.include_router(expenses.router, prefix="/api")
app.include_router(currencies.router, prefix="/api")
app.include_router(exchange_rates.router, prefix="/api")
app.include_router(budgets.router, prefix="/api")
app.include_router(reservations.router, prefix="/api")
app.include_router(world.router, prefix="/api")
app.include_router(daily_plans.router, prefix="/api")
app.include_router(ai.router, prefix="/api")
app.include_router(committed_expenses.router, prefix="/api")
app.include_router(food.router, prefix="/api")
app.include_router(documents.router, prefix="/api")
app.include_router(notes.router, prefix="/api")


@app.get("/api/health")
async def health():
    """
    Health check endpoint used by Kubernetes readiness/liveness probes.
    Returns 200 as long as the app is running.
    """
    return {"status": "ok"}
