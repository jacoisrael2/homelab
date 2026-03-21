"""
AI Routes
=========
Claude-powered features:
- POST /ai/optimize-day/{daily_plan_id}   - Route optimizer
- POST /ai/spiritual-guide/{dest_id}       - Spiritual guide per city
- POST /ai/chat/{trip_id}                  - General trip assistant chat
"""

import os
import json
import httpx
from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel
from sqlalchemy import select
from sqlalchemy.orm import selectinload
from sqlalchemy.ext.asyncio import AsyncSession

from app.database.session import get_db
from app.models.daily_plan import DailyPlan, PlanVisit
from app.models.destination import Destination
from app.models.trip import Trip
from app.models.reservation import Reservation

router = APIRouter(prefix="/ai", tags=["ai"])

ANTHROPIC_API_URL = "https://api.anthropic.com/v1/messages"
ANTHROPIC_VERSION = "2023-06-01"
CLAUDE_MODEL = "claude-sonnet-4-20250514"


def get_api_key() -> str:
    key = os.environ.get("ANTHROPIC_API_KEY", "")
    if not key or key == "PLACEHOLDER":
        raise HTTPException(
            status_code=503,
            detail="Anthropic API key not configured. Set ANTHROPIC_API_KEY secret.",
        )
    return key


async def call_claude(prompt: str, max_tokens: int = 1500) -> str:
    """Call Claude API and return raw text response."""
    key = get_api_key()
    async with httpx.AsyncClient(timeout=60.0) as client:
        resp = await client.post(
            ANTHROPIC_API_URL,
            headers={
                "x-api-key": key,
                "anthropic-version": ANTHROPIC_VERSION,
                "content-type": "application/json",
            },
            json={
                "model": CLAUDE_MODEL,
                "max_tokens": max_tokens,
                "messages": [{"role": "user", "content": prompt}],
            },
        )
        if resp.status_code != 200:
            raise HTTPException(
                status_code=502,
                detail=f"Claude API error {resp.status_code}: {resp.text[:300]}",
            )
        data = resp.json()
        return data["content"][0]["text"]


# ── Route Optimizer ──────────────────────────────────────────────────────────

class OptimizeResponse(BaseModel):
    optimized_order: list[dict]
    total_walking_time: str
    warnings: list[str]
    spiritual_intention: str
    summary: str


@router.post("/optimize-day/{plan_id}", response_model=OptimizeResponse)
async def optimize_day(plan_id: str, db: AsyncSession = Depends(get_db)):
    # Fetch plan with visits
    result = await db.execute(
        select(DailyPlan)
        .where(DailyPlan.id == plan_id)
        .options(selectinload(DailyPlan.visits))
    )
    plan = result.scalar_one_or_none()
    if not plan:
        raise HTTPException(status_code=404, detail="Daily plan not found")

    # Fetch destination
    dest_result = await db.execute(
        select(Destination).where(Destination.id == plan.destination_id)
    )
    dest = dest_result.scalar_one_or_none()

    # Fetch reservations linked to visits
    reservation_ids = [v.reservation_id for v in plan.visits if v.reservation_id]
    reservations: dict[str, Reservation] = {}
    if reservation_ids:
        res_result = await db.execute(
            select(Reservation).where(Reservation.id.in_(reservation_ids))
        )
        for r in res_result.scalars().all():
            reservations[r.id] = r

    # Build visits section of prompt
    visits_text = ""
    for v in sorted(plan.visits, key=lambda x: x.visit_order):
        r = reservations.get(v.reservation_id or "")
        fixed_time = f" [FIXED reservation at {r.time}]" if r and r.time else ""
        hours = ""
        if v.opening_time or v.closing_time:
            hours = f" (open {v.opening_time or '?'}–{v.closing_time or '?'})"
        ticket = f" [ticket {v.ticket_currency} {v.ticket_price}]" if v.ticket_required and v.ticket_price else (" [ticket required]" if v.ticket_required else "")
        dur = f" ~{v.estimated_duration_minutes}min" if v.estimated_duration_minutes else ""
        visits_text += f"  {v.visit_order}. [{v.category or 'other'}] {v.name}{hours}{dur}{ticket}{fixed_time}\n"
        if v.address:
            visits_text += f"     Address: {v.address}\n"

    city = dest.city if dest else "unknown city"
    country = dest.country if dest else ""
    hotel = dest.accommodation_name or "hotel" if dest else "hotel"
    hotel_address = dest.accommodation_address or "" if dest else ""

    travel_day_note = ""
    if plan.is_travel_day and plan.transport_note:
        travel_day_note = f"\n⚠️ TRAVEL DAY — they must leave by: {plan.transport_note}. Account for checkout and travel time.\n"
    elif plan.is_travel_day:
        travel_day_note = "\n⚠️ TRAVEL DAY — schedule all activities to finish before early afternoon to allow checkout and travel.\n"

    prompt = f"""You are a travel route optimizer for a Catholic pilgrimage couple visiting {city}, {country}.

Hotel: {hotel}{(' at ' + hotel_address) if hotel_address else ''}
Date: {plan.plan_date} (Day {plan.day_number or '?'} of stay in {city}){travel_day_note}

Visits planned:
{visits_text if visits_text else '  (no visits yet)'}

PRIORITY RULES:
1. Catholic churches and basilicas → visit FIRST (morning Mass when possible — usually 07:00-09:00)
2. Museums and monuments → midday
3. Restaurants → midday break ~13:00
4. Tourist attractions → afternoon
5. Travel day: finish all activities before departure

OPTIMIZATION RULES:
- Start from hotel address
- Group visits by neighborhood/proximity
- Respect opening hours strictly
- Fixed reservation times cannot be moved
- Suggest realistic walk times (average 15 min/km in a city)
- Flag any visit that seems impossible given time constraints
- End near hotel (or train/bus station if travel day)

Return ONLY valid JSON (no markdown, no explanation):
{{
  "optimized_order": [
    {{
      "visit_id": "string",
      "suggested_time": "HH:MM",
      "travel_time_from_previous": "string (e.g. '12 min walk')",
      "notes": "string (optional tip)"
    }}
  ],
  "total_walking_time": "string",
  "warnings": ["string"],
  "spiritual_intention": "string (one sentence for the day)",
  "summary": "string (2-3 sentences overview)"
}}"""

    raw = await call_claude(prompt, max_tokens=1500)

    # Strip any markdown code fences if Claude added them
    text = raw.strip()
    if text.startswith("```"):
        text = text.split("```")[1]
        if text.startswith("json"):
            text = text[4:]
    text = text.strip()

    try:
        parsed = json.loads(text)
    except json.JSONDecodeError:
        raise HTTPException(status_code=502, detail=f"Claude returned invalid JSON: {text[:300]}")

    return OptimizeResponse(**parsed)


# ── Spiritual Guide ──────────────────────────────────────────────────────────

class SpiritualGuideResponse(BaseModel):
    content: str
    cached: bool


@router.post("/spiritual-guide/{dest_id}", response_model=SpiritualGuideResponse)
async def spiritual_guide(
    dest_id: str,
    force_refresh: bool = False,
    db: AsyncSession = Depends(get_db),
):
    dest_result = await db.execute(select(Destination).where(Destination.id == dest_id))
    dest = dest_result.scalar_one_or_none()
    if not dest:
        raise HTTPException(status_code=404, detail="Destination not found")

    # Return cached unless force_refresh
    if dest.spiritual_guide and not force_refresh:
        return SpiritualGuideResponse(content=dest.spiritual_guide, cached=True)

    # Fetch all church/basilica/sanctuary visits across all daily plans for this destination
    plans_result = await db.execute(
        select(DailyPlan)
        .where(DailyPlan.destination_id == dest_id)
        .options(selectinload(DailyPlan.visits))
    )
    plans = plans_result.scalars().all()

    spiritual_visits = []
    for p in plans:
        for v in p.visits:
            if v.category in ("church", "museum", "monument"):
                spiritual_visits.append(v.name)

    stay_days = 0
    try:
        from datetime import date
        stay_days = (date.fromisoformat(str(dest.departure_date)) - date.fromisoformat(str(dest.arrival_date))).days
    except Exception:
        pass

    sites_text = "\n".join(f"  - {s}" for s in spiritual_visits) if spiritual_visits else "  (no spiritual sites planned yet)"

    prompt = f"""Provide a spiritual guide for a Catholic pilgrimage couple spending {stay_days} days in {dest.city}, {dest.country}.

Spiritual sites they will visit:
{sites_text}

Please provide a warm, faith-filled response with these sections (use these exact headings):

**City Spiritual Significance**
2-3 sentences about the city's Catholic/Christian heritage and importance.

**Patron Saint or Spiritual Theme**
The main saint, shrine, or spiritual theme associated with this city.

**Daily Spiritual Intentions**
One intention per day (Day 1, Day 2, etc.) connected to the sites they will visit.

**Suggested Prayer or Devotion**
A prayer, chaplet, or devotion particularly suited to this city or its patron.

**Practical Spiritual Tip**
One practical tip for deepening the spiritual experience (e.g. arrival time for Mass, specific chapel, etc.)

**Scripture or Blessing**
A fitting Scripture verse or blessing for their time in {dest.city}."""

    content = await call_claude(prompt, max_tokens=1200)

    # Cache in DB
    dest.spiritual_guide = content
    await db.flush()

    return SpiritualGuideResponse(content=content, cached=False)


# ── Trip Chat ────────────────────────────────────────────────────────────────

class ChatRequest(BaseModel):
    message: str


class ChatResponse(BaseModel):
    reply: str


@router.post("/chat/{trip_id}", response_model=ChatResponse)
async def trip_chat(trip_id: str, body: ChatRequest, db: AsyncSession = Depends(get_db)):
    trip_result = await db.execute(select(Trip).where(Trip.id == trip_id))
    trip = trip_result.scalar_one_or_none()
    if not trip:
        raise HTTPException(status_code=404, detail="Trip not found")

    # Fetch destinations for context
    dests_result = await db.execute(
        select(Destination)
        .where(Destination.trip_id == trip_id)
        .order_by(Destination.sort_order)
    )
    dests = dests_result.scalars().all()
    dest_text = "\n".join(
        f"  - {d.city}, {d.country} ({d.arrival_date} → {d.departure_date})"
        for d in dests
    )

    prompt = f"""You are a helpful Catholic pilgrimage travel assistant for a couple on their trip "{trip.name}".

Trip dates: {trip.start_date} to {trip.end_date}
Budget: {trip.base_currency_code} {trip.total_budget:,.2f}

Destinations:
{dest_text if dest_text else '  (no destinations yet)'}

The couple is Catholic and values spiritual experiences, visiting churches, attending Mass, and pilgrimage sites alongside regular tourism.

User question: {body.message}

Answer helpfully and concisely. If asked about specific churches, sanctuaries, or shrines, provide practical information including Mass times if you know them. Keep the faith dimension in mind."""

    reply = await call_claude(prompt, max_tokens=800)
    return ChatResponse(reply=reply)
